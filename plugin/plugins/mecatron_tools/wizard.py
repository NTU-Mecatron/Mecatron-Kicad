"""Footprint / symbol wizard. Generates library files that follow the Mecatron rules.

Always verify the result against the datasheet; these generators encode rules and common
land patterns, not manufacturer drawings. Output format matches KiCad 10 (version 20260206).
"""
import re
import uuid
from pathlib import Path

from .sexpr import q

FP_VERSION = "20260206"
SMD_PASSIVES = {  # size code -> (pad_w, pad_h, pad_x) from KiCad stock *Metric land patterns
    "0603": (0.8, 0.95, 0.825),
    "0805": (1.025, 1.4, 0.9375),
    "1206": (1.15, 1.8, 1.4),
}


def _u():
    return str(uuid.uuid4())


def _props(name, descr, y_ref=-2.0):
    # Reference hidden on silkscreen (rule: refs hidden); value on fab.
    return f"""	(version {FP_VERSION})
	(generator "mecatron-plugin")
	(generator_version "0.1")
	(layer "F.Cu")
	(descr {q(descr)})
	(property "Reference" "REF**"
		(at 0 {y_ref} 0)
		(layer "F.Fab")
		(hide yes)
		(uuid "{_u()}")
		(effects (font (size 1 1) (thickness 0.15)))
	)
	(property "Value" {q(name)}
		(at 0 {-y_ref} 0)
		(layer "F.Fab")
		(uuid "{_u()}")
		(effects (font (size 1 1) (thickness 0.15)))
	)
"""


def _valid_name(name):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.+-]*", name):
        raise ValueError("name must be filesystem-safe (letters, digits, _ . + -), no spaces")


def smd_passive(name, size="0603"):
    """Two-pad SMD passive. Sizes below 0603 are refused (rule)."""
    if size not in SMD_PASSIVES:
        raise ValueError(f"size {size} not allowed; smallest is 0603 (choices: {', '.join(SMD_PASSIVES)})")
    _valid_name(name)
    w, h, x = SMD_PASSIVES[size]
    s = f"(footprint {q(name)}\n" + _props(name, f"SMD passive {size}") + f"""	(attr smd)
	(pad "1" smd roundrect (at {-x} 0) (size {w} {h}) (layers "F.Cu" "F.Mask" "F.Paste") (roundrect_rratio 0.25) (uuid "{_u()}"))
	(pad "2" smd roundrect (at {x} 0) (size {w} {h}) (layers "F.Cu" "F.Mask" "F.Paste") (roundrect_rratio 0.25) (uuid "{_u()}"))
	(fp_line (start {-x - w / 2 - 0.1} {-h / 2 - 0.2}) (end {x + w / 2 + 0.1} {-h / 2 - 0.2}) (stroke (width 0.1) (type default)) (layer "F.SilkS") (uuid "{_u()}"))
	(fp_rect (start {-x - w / 2} {-h / 2}) (end {x + w / 2} {h / 2}) (stroke (width 0.05) (type default)) (fill no) (layer "F.CrtYd") (uuid "{_u()}"))
)
"""
    return s


