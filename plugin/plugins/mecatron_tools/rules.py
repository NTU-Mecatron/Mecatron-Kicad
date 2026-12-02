"""Mecatron EE rule checks (see Mecatron-EE-Rules). Returns Finding lists; never prints.

Checkable here: project layout, retired libraries, BOM package size, review package,
PCB: edge grid, silkscreen text height, hidden silkscreen references, track/via minimums (via kicad-cli DRC).
Not checkable: library-use intent, aesthetics, sourcing in project BOMs. Say so in the UI.
"""
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from . import sexpr

PROJ = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*-(v\d+|vX)$")
SMALL = re.compile(r"(?<!\d)(0201|0402|01005)(?!\d)")
GRID = 1.0
TOL = 1e-4


@dataclass
class Finding:
    level: str   # FAIL | WARN | INFO
    rule: str
    msg: str

    def __str__(self):
        return f"{self.level:4} [{self.rule}] {self.msg}"


def find_kicad_cli():
    p = shutil.which("kicad-cli")
    if p:
        return p
    for base in (r"C:\Program Files\KiCad", "/Applications/KiCad/KiCad.app/Contents/MacOS", "/usr/bin"):
        for ver in ("10.0", "11.0", ""):
            for exe in ("kicad-cli.exe", "kicad-cli"):
                c = Path(base) / ver / "bin" / exe if ver else Path(base) / exe
                if c.exists():
                    return str(c)
    return None


