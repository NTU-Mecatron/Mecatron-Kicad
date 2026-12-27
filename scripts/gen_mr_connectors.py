#!/usr/bin/env python3
"""Generate Amass MR30/MR60 PCB connector footprints + simple 3D models (STEP).

Needs CadQuery (pip install cadquery). Run from repo root:  python scripts/gen_mr_connectors.py
Dimensions come from the Amass datasheets listed in PARTS[...]["src"]. Pad/hole positions come from the
datasheet PCB layout drawings. Body size and position are read from the outline drawings and are
APPROXIMATE; the 3D model is a plain body + pin tails, not the manufacturer model.
Anchor (origin) = centre of the courtyard (org rule). KiCad footprint +y is down; the 3D model uses y_model = -y_footprint.
"""
import uuid
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parent.parent
FP_DIR = ROOT / "footprints" / "mecatron-lib.pretty"
MODEL_DIR = ROOT / "3dmodels" / "Conn.3dshapes"
FP_VERSION = "20260206"

# Coordinates in PARTS are in a "pin 1 = origin" frame (x along the pin row, y down). They are shifted to the
# courtyard centre when written. body = (x_len, y_len, z_height); body_y = (y_min, y_max).
PARTS = {
    "MR30PB-F_Vertical": dict(
        src="MR30PB-F spec 2025V0 (china-amass.net/uploads/125.MR30PB-FB-SPEC-2025V0.pdf)",
        gender="F", key=True, pitch=3.5, hole=1.80, body=(12.30, 5.30, 12.40), body_y=(-2.65, 2.65), color=(0.95, 0.75, 0.1),
        extra=[], label_y=3.4, descr="Amass MR30PB-F 3-pin female, vertical, PCB",
        note="U = Amass pin 1: the holes are symmetric, so turn the housing until its moulded 1 and the waist are at U. "),
    "MR60PB-M_Vertical": dict(
        src="MR60PB-M spec 2026V0E (china-amass.net/uploads/MR60PB-M-SPEC1.pdf)",
        gender="M", pitch=5.5, hole=3.20, body=(20.20, 9.80, 16.90), body_y=(-4.90, 4.90), color=(0.95, 0.75, 0.1),
        extra=[], label_y=3.56, descr="Amass MR60PB-M 3-pin male, vertical, PCB"),
    "MR30PW-M_Horizontal": dict(
        src="MR30PW-M30 spec 2025V0 (china-amass.net/uploads/29.MR30PW-M30-SPEC-2025V0.pdf)",
        gender="M", pitch=3.5, hole=1.80, body=(15.30, 13.95, 7.90), body_y=(-16.95, -3.0), color=(0.95, 0.75, 0.1),
        extra=[("round", 3.5 - 6.5, -10.0, 1.10), ("round", 3.5 + 6.5, -10.0, 1.10)], label_y=-4.5,
        descr="Amass MR30PW-M30 3-pin male, horizontal (right angle), PCB"),
    "MR30PW-F_Horizontal": dict(
        src="MR30PW-F30 spec 2025V0 (china-amass.net/uploads/29.MR30PW-F30-SPEC-2025V0.pdf)",
        gender="F", flip=True, pitch=3.5, hole=1.80, body=(15.30, 14.90, 7.90), body_y=(-17.90, -3.0), color=(0.95, 0.75, 0.1),
        extra=[("round", 3.5 - 6.5, -5.0, 1.10), ("round", 3.5 + 6.5, -5.0, 1.10)], label_y=-4.5,
        descr="Amass MR30PW-F30 3-pin female, horizontal (right angle), PCB",
        note="U = Amass pin 1 = right pin with the mouth up, so U mates U on MR30PW-M. "),
    "MR60PW-M_Horizontal": dict(
        src="MR60PW-M spec 2025V0 (china-amass.net/uploads/131.MR60PW-M-SPEC-2025V0.pdf)",
        gender="M", pitch=5.5, hole=2.90, body=(19.20, 19.50, 11.95), body_y=(3.0, 22.5), color=(0.15, 0.15, 0.15),
        extra=[("slot", 5.5 - 8.55, 6.0, 0.80, 1.90), ("slot", 5.5 + 8.55, 6.0, 0.80, 1.90)], label_y=4.5,
        descr="Amass MR60PW-M 3-pin male, horizontal (right angle), PCB"),
}
DRILL_ADD = 0.05   # datasheet gives +0.10/0 on hole diameters; drill = nominal + 0.05
RING = 0.6         # annular ring
MARGIN = 0.25      # courtyard margin


