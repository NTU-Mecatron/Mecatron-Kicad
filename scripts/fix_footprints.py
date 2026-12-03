#!/usr/bin/env python3
"""Fix footprint findings from scripts/audit_footprints.py (PCB rules 3, 5, 15).

Usage (repo root):  python -I scripts/fix_footprints.py [--apply] [NAME ...]
Without --apply: prints the plan only. Per footprint it can
  * add a pin-1 marker (filled circle on F.SilkS, 1 mm beyond the pad, away from the centre),
  * add a silkscreen `+` next to the pad named `+`,
  * rebuild the courtyard as ONE rectangle (existing courtyard + pads + silk/fab graphics + marks, plus 0.25 mm),
  * move the anchor to the new courtyard centre (via recenter_footprints, 3D offsets included).
The FIXES table below is the decision list; other footprints are never touched.
"""
import argparse
import importlib.util
import re
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("recenter", HERE / "recenter_footprints.py")
rc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rc)

MARGIN = 0.25
MARK_GAP = 1.0      # marker centre this far beyond the pad edge
MARK_R = 0.4

# name -> dict(pin1=<pad name>|None, plus=<pad name>|None, courtyard='expand'|'rebuild'|None)
FIXES = {
    "CP_Radial_D10.0mm_P5.00mm": dict(courtyard="rebuild"),
    "CUS-IP5306 LiPo Charger": dict(pin1="1", courtyard="expand"),
    "CUS-TPS54560 KangWeiTech": dict(courtyard="expand"),
    "FK407ZG": dict(pin1="1A", courtyard="rebuild"),
    "FUSE-MIDI-BOLTDOWN": dict(courtyard="rebuild"),
    "Teensy40": dict(pin1="1", courtyard="rebuild"),
    "ESP32-C3-SuperMini": dict(pin1="1", courtyard="expand"),
    "ESP32-S3-DevKitC-Original": dict(pin1="1", courtyard="expand"),
    "ESP32-S3-DevKitC": dict(pin1="1", courtyard="expand"),
    "ESP32-S3-SuperMini": dict(pin1="1", courtyard="expand"),
    "Lipo_Charge": dict(pin1="1", courtyard="expand"),
    "CONN-XT90PB-F_Vertical": dict(plus="+", courtyard="expand"),
    "CONN-XT90PB-M_Vertical": dict(plus="+", courtyard="expand"),
    "CONN_XT60-F_Vertical": dict(plus="+", courtyard="expand"),
    "CONN_XT60-M_Vertical": dict(plus="+", courtyard="expand"),
    "RELAY-G8PM1AW7RDC12": dict(pin1="1", courtyard="expand"),   # pads renamed to the symbol's numbering first
}   # JST B2B/B3B already print "+ -" on the silkscreen, so they are not listed.
GRAPHIC_KEYS = ("fp_line", "fp_rect", "fp_circle", "fp_arc", "fp_poly", "fp_curve")
XY = re.compile(r"\((start|end|center|mid|xy)\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)")


def U():
    return str(uuid.uuid4())


def layer_of(blk):
    m = re.search(r'\(layer "([^"]+)"\)', blk)
    return m.group(1) if m else ""


def graphic_points(t, layers):
    pts = []
    for key in GRAPHIC_KEYS:
        for a, b in rc.skip_spans(t, key):
            blk = t[a:b + 1]
            if layer_of(blk) in layers:
                pts += [(float(m.group(2)), float(m.group(3))) for m in XY.finditer(blk)]
    return pts


def pad_list(t):
    out = []
    for a, b in rc.skip_spans(t, "pad"):
        blk = t[a:b + 1]
        name = re.match(r'\(pad "([^"]*)"', blk).group(1)
        pos = re.search(r"\(at\s+(-?[\d.]+)\s+(-?[\d.]+)(?:\s+(-?[\d.]+))?\)", blk)
        size = re.search(r"\(size\s+([\d.]+)\s+([\d.]+)\)", blk)
        if pos and size:
            w, h = float(size.group(1)), float(size.group(2))
            ang = float(pos.group(3) or 0) % 180
            if abs(ang - 90) < 1:
                w, h = h, w
            out.append((name, float(pos.group(1)), float(pos.group(2)), w, h))
    return out


def courtyard_bbox(t):
    pts = graphic_points(t, ("F.CrtYd", "B.CrtYd"))
    if not pts:
        return None
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    if max(xs) - min(xs) < 0.5 or max(ys) - min(ys) < 0.5:
        return None          # flat line: not a usable courtyard
    return min(xs), max(xs), min(ys), max(ys)


def remove_courtyard(t):
    spans = []
    for key in GRAPHIC_KEYS:
        for a, b in rc.skip_spans(t, key):
            if layer_of(t[a:b + 1]) in ("F.CrtYd", "B.CrtYd"):
                spans.append((a, b))
    for a, b in sorted(spans, reverse=True):
        start = a
        while start > 0 and t[start - 1] in "\t":
            start -= 1
        if start > 0 and t[start - 1] == "\n":
            start -= 1
        t = t[:start] + t[b + 1:]
    return t