def pin_header(name, pins, pitch=2.54, connector=True, positive_pin=None):
    """1xN through-hole header. Connectors show '+' at the positive pin and no pin-1 mark; others mark pin 1."""
    _valid_name(name)
    if not 1 <= pins <= 40:
        raise ValueError("pins must be 1..40")
    pads = []
    for i in range(pins):
        shape = "rect" if i == 0 else "circle"
        pads.append(f'\t(pad "{i + 1}" thru_hole {shape} (at {i * pitch:g} 0) (size 1.7 1.7) (drill 1.0) (layers "*.Cu" "*.Mask") (uuid "{_u()}"))')
    marks = []
    if connector:
        if positive_pin is not None:
            if not 1 <= positive_pin <= pins:
                raise ValueError("positive_pin out of range")
            marks.append(f'\t(fp_text user "+" (at {(positive_pin - 1) * pitch:g} -2.2 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))) (uuid "{_u()}"))')
    else:
        marks.append(f'\t(fp_circle (center -1.6 0) (end -1.4 0) (stroke (width 0.2) (type default)) (fill yes) (layer "F.SilkS") (uuid "{_u()}"))')
    x1 = -1.4
    x2 = (pins - 1) * pitch + 1.4
    s = f"(footprint {q(name)}\n" + _props(name, f"{pins}-pin header, {pitch} mm pitch", y_ref=-3.5) + "\t(attr through_hole)\n"
    s += "\n".join(pads) + "\n" + "\n".join(marks) + ("\n" if marks else "")
    s += f'\t(fp_rect (start {x1} -1.4) (end {x2:g} 1.4) (stroke (width 0.1) (type default)) (fill no) (layer "F.SilkS") (uuid "{_u()}"))\n'
    s += f'\t(fp_rect (start {x1 - 0.1} -1.5) (end {x2 + 0.1:g} 1.5) (stroke (width 0.05) (type default)) (fill no) (layer "F.CrtYd") (uuid "{_u()}"))\n)\n'
    return s


def write_footprint(text, name, pretty_dir):
    p = Path(pretty_dir) / f"{name}.kicad_mod"
    if p.exists():
        raise FileExistsError(f"{p} exists; refusing to overwrite")
    p.write_text(text, encoding="utf-8", newline="\n")
    return p


def ic_symbol(name, pins, description="", footprint="", datasheet="~"):
    """Rectangle IC symbol. pins = list of (number, name, side) with side in 'L'|'R'. Returns the (symbol ...) block."""
    _valid_name(name)
    if not pins:
        raise ValueError("at least one pin required")
    nums = [p[0] for p in pins]
    if len(set(nums)) != len(nums):
        raise ValueError("duplicate pin numbers")
    left = [p for p in pins if p[2].upper() == "L"]
    right = [p for p in pins if p[2].upper() == "R"]
    rows = max(len(left), len(right), 1)
    pitch = 2.54
    half_h = rows * pitch / 2 + 1.27
    half_w = 7.62
    out = [f"\t(symbol {q(name)}\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)"]
    for pname, val, hide in (("Reference", "U", False), ("Value", name, False), ("Footprint", footprint, True),
                             ("Datasheet", datasheet, True), ("Description", description, True)):
        y = half_h + 1.5 if pname == "Reference" else (-half_h - 1.5 if pname == "Value" else 0)
        out.append(f'\t\t(property {q(pname)} {q(val)}\n\t\t\t(at 0 {y:g} 0)\n\t\t\t(effects (font (size 1.27 1.27)){" (hide yes)" if hide else ""})\n\t\t)')
    sub = name.replace('"', "")
    out.append(f'\t\t(symbol {q(sub + "_0_1")}\n\t\t\t(rectangle (start {-half_w:g} {half_h:g}) (end {half_w:g} {-half_h:g}) (stroke (width 0.254) (type default)) (fill (type background)))\n\t\t)')
    out.append(f'\t\t(symbol {q(sub + "_1_1")}')
    for side, lst, x, ang in (("L", left, -half_w - 2.54, 0), ("R", right, half_w + 2.54, 180)):
        for i, (num, pname, _) in enumerate(lst):
            y = half_h - 1.27 - 1.27 - i * pitch
            out.append(f'\t\t\t(pin passive line (at {x:g} {y:g} {ang}) (length 2.54) (name {q(pname)} (effects (font (size 1.27 1.27)))) (number {q(num)} (effects (font (size 1.27 1.27)))))')
    out.append("\t\t)\n\t)")
    return "\n".join(out)


def add_symbol_to_library(block, name, lib_path):
    """Insert a symbol block before the library's final ')'. Refuses duplicates."""
    p = Path(lib_path)
    t = p.read_text(encoding="utf-8")
    if re.search(r'^\s*\(symbol "%s"' % re.escape(name), t, re.M):
        raise FileExistsError(f"symbol {name} already in {p.name}")
    i = t.rstrip().rfind(")")
    p.write_text(t[:i].rstrip("\n") + "\n" + block + "\n)\n", encoding="utf-8", newline="\n")
    return p