def U():
    return str(uuid.uuid4())


def q(s):
    return '"' + s.replace('"', '\\"') + '"'


def step_name(n):
    return "Conn_" + n.replace("_Vertical", "_Vert").replace("_Horizontal", "_Hori") + ".step"


def pad_dims(p):
    dr = round(p["hole"] + DRILL_ADD, 2)
    return dr, round(dr + 2 * RING, 2)


def extra_size(e):
    """(drill_w, drill_l, pad_w, pad_l) of an extra plated hole."""
    if e[0] == "round":
        d = round(e[3] + DRILL_ADD, 2)
        return d, d, round(d + 1.0, 2), round(d + 1.0, 2)
    w, l = round(e[3] + DRILL_ADD, 2), round(e[4] + DRILL_ADD, 2)
    return w, l, round(w + 1.0, 2), round(l + 1.0, 2)


def anchor(p):
    """Courtyard bounding box (pads, plated holes, body) in the pin-1 frame; anchor = its centre."""
    _, pad = pad_dims(p)
    xs, ys = [], []
    for i in range(3):
        xs += [i * p["pitch"] - pad / 2, i * p["pitch"] + pad / 2]
        ys += [-pad / 2, pad / 2]
    for e in p["extra"]:
        _, _, pw, pl = extra_size(e)
        xs += [e[1] - pw / 2, e[1] + pw / 2]
        ys += [e[2] - pl / 2, e[2] + pl / 2]
    bx = p["body"][0]
    xs += [p["pitch"] - bx / 2, p["pitch"] + bx / 2]
    ys += list(p["body_y"])
    box = (min(xs), max(xs), min(ys), max(ys))
    return (box[0] + box[1]) / 2, (box[2] + box[3]) / 2, box