def insert_elements(t, elements):
    block = "".join("\n\t" + e for e in elements)
    m = re.search(r"\n\t\(model ", t)
    pos = m.start() if m else t.rstrip().rfind(")")
    return t[:pos] + block + t[pos:] if m else t[:pos].rstrip("\n") + block + "\n)\n"


def fill_word(t):
    return "solid" if re.search(r"\(version 20240108\)", t) else "yes"


def pin1_marker(t, pad_name):
    pads = pad_list(t)
    p = next((q for q in pads if q[0] == pad_name), None)
    if not p:
        return None, None
    _, x, y, w, h = p
    dx, dy = x, y
    if abs(dx) >= abs(dy):
        sx, sy = (-1 if dx < 0 else 1), 0
        gap = w / 2 + MARK_GAP
    else:
        sx, sy = 0, (-1 if dy < 0 else 1)
        gap = h / 2 + MARK_GAP
    cx, cy = round(x + sx * gap, 3), round(y + sy * gap, 3)
    el = (f'(fp_circle (center {rc.fmt(cx)} {rc.fmt(cy)}) (end {rc.fmt(cx + MARK_R)} {rc.fmt(cy)}) '
          f'(stroke (width 0.12) (type solid)) (fill {fill_word(t)}) (layer "F.SilkS") (uuid "{U()}"))')
    pts = [(cx - MARK_R, cy - MARK_R), (cx + MARK_R, cy + MARK_R)]
    return el, pts


def plus_mark(t, pad_name):
    pads = pad_list(t)
    p = next((q for q in pads if q[0] == pad_name), None)
    if not p:
        return None, None
    _, x, y, w, h = p
    cx, cy = round(x, 3), round(y - h / 2 - 1.3, 3)      # above the pad
    el = (f'(fp_text user "+" (at {rc.fmt(cx)} {rc.fmt(cy)} 0) (layer "F.SilkS") '
          f'(effects (font (size 1.5 1.5) (thickness 0.15))) (uuid "{U()}"))')
    pts = [(cx - 0.75, cy - 0.75), (cx + 0.75, cy + 0.75)]
    return el, pts


def fix_one(name, spec_, apply):
    p = rc.FP_DIR / f"{name}.kicad_mod"
    raw = p.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    t = raw.replace("\r\n", "\n")
    notes, new_el, extra_pts = [], [], []
    if spec_.get("pin1"):
        el, pts = pin1_marker(t, spec_["pin1"])
        if el:
            new_el.append(el); extra_pts += pts; notes.append(f"pin-1 marker at pad {spec_['pin1']}")
        else:
            notes.append(f"SKIP pin-1: pad {spec_['pin1']} not found")
    if spec_.get("plus"):
        el, pts = plus_mark(t, spec_["plus"])
        if el:
            new_el.append(el); extra_pts += pts; notes.append(f"`+` above pad {spec_['plus']}")
        else:
            notes.append(f"SKIP plus: pad {spec_['plus']} not found")
    mode = spec_.get("courtyard")
    if mode:
        old = courtyard_bbox(t) if mode == "expand" else None
        pts = list(extra_pts)
        for _, x, y, w, h in pad_list(t):
            pts += [(x - w / 2, y - h / 2), (x + w / 2, y + h / 2)]
        pts += graphic_points(t, ("F.SilkS", "F.Fab")) if (mode == "rebuild" or old is None) else []
        if not pts:
            notes.append("SKIP courtyard: nothing to measure")
        else:
            x0, x1 = min(p_[0] for p_ in pts) - MARGIN, max(p_[0] for p_ in pts) + MARGIN
            y0, y1 = min(p_[1] for p_ in pts) - MARGIN, max(p_[1] for p_ in pts) + MARGIN
            if old:
                x0, x1, y0, y1 = min(x0, old[0]), max(x1, old[1]), min(y0, old[2]), max(y1, old[3])
            x0, x1, y0, y1 = (round(v, 2) for v in (x0, x1, y0, y1))
            if old and (x0, x1, y0, y1) == tuple(round(v, 2) for v in old):
                notes.append("courtyard already covers everything")
            else:
                t = remove_courtyard(t)
                new_el.append(f'(fp_rect (start {rc.fmt(x0)} {rc.fmt(y0)}) (end {rc.fmt(x1)} {rc.fmt(y1)}) '
                              f'(stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd") (uuid "{U()}"))')
                notes.append(f"courtyard rect x[{x0:g},{x1:g}] y[{y0:g},{y1:g}]")
    if new_el:
        t = insert_elements(t, new_el)
    c, _ = rc.centre(t)
    moved = ""
    if c and (abs(c[0]) > 0.005 or abs(c[1]) > 0.005):
        t = rc.shift(t, c[0], c[1], -1)
        moved = f"anchor moved by ({c[0]:g}, {c[1]:g})"
    print(f"{name}: " + "; ".join(notes + ([moved] if moved else [])))
    if apply and (new_el or moved):
        p.write_bytes(t.replace("\n", nl).encode("utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    for n in (a.names or list(FIXES)):
        if n not in FIXES:
            print(f"{n}: not in the FIXES table, skipped")
            continue
        fix_one(n, FIXES[n], a.apply)


if __name__ == "__main__":
    main()
