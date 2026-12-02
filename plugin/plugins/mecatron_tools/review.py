"""Review package generator (rules/06-review-and-push.md): kicad-cli -> HDK/<Project>/review/.

Needs KiCad 10 `kicad-cli` (the IPC API cannot plot/export). Layer list and BOM columns are
PROPOSED defaults in the rules repo; adjust via arguments.
"""
import subprocess
from pathlib import Path

DEFAULT_PCB_LAYERS = "F.Cu,B.Cu,F.SilkS,B.SilkS,F.Mask,B.Mask,F.Fab,B.Fab,Edge.Cuts"
BOM_FIELDS = "Reference,Value,Footprint,${QUANTITY},LCSC"
BOM_GROUP = "Value,Footprint,LCSC"


def _run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout + r.stderr).strip()


def build(project_dir, kicad_cli, sch=None, pcb=None, layers=DEFAULT_PCB_LAYERS, progress=print):
    """Returns list of (step, ok, detail). Never raises for tool failures."""
    d = Path(project_dir)
    rv = d / "review"
    rv.mkdir(exist_ok=True)
    sch = Path(sch) if sch else next(iter(sorted(d.glob("*.kicad_sch"))), None)
    pcb = Path(pcb) if pcb else next(iter(sorted(d.glob("*.kicad_pcb"))), None)
    name = d.name
    steps = []

    def step(label, cmd, produces):
        progress(f"{label} ...")
        code, out = _run(cmd)
        ok = code == 0 and Path(produces).exists()
        steps.append((label, ok, "" if ok else out[-300:] or f"exit {code}"))

    if sch:
        step("schematic PDF", [kicad_cli, "sch", "export", "pdf", str(sch), "-o", str(rv / f"schematic-{name}.pdf")],
             rv / f"schematic-{name}.pdf")
        step("BOM", [kicad_cli, "sch", "export", "bom", str(sch), "-o", str(rv / f"bom-{name}.csv"),
                     "--fields", BOM_FIELDS, "--group-by", BOM_GROUP], rv / f"bom-{name}.csv")
    else:
        steps.append(("schematic PDF + BOM", False, "no .kicad_sch in project folder"))
    if pcb:
        step("PCB PDF", [kicad_cli, "pcb", "export", "pdf", str(pcb), "-o", str(rv / f"pcb-{name}.pdf"),
                         "--layers", layers, "--mode-multipage"], rv / f"pcb-{name}.pdf")
        for tag, extra in (("top", ["--side", "top"]), ("bottom", ["--side", "bottom"]),
                           ("iso", ["--rotate", "-45,0,45"])):
            out = rv / f"render-{tag}.png"
            step(f"render {tag}", [kicad_cli, "pcb", "render", str(pcb), "-o", str(out), *extra], out)
    else:
        steps.append(("PCB PDF + renders", False, "no .kicad_pcb in project folder"))
    return steps
