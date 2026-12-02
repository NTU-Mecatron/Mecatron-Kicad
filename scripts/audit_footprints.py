#!/usr/bin/env python3
"""Audit footprints against the Mecatron PCB rules (Mecatron-EE-Rules, rules/04-pcb.md).

Usage (repo root):  python -I scripts/audit_footprints.py [--md out.md] [NAME ...]
Report only: never edits a file. Stdlib only.

Checks (rule numbers from 04-pcb.md):
  1  silkscreen text >= 1 mm high, stroke >= 0.1 mm
  2  reference designator hidden on the silkscreen
  3  pin 1 marked on the silkscreen, EXCEPT connectors, non-polarized passives (R, C, L) and fuse holders
  4  polarized capacitors (CP_*): polarity marked on the silkscreen
  5  connectors: silkscreen `+` at the positive pin, or U V W for 3 equal pins (pads u v w)
  15 anchor (origin) at the centre of the courtyard; all pads inside the courtyard
Pin-1 / polarity / `+` checks are HEURISTIC (presence of a mark, not its place). Check them by eye.
Parts that fit no other class (switches, modules, relays) are checked as normal parts.
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "plugin" / "plugins"))
from mecatron_tools import sexpr  # noqa: E402

FP_DIR = ROOT / "footprints" / "mecatron-lib.pretty"
EXEMPT_NAMES = {"Mecatron_Logo"}
TOL = 1e-6


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def layer(n):
    c = sexpr.child(n, "layer")
    return c[1] if c and len(c) > 1 else ""


def hidden(n):
    for c in n[1:]:
        if c == "hide" or (isinstance(c, list) and c and c[0] == "hide" and (len(c) < 2 or c[1] == "yes")):
            return True
    e = sexpr.child(n, "effects")
    return bool(e and hidden(e))


def font(n):
    e = sexpr.child(n, "effects")
    fo = sexpr.child(e, "font") if e else None
    sz = sexpr.child(fo, "size") if fo else None
    th = sexpr.child(fo, "thickness") if fo else None
    h = min(num(sz[1]), num(sz[2])) if sz and len(sz) >= 3 else None
    return h, (num(th[1]) if th and len(th) > 1 else None)


def at(n):
    a = sexpr.child(n, "at")
    return (num(a[1]), num(a[2])) if a and len(a) >= 3 else None


def classify(name, descr, tags):
    if re.match(r"(CONN|Conn)", name) or "onnector" in descr or "onnector" in tags:
        return "connector"
    if re.match(r"CP_", name):
        return "polarized-cap"
    if re.match(r"(R|C|L)_\d", name):
        return "passive"
    if name.startswith("FUSE-"):
        return "fuse-holder"      # not named in the rule; checked as a normal part and tagged
    return "part"


def silk_texts(t):
    out = []
    for k in ("property", "fp_text", "gr_text"):
        for n in sexpr.find_all(t, k):
            if "SilkS" in layer(n):
                out.append((k, n))
    return out


def text_of(k, n):
    if k == "property" or k == "gr_text":
        return n[2] if k == "property" and len(n) > 2 else (n[1] if len(n) > 1 else "")
    return n[2] if len(n) > 2 else ""


def courtyard_points(t):
    pts = []
    for k in ("fp_rect", "fp_line", "fp_circle", "fp_arc", "fp_poly", "fp_curve"):
        for n in sexpr.find_all(t, k):
            if layer(n) in ("F.CrtYd", "B.CrtYd"):
                for key in ("start", "end", "center", "mid"):
                    c = sexpr.child(n, key)
                    if c and len(c) >= 3:
                        pts.append((num(c[1]), num(c[2])))
                for xy in sexpr.find_all(sexpr.child(n, "pts") or [], "xy"):
                    pts.append((num(xy[1]), num(xy[2])))
    return pts


def pads(t):
    out = []
    for n in sexpr.find_all(t, "pad"):
        a, s = at(n), sexpr.child(n, "size")
        if a and s and len(s) >= 3:
            w, h = num(s[1]), num(s[2])
            ang = sexpr.child(n, "at")
            rot = (num(ang[3]) if len(ang) > 3 else 0.0) % 180
            if abs(rot - 90) < 1:      # a pad turned by 90 or 270 degrees swaps its width and height
                w, h = h, w
            out.append((n[1], a[0], a[1], w, h, n))
    return out


def audit(path):
    t = sexpr.parse(path.read_text(encoding="utf-8"))
    name = path.stem
    descr = (sexpr.child(t, "descr") or ["", ""])[1]
    tags = (sexpr.child(t, "tags") or ["", ""])[1]
    kind = classify(name, descr, tags)
    f = []  # (rule, message)
    texts = silk_texts(t)
    # rules 1 and 2
    for k, n in texts:
        is_ref = (k == "property" and n[1] == "Reference") or (k == "fp_text" and n[1] == "reference")
        if is_ref:
            if not hidden(n):
                f.append((2, "reference designator is visible on the silkscreen"))
            continue
        if hidden(n):
            continue
        h, th = font(n)
        label = text_of(k, n)
        if h is not None and h < 1.0 - TOL:
            f.append((1, f"silk text '{label}' is {h:g} mm high (< 1 mm)"))
        if th is not None and th < 0.1 - TOL:
            f.append((1, f"silk text '{label}' has stroke {th:g} mm (< 0.1 mm)"))
    P = pads(t)
    p1 = next((p for p in P if p[0] in ("1", "u", "1A")), None)      # 1A: dual-row header boards (FK407ZG)
    visible = [(k, n) for k, n in texts if k != "property" and not hidden(n)]
    visible_text = [text_of(k, n).strip() for k, n in visible]
    shapes = [n for kind_ in ("fp_circle", "fp_arc", "fp_poly") for n in sexpr.find_all(t, kind_) if layer(n) == "F.SilkS"]
    ticks = []
    if p1:
        for n in sexpr.find_all(t, "fp_line"):
            if layer(n) != "F.SilkS":
                continue
            s, e = sexpr.child(n, "start"), sexpr.child(n, "end")
            if s and e:
                x1, y1, x2, y2 = num(s[1]), num(s[2]), num(e[1]), num(e[2])
                length = ((x1 - x2) ** 2 + (y1 - y2) ** 2) ** 0.5
                near = min(((x1 - p1[1]) ** 2 + (y1 - p1[2]) ** 2) ** 0.5, ((x2 - p1[1]) ** 2 + (y2 - p1[2]) ** 2) ** 0.5)
                if length <= 1.5 and near <= 3.0:
                    ticks.append(n)
    marker = bool(shapes) or any(s in ("1", "•", "*", "+", "-", "o") for s in visible_text) or bool(ticks)
    plus = any("+" in s for s in visible_text)      # `+`, `+ -`, ...
    uvw = {"U", "V", "W"} <= set(visible_text)
    pad_names = [p[0] for p in P]
    if name not in EXEMPT_NAMES:
        if kind == "connector":
            three = len([p for p in P if p[0] in ("1", "2", "3", "u", "v", "w")]) == 3 and set(pad_names) >= {"u", "v", "w"}
            if three:
                if not uvw:
                    f.append((5, "3-pin connector (pads u v w): no U V W marks on the silkscreen"))
            elif not plus:
                extra = " (pads named + / - exist, but nothing is printed)" if any(n in ("+", "-") for n in pad_names) else ""
                f.append((5, "connector: no `+` mark on the silkscreen" + extra))
        elif kind == "polarized-cap":
            if not marker:
                f.append((4, "polarized capacitor: no polarity mark found on the silkscreen"))
        elif kind in ("passive", "fuse-holder"):
            pass   # exempt from pin 1 (maintainer decision: fuse holders are exempt)
        else:
            if not P or p1 is None:
                f.append((3, "no pad numbered 1 (cannot check the pin-1 mark)"))
            elif not marker:
                f.append((3, "no pin-1 mark found on the silkscreen"))
    # rule 15
    cp = courtyard_points(t)
    if cp:
        cx = (min(p[0] for p in cp) + max(p[0] for p in cp)) / 2
        cy = (min(p[1] for p in cp) + max(p[1] for p in cp)) / 2
        if abs(cx) > 0.05 or abs(cy) > 0.05:
            f.append((15, f"anchor is {cx:.2f}, {cy:.2f} mm from the courtyard centre"))
        x0, x1, y0, y1 = min(p[0] for p in cp), max(p[0] for p in cp), min(p[1] for p in cp), max(p[1] for p in cp)
        out_pads = [p[0] for p in P if p[1] - p[3] / 2 < x0 - 0.01 or p[1] + p[3] / 2 > x1 + 0.01 or p[2] - p[4] / 2 < y0 - 0.01 or p[2] + p[4] / 2 > y1 + 0.01]
        if out_pads:
            f.append((15, f"pads outside the courtyard: {', '.join(sorted(set(out_pads)))}"))
    elif name not in EXEMPT_NAMES:
        f.append((15, "no courtyard drawn (cannot check the anchor)"))
    return name, kind, f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*")
    ap.add_argument("--md", help="also write a Markdown report to this path")
    a = ap.parse_args()
    files = [FP_DIR / f"{n}.kicad_mod" for n in a.names] if a.names else sorted(FP_DIR.glob("*.kicad_mod"))
    res = [audit(p) for p in files]
    bad = [r for r in res if r[2]]
    by_rule = {}
    for _, _, fl in res:
        for rule, _m in fl:
            by_rule[rule] = by_rule.get(rule, 0) + 1
    lines = [f"{len(res)} footprints: {len(res) - len(bad)} clean, {len(bad)} with findings", ""]
    names = {1: "silk text size", 2: "reference visible", 3: "no pin-1 mark", 4: "no polarity mark", 5: "connector marks", 15: "anchor / courtyard"}
    for rule in sorted(by_rule):
        lines.append(f"  rule {rule:>2} {names[rule]}: {by_rule[rule]}")
    lines.append("")
    for name, kind, fl in res:
        lines.append(("OK   " if not fl else "FIND ") + f"{name} [{kind}]" + ("" if not fl else " :: " + "; ".join(f"({r}) {m}" for r, m in fl)))
    text = "\n".join(lines)
    print(text)
    if a.md:
        md = ["# Footprint audit", "", "Generated by `scripts/audit_footprints.py`. Pin-1, polarity and `+` checks are heuristic.", "", "```", text, "```", ""]
        Path(a.md).write_text("\n".join(md), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
