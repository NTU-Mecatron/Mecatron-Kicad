#!/usr/bin/env python3
"""Generate Amass MR30/MR60 PCB connector footprints + simple 3D models (STEP).

Needs CadQuery (pip install cadquery). Run from repo root:  python scripts/gen_mr_connectors.py
Dimensions come from the Amass datasheets listed in PARTS[...]["src"]. Pad/hole positions come from the
datasheet PCB layout drawings. Body size and position are read from the outline drawings and are
APPROXIMATE; the 3D model is a plain body + pin tails, not the manufacturer model.
Origin = pin 1 centre. KiCad footprint +y is down; the 3D model uses y_model = -y_footprint.
"""
import uuid
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parent.parent
FP_DIR = ROOT / "footprints" / "mecatron-lib.pretty"
MODEL_DIR = ROOT / "3dmodels" / "Conn.3dshapes"
FP_VERSION = "20260206"

# row = pin-row axis (x). body: (x_len, y_len, z_height), body_y = (y_min, y_max) in FOOTPRINT coords (y down).
PARTS = {
    "MR30PB-F_Vertical": dict(
        src="MR30PB-F spec 2025V0 (china-amass.net/uploads/125.MR30PB-FB-SPEC-2025V0.pdf)",
        gender="F", pitch=3.5, hole=1.80, body=(12.30, 5.30, 12.40), body_y=(-2.65, 2.65), color=(0.95, 0.75, 0.1),
        extra=[], descr="Amass MR30PB-F 3-pin female, vertical, PCB"),
    "MR60PB-M_Vertical": dict(
        src="MR60PB-M spec 2026V0E (china-amass.net/uploads/MR60PB-M-SPEC1.pdf)",
        gender="M", pitch=5.5, hole=3.20, body=(20.20, 9.80, 16.90), body_y=(-4.90, 4.90), color=(0.95, 0.75, 0.1),
        extra=[], descr="Amass MR60PB-M 3-pin male, vertical, PCB"),
    "MR30PW-M_Horizontal": dict(
        src="MR30PW-M30 spec 2025V0 (china-amass.net/uploads/29.MR30PW-M30-SPEC-2025V0.pdf)",
        gender="M", pitch=3.5, hole=1.80, body=(15.30, 13.95, 7.90), body_y=(-16.95, -3.0), color=(0.95, 0.75, 0.1),
        extra=[("round", 3.5 - 6.5, -10.0, 1.10), ("round", 3.5 + 6.5, -10.0, 1.10)],
        descr="Amass MR30PW-M30 3-pin male, horizontal (right angle), PCB"),
    "MR30PW-F_Horizontal": dict(
        src="MR30PW-F30 spec 2025V0 (china-amass.net/uploads/29.MR30PW-F30-SPEC-2025V0.pdf)",
        gender="F", pitch=3.5, hole=1.80, body=(15.30, 14.90, 7.90), body_y=(-17.90, -3.0), color=(0.95, 0.75, 0.1),
        extra=[("round", 3.5 - 6.5, -5.0, 1.10), ("round", 3.5 + 6.5, -5.0, 1.10)],
        descr="Amass MR30PW-F30 3-pin female, horizontal (right angle), PCB"),
    "MR60PW-M_Horizontal": dict(
        src="MR60PW-M spec 2025V0 (china-amass.net/uploads/131.MR60PW-M-SPEC-2025V0.pdf)",
        gender="M", pitch=5.5, hole=2.90, body=(19.20, 19.50, 11.95), body_y=(3.0, 22.5), color=(0.15, 0.15, 0.15),
        extra=[("slot", 5.5 - 8.55, 6.0, 0.80, 1.90), ("slot", 5.5 + 8.55, 6.0, 0.80, 1.90)],
        descr="Amass MR60PW-M 3-pin male, horizontal (right angle), PCB"),
}
DRILL_ADD = 0.05   # datasheet gives +0.10/0 on hole diameters; drill = nominal + 0.05
RING = 0.6         # annular ring
U = lambda: str(uuid.uuid4())


def q(s): return '"' + s.replace('"', '\\"') + '"'


def step_name(n): return "Conn_" + n.replace("_Vertical", "_Vert").replace("_Horizontal", "_Hori") + ".step"


