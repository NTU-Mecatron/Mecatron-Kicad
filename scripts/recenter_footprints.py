#!/usr/bin/env python3
"""Move the anchor (origin) of footprints to the centre of the courtyard (org rule 04-15).

Usage (repo root):  python -I scripts/recenter_footprints.py [--apply] [--model-y-sign S] NAME [NAME ...]
Without --apply it only prints the shift for each footprint. Edits text in place: every footprint-level
coordinate (at, start, end, center, mid, xy) moves by (-cx, -cy); pad primitives are relative to the pad
and stay unchanged; (offset (xyz)) of each 3D model moves by (-cx, S*cy) with S = --model-y-sign
(default -1: KiCad's 3D offset Y is inverted relative to the PCB Y axis; verified by a render test).
Centre = centre of the F.CrtYd / B.CrtYd shapes, else of the pads; rounded to 0.01 mm.
"""
import argparse, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FP_DIR = ROOT / "footprints" / "mecatron-lib.pretty"
COORD = re.compile(r"\((at|start|end|center|mid|xy)(\s+)(-?\d+(?:\.\d+)?)(\s+)(-?\d+(?:\.\d+)?)")
OFFS = re.compile(r"\(offset(\s*)\(xyz(\s+)(-?\d+(?:\.\d+)?)(\s+)(-?\d+(?:\.\d+)?)(\s+)(-?\d+(?:\.\d+)?)\)")


def fmt(v):
    s = f"{v:.6f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def skip_spans(t, key):
    """Spans (start, end) of every '(key ...' block."""
    spans, i = [], 0
    while True:
        i = t.find("(" + key, i)
        if i < 0:
            return spans
        depth, j, instr = 0, i, False
        while j < len(t):
            c = t[j]
            if c == '"' and t[j - 1] != "\\":
                instr = not instr
            elif not instr:
                if c == "(":
                    depth += 1
                elif c == ")":
                    depth -= 1
                    if depth == 0:
                        break
            j += 1
        spans.append((i, j))
        i = j


def inside(pos, spans):
    return any(a <= pos <= b for a, b in spans)


def centre(t):
    prim = skip_spans(t, "primitives")
    pts = []
    # courtyard shapes: split into top-level elements by scanning for fp_* blocks on CrtYd layers
    for key in ("fp_rect", "fp_line", "fp_circle", "fp_arc", "fp_poly", "fp_curve"):
        for a, b in skip_spans(t, key):
            blk = t[a:b + 1]
            if re.search(r'\(layer "[FB]\.CrtYd"\)', blk):
                for m in COORD.finditer(blk):
                    pts.append((float(m.group(3)), float(m.group(5))))
    src = "courtyard"
    if not pts:
        src = "pads"
        for a, b in skip_spans(t, "pad"):
            blk = t[a:b + 1]
            m = re.search(r"\(at\s+(-?[\d.]+)\s+(-?[\d.]+)", blk)
            s = re.search(r"\(size\s+([\d.]+)\s+([\d.]+)", blk)
            if m and s:
                x, y, w, h = float(m.group(1)), float(m.group(2)), float(s.group(1)), float(s.group(2))
                pts += [(x - w / 2, y - h / 2), (x + w / 2, y + h / 2)]
    if not pts:
        return None, src
    cx = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2
    cy = (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2
    return (round(cx, 2), round(cy, 2)), src


def shift(t, cx, cy, sign):
    prim = skip_spans(t, "primitives")

    def rep(m):
        if inside(m.start(), prim):
            return m.group(0)
        x, y = float(m.group(3)) - cx, float(m.group(5)) - cy
        return f"({m.group(1)}{m.group(2)}{fmt(x)}{m.group(4)}{fmt(y)}"
    t = COORD.sub(rep, t)

    def rep_off(m):
        x, y, z = float(m.group(3)) - cx, float(m.group(5)) - sign * cy, float(m.group(7))
        return f"(offset{m.group(1)}(xyz{m.group(2)}{fmt(x)}{m.group(4)}{fmt(y)}{m.group(6)}{fmt(z)})"
    return OFFS.sub(rep_off, t)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="+")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--model-y-sign", type=int, default=-1)
    ap.add_argument("--dir", default=None, help="footprint folder (default: the library)")
    ap.add_argument("--at", nargs=2, type=float, metavar=("X", "Y"),
                    help="use this point (current coordinates) as the new origin instead of the courtyard centre")
    a = ap.parse_args()
    for n in a.names:
        p = Path(a.dir or FP_DIR) / f"{n}.kicad_mod"
        raw = p.read_bytes().decode("utf-8")
        nl = "\r\n" if "\r\n" in raw else "\n"
        t = raw.replace("\r\n", "\n")
        c, src = centre(t)
        if a.at:
            c, src = (round(a.at[0], 2), round(a.at[1], 2)), "--at"
        if c is None:
            print(f"SKIP {n}: no courtyard or pads"); continue
        print(f"{n}: centre {c} from {src}")
        if a.apply and (abs(c[0]) > 0.005 or abs(c[1]) > 0.005):
            p.write_bytes(shift(t, c[0], c[1], a.model_y_sign).replace("\n", nl).encode("utf-8"))


if __name__ == "__main__":
    main()