# ---------------------------------------------------------------- project level
def check_project_folder(project_dir):
    """project_dir = folder containing the .kicad_pro."""
    d = Path(project_dir).resolve()
    out = []
    pros = list(d.glob("*.kicad_pro"))
    if not pros:
        return [Finding("WARN", "layout", f"no .kicad_pro in {d}")]
    if d.parent.name != "HDK":
        out.append(Finding("FAIL", "layout", f"{d.name}: project folder must be directly under HDK/"))
    if not PROJ.match(d.name):
        out.append(Finding("FAIL", "layout", f"{d.name}: folder must match <Name>-v<N> or <Name>-vX, no spaces"))
    if " " in pros[0].stem:
        out.append(Finding("FAIL", "layout", f"{pros[0].name}: spaces in project file name"))
    mec = 0
    for f in list(d.rglob("*.kicad_sch")) + list(d.rglob("*.kicad_pcb")):
        t = f.read_text(encoding="utf-8", errors="replace")
        mec += len(re.findall(r"mecatron-lib:|mecatron-common", t))
        if "scottcjx" in t:
            out.append(Finding("FAIL", "library", f"{f.name}: references retired scottcjx-* library"))
    out.append(Finding("INFO", "library", f"{mec} Mecatron library reference(s) (cannot judge whether more were possible)"))
    for b in d.rglob("*.csv"):
        if re.search("bom", b.name, re.I):
            for i, line in enumerate(b.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if SMALL.search(line):
                    out.append(Finding("FAIL", "parts", f"{b.name}:{i}: package smaller than 0603"))
    out += check_review_package(d)
    return out


def check_review_package(project_dir):
    rv = Path(project_dir) / "review"
    if not rv.is_dir():
        return [Finding("FAIL", "review", "missing review/ folder")]
    out = []
    for label, pat in (("schematic PDF", "schematic*.pdf"), ("PCB PDF", "pcb*.pdf"), ("BOM", "bom*.csv")):
        if not list(rv.glob(pat)):
            out.append(Finding("FAIL", "review", f"review/: missing {label} ({pat})"))
    if not any(rv.glob(f"render*.{e}") for e in ("png", "jpg", "jpeg")):
        out.append(Finding("FAIL", "review", "review/: missing PCB renders (render*.png|jpg)"))
    return out


# ---------------------------------------------------------------- PCB file
def _num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def _layer(node):
    c = sexpr.child(node, "layer")
    return c[1] if c and len(c) > 1 else ""


def _hidden(node):
    for c in node[1:]:
        if c == "hide":
            return True
        if isinstance(c, list) and c and c[0] == "hide" and (len(c) < 2 or c[1] == "yes"):
            return True
    eff = sexpr.child(node, "effects")
    return bool(eff and _hidden(eff))


def _font_height(node):
    eff = sexpr.child(node, "effects")
    font = sexpr.child(eff, "font") if eff else None
    size = sexpr.child(font, "size") if font else None
    if size and len(size) >= 3:
        a, b = _num(size[1]), _num(size[2])
        if a is not None and b is not None:
            return min(a, b)
    return None


def _off_grid(v):
    return abs(v / GRID - round(v / GRID)) > TOL


def check_pcb_text_and_edges(pcb_path):
    tree = sexpr.parse(Path(pcb_path).read_text(encoding="utf-8", errors="replace"))
    out = []
    # edges on 1 mm grid (endpoints of lines/arcs/rects, centres of circles, poly points)
    bad = 0
    for kind in ("gr_line", "gr_arc", "gr_rect", "gr_circle", "gr_poly"):
        for n in sexpr.find_all(tree, kind):
            if _layer(n) != "Edge.Cuts":
                continue
            pts = []
            for key in ("start", "end", "center"):
                c = sexpr.child(n, key)
                if c and len(c) >= 3:
                    pts.append((_num(c[1]), _num(c[2])))
            if kind == "gr_poly":
                for xy in sexpr.find_all(sexpr.child(n, "pts") or [], "xy"):
                    pts.append((_num(xy[1]), _num(xy[2])))
            for x, y in pts:
                if x is None or y is None:
                    continue
                if _off_grid(x) or _off_grid(y):
                    bad += 1
                    out.append(Finding("FAIL", "pcb-grid", f"Edge.Cuts {kind} point ({x:g}, {y:g}) is off the 1 mm grid"))
    if not bad and any(_layer(n) == "Edge.Cuts" for k in ("gr_line", "gr_arc", "gr_rect", "gr_circle", "gr_poly")
                       for n in sexpr.find_all(tree, k)):
        out.append(Finding("INFO", "pcb-grid", "all Edge.Cuts end points are on the 1 mm grid"))
    # silkscreen text
    for kind in ("gr_text", "property", "fp_text"):
        for n in sexpr.find_all(tree, kind):
            lay = _layer(n)
            if "SilkS" not in lay:
                continue
            label = n[1] if len(n) > 1 else kind
            is_ref = (kind == "property" and n[1] == "Reference") or (kind == "fp_text" and n[1] == "reference")
            if is_ref:
                if not _hidden(n):
                    out.append(Finding("FAIL", "pcb-silk", f"reference designator {n[2] if len(n)>2 else ''} is visible on silkscreen (must be hidden)"))
                continue
            if _hidden(n):
                continue
            h = _font_height(n)
            if h is not None and h < 1.0 - TOL:
                out.append(Finding("FAIL", "pcb-silk", f"silkscreen text '{label}' height {h:g} mm is below 1 mm"))
    return out


def run_drc(pcb_path, kicad_cli=None, dru_path=None):
    """Run kicad-cli DRC on a temp copy with the Mecatron design rules. Returns findings."""
    cli = kicad_cli or find_kicad_cli()
    if not cli:
        return [Finding("WARN", "drc", "kicad-cli not found; DRC (min track 0.2 mm, via 0.6/0.3 mm) not run")]
    pcb = Path(pcb_path)
    here = Path(__file__).resolve()
    dru = Path(dru_path) if dru_path else next(
        (c for c in (here.parents[1] / "data" / "mecatron.kicad_dru",                      # installed plugin
                     here.parents[3] / "ee-rules" / "template" / "mecatron.kicad_dru") if c.exists()),
        here.parents[1] / "data" / "mecatron.kicad_dru")
    if not dru.exists():
        return [Finding("WARN", "drc", f"design-rule template not found: {dru}")]
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        shutil.copy(pcb, d / "b.kicad_pcb")
        pro = pcb.with_suffix(".kicad_pro")
        (d / "b.kicad_pro").write_text(pro.read_text(encoding="utf-8") if pro.exists() else "{}", encoding="utf-8")
        shutil.copy(dru, d / "b.kicad_dru")
        r = subprocess.run([cli, "pcb", "drc", str(d / "b.kicad_pcb"), "-o", str(d / "r.txt")],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        rep = (d / "r.txt").read_text(encoding="utf-8", errors="replace") if (d / "r.txt").exists() else ""
    if not rep:
        return [Finding("WARN", "drc", f"DRC produced no report: {r.stderr[:200]}")]
    out = []
    for m in re.finditer(r"\[(\w+)\]: ([^\n]*?)\(rule 'Mecatron[^\n]*\n(?:[^\n]*\n)?\s+@\(([^)]*)\)", rep):
        out.append(Finding("FAIL", "drc", f"{m.group(1)} at ({m.group(3)}): {m.group(2).strip()}"))
    if not out:
        out.append(Finding("INFO", "drc", "no Mecatron track/via violations (other DRC results not evaluated here)"))
    return out


def check_pcb(pcb_path, kicad_cli=None, dru_path=None):
    return check_pcb_text_and_edges(pcb_path) + run_drc(pcb_path, kicad_cli, dru_path)


# ---------------------------------------------------------------- schematic (file based)
def check_schematic(sch_path):
    """Schematic checks from the file only. KiCad 10 cannot host schematic plugins, so this reads files."""
    t = Path(sch_path).read_text(encoding="utf-8", errors="replace")
    out = []
    if "scottcjx" in t:
        out.append(Finding("FAIL", "library", f"{Path(sch_path).name}: references retired scottcjx-* library"))
    for m in re.finditer(r'\(property "Footprint" "([^"]*)"', t):
        if SMALL.search(m.group(1)):
            out.append(Finding("FAIL", "parts", f"footprint {m.group(1)} is smaller than 0603"))
    out.append(Finding("INFO", "schematic", "grid, labels, section and annotation rules are REVIEW-only (not checked)"))
    return out