def footprint(n, p):
    pitch, hole = p["pitch"], p["hole"]
    dr = round(hole + DRILL_ADD, 2)
    pad = round(dr + 2 * RING, 2)
    bx, by, bz = p["body"]
    y0, y1 = p["body_y"]
    cx = pitch
    x0, x1 = cx - bx / 2, cx + bx / 2
    out = [f'(footprint {q("CONN_" + n)}', f"\t(version {FP_VERSION})", '\t(generator "mecatron-gen")', '\t(generator_version "0.1")',
           '\t(layer "F.Cu")', f'\t(descr {q(p["descr"] + ". Source: " + p["src"])})', '\t(tags "Connector power Amass MR")',
           f'\t(property "Reference" "REF**"\n\t\t(at {cx:g} {y0 - 1.5:g} 0)\n\t\t(layer "F.SilkS")\n\t\t(hide yes)\n\t\t(uuid "{U()}")\n\t\t(effects (font (size 1 1) (thickness 0.15)))\n\t)',
           f'\t(property "Value" {q("CONN_" + n)}\n\t\t(at {cx:g} {y1 + 1.5:g} 0)\n\t\t(layer "F.Fab")\n\t\t(uuid "{U()}")\n\t\t(effects (font (size 1 1) (thickness 0.15)))\n\t)',
           "\t(attr through_hole)"]
    for i in range(3):
        out.append(f'\t(pad "{i + 1}" thru_hole {"rect" if i == 0 else "circle"} (at {i * pitch:g} 0) (size {pad:g} {pad:g}) (drill {dr:g}) (layers "*.Cu" "*.Mask") (uuid "{U()}"))')
    for e in p["extra"]:
        if e[0] == "round":
            d = round(e[3] + DRILL_ADD, 2)
            out.append(f'\t(pad "" thru_hole circle (at {e[1]:g} {e[2]:g}) (size {round(d + 2 * 0.5, 2):g} {round(d + 2 * 0.5, 2):g}) (drill {d:g}) (layers "*.Cu" "*.Mask") (uuid "{U()}"))')
        else:
            w, l = e[3] + DRILL_ADD, e[4] + DRILL_ADD
            out.append(f'\t(pad "" thru_hole oval (at {e[1]:g} {e[2]:g}) (size {w + 1.0:g} {l + 1.0:g}) (drill oval {w:g} {l:g}) (layers "*.Cu" "*.Mask") (uuid "{U()}"))')
    for layer, w in (("F.SilkS", 0.12), ("F.Fab", 0.1)):
        out.append(f'\t(fp_rect (start {x0:g} {y0:g}) (end {x1:g} {y1:g}) (stroke (width {w}) (type default)) (fill no) (layer "{layer}") (uuid "{U()}"))')
    m = 0.25
    out.append(f'\t(fp_rect (start {x0 - m:g} {y0 - m:g}) (end {x1 + m:g} {y1 + m:g}) (stroke (width 0.05) (type default)) (fill no) (layer "F.CrtYd") (uuid "{U()}"))')
    mf = f"${{KICAD9_3RD_PARTY}}/3dmodels/mecatron-kicad-lib/Conn.3dshapes/{step_name(n)}"
    out.append(f'\t(model {q(mf)}\n\t\t(offset (xyz 0 0 0))\n\t\t(scale (xyz 1 1 1))\n\t\t(rotate (xyz 0 0 0))\n\t)')
    out.append(")")
    return "\n".join(out) + "\n"


def model(n, p):
    pitch, hole = p["pitch"], p["hole"]
    bx, by, bz = p["body"]
    y0, y1 = p["body_y"]
    ym0, ym1 = -y1, -y0                      # model y = -footprint y
    body = cq.Workplane("XY").box(bx, ym1 - ym0, bz, centered=False).translate((pitch - bx / 2, ym0, 0))
    pins = None
    for i in range(3):
        c = cq.Workplane("XY").circle(min(hole * 0.45, 1.3)).extrude(bz + 3.0).translate((i * pitch, 0, -3.0))
        pins = c if pins is None else pins.union(c)
    asm = cq.Assembly()
    asm.add(body, name="body", color=cq.Color(*p["color"], 1))
    asm.add(pins, name="pins", color=cq.Color(0.85, 0.7, 0.2, 1))
    return asm


def main():
    FP_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    for n, p in PARTS.items():
        (FP_DIR / f"CONN_{n}.kicad_mod").write_text(footprint(n, p), encoding="utf-8", newline="\n")
        model(n, p).save(str(MODEL_DIR / step_name(n)))
        print("wrote", f"CONN_{n}.kicad_mod", step_name(n))


if __name__ == "__main__":
    main()