def footprint(n, p):
    pitch = p["pitch"]
    dr, pad = pad_dims(p)
    bx = p["body"][0]
    ox, oy, (cx0, cx1, cy0, cy1) = anchor(p)

    def X(v):
        return round(v - ox, 3)

    def Y(v):
        return round(v - oy, 3)

    x0, x1 = X(pitch - bx / 2), X(pitch + bx / 2)
    y0, y1 = Y(p["body_y"][0]), Y(p["body_y"][1])
    top, bot, mid = Y(cy0), Y(cy1), X(pitch)
    descr = p["descr"] + ". Source: " + p["src"] + ". " + p.get("note", "") + "Anchor = courtyard centre."
    out = [
        f'(footprint {q("CONN_" + n)}',
        f"\t(version {FP_VERSION})",
        '\t(generator "mecatron-gen")',
        '\t(generator_version "0.1")',
        '\t(layer "F.Cu")',
        f"\t(descr {q(descr)})",
        '\t(tags "Connector power Amass MR")',
        f'\t(property "Reference" "REF**"\n\t\t(at {mid:g} {top - 2:g} 0)\n\t\t(layer "F.SilkS")\n\t\t(hide yes)\n\t\t(uuid "{U()}")\n\t\t(effects (font (size 1 1) (thickness 0.15)))\n\t)',
        f'\t(property "Value" {q("CONN_" + n)}\n\t\t(at {mid:g} {bot + 2:g} 0)\n\t\t(layer "F.Fab")\n\t\t(uuid "{U()}")\n\t\t(effects (font (size 1 1) (thickness 0.15)))\n\t)',
        "\t(attr through_hole)",
    ]
    names = "wvu" if p.get("flip") else "uvw"   # flip: pin 1 is the right-hand pin (mouth up), from the housing key
    for i in range(3):
        shape = "rect" if names[i] == "u" else "circle"
        out.append(f'\t(pad "{names[i]}" thru_hole {shape} (at {X(i * pitch):g} {Y(0):g}) (size {pad:g} {pad:g}) (drill {dr:g}) (layers "*.Cu" "*.Mask") (uuid "{U()}"))')
    for e in p["extra"]:
        dw, dl, pw, pl = extra_size(e)
        if e[0] == "round":
            out.append(f'\t(pad "" thru_hole circle (at {X(e[1]):g} {Y(e[2]):g}) (size {pw:g} {pl:g}) (drill {dw:g}) (layers "*.Cu" "*.Mask") (uuid "{U()}"))')
        else:
            out.append(f'\t(pad "" thru_hole oval (at {X(e[1]):g} {Y(e[2]):g}) (size {pw:g} {pl:g}) (drill oval {dw:g} {dl:g}) (layers "*.Cu" "*.Mask") (uuid "{U()}"))')
    for i, letter in enumerate(names.upper()):   # 3 equal pins: U V W silkscreen marks (org rule 04-5)
        out.append(f'\t(fp_text user "{letter}" (at {X(i * pitch):g} {Y(p["label_y"]):g}) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))) (uuid "{U()}"))')
    if p.get("key"):   # pin-1 dot, waist marks between pins 1 and 2, assembly note
        out.append(f'\t(fp_circle (center {x0 - 0.95:g} 0) (end {x0 - 0.55:g} 0) (stroke (width 0) (type solid)) (fill yes) (layer "F.SilkS") (uuid "{U()}"))')
        for a, b in ((y0, y0 + 0.9), (y1, y1 - 0.9)):
            out.append(f'\t(fp_line (start {X(pitch / 2):g} {a:g}) (end {X(pitch / 2):g} {b:g}) (stroke (width 0.12) (type solid)) (layer "F.SilkS") (uuid "{U()}"))')
        out.append(f'\t(fp_text user "Housing 1 and waist at U" (at 0 {y0 - 1.55:g}) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))) (uuid "{U()}"))')
    for layer, w in (("F.SilkS", 0.12), ("F.Fab", 0.1)):
        out.append(f'\t(fp_rect (start {x0:g} {y0:g}) (end {x1:g} {y1:g}) (stroke (width {w}) (type default)) (fill no) (layer "{layer}") (uuid "{U()}"))')
    out.append(f'\t(fp_rect (start {X(cx0) - MARGIN:g} {Y(cy0) - MARGIN:g}) (end {X(cx1) + MARGIN:g} {Y(cy1) + MARGIN:g}) (stroke (width 0.05) (type default)) (fill no) (layer "F.CrtYd") (uuid "{U()}"))')
    mf = f"${{KICAD9_3RD_PARTY}}/3dmodels/mecatron-kicad-lib/Conn.3dshapes/{step_name(n)}"
    out.append(f"\t(model {q(mf)}\n\t\t(offset (xyz 0 0 0))\n\t\t(scale (xyz 1 1 1))\n\t\t(rotate (xyz 0 0 0))\n\t)")
    out.append(")")
    return "\n".join(out) + "\n"


def model(n, p):
    pitch, hole = p["pitch"], p["hole"]
    bx, _, bz = p["body"]
    ox, oy, _ = anchor(p)
    y0, y1 = p["body_y"]
    ym0, ym1 = -(y1 - oy), -(y0 - oy)        # model y = -(footprint y relative to the anchor)
    body = cq.Workplane("XY").box(bx, ym1 - ym0, bz, centered=False).translate((pitch - ox - bx / 2, ym0, 0))
    pins = None
    for i in range(3):
        c = cq.Workplane("XY").circle(min(hole * 0.45, 1.3)).extrude(bz + 3.0).translate((i * pitch - ox, oy, -3.0))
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
