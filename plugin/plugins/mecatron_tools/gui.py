"""wxPython GUI. Four tabs: Parts, Check, Review package, Wizard. Thin layer over the other modules."""
import threading
from pathlib import Path

import wx

from . import kicad_ctx, parts_db, review, rules, wizard


class _Base(wx.Panel):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app

    def log(self, text):
        wx.CallAfter(self.app.status.AppendText, text + "\n")


class PartsTab(_Base):
    COLS = ("id", "value", "mounting", "package", "lcsc", "jlc_class", "supplier", "status", "footprint")

    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.rows = parts_db.load()
        s = wx.BoxSizer(wx.VERTICAL)
        bar = wx.BoxSizer(wx.HORIZONTAL)
        self.q = wx.SearchCtrl(self)
        self.mount = wx.Choice(self, choices=["any", "smd", "tht"])
        self.mount.SetSelection(0)
        bar.Add(self.q, 1, wx.ALL, 4)
        bar.Add(self.mount, 0, wx.ALL, 4)
        s.Add(bar, 0, wx.EXPAND)
        self.list = wx.ListCtrl(self, style=wx.LC_REPORT | wx.LC_SINGLE_SEL)
        for i, c in enumerate(self.COLS):
            self.list.InsertColumn(i, c, width=120 if c != "footprint" else 260)
        s.Add(self.list, 1, wx.EXPAND | wx.ALL, 4)
        self.detail = wx.StaticText(self, label="")
        s.Add(self.detail, 0, wx.EXPAND | wx.ALL, 6)
        self.SetSizer(s)
        self.q.Bind(wx.EVT_TEXT, lambda e: self.refresh())
        self.mount.Bind(wx.EVT_CHOICE, lambda e: self.refresh())
        self.list.Bind(wx.EVT_LIST_ITEM_SELECTED, self.on_sel)
        self.refresh()
        if not self.rows:
            self.detail.SetLabel("parts.csv not found (reinstall the plugin or run from the repo)")

    def refresh(self):
        m = self.mount.GetStringSelection()
        self.cur = parts_db.search(self.rows, self.q.GetValue(), "" if m == "any" else m)
        self.list.DeleteAllItems()
        for r in self.cur:
            i = self.list.InsertItem(self.list.GetItemCount(), r[self.COLS[0]])
            for j, c in enumerate(self.COLS[1:], 1):
                self.list.SetItem(i, j, r[c])

    def on_sel(self, evt):
        r = self.cur[evt.GetIndex()]
        probs = parts_db.problems(r)
        self.detail.SetLabel(f"{r['description'] or r['value']}\n"
                             f"Source: {r['supplier_url'] or '-'}\n"
                             f"Gaps: {'; '.join(probs) if probs else 'none'}\n"
                             "Place via Add Symbol (A) in the schematic editor; KiCad 10 plugins cannot place symbols.")


class CheckTab(_Base):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        s = wx.BoxSizer(wx.VERTICAL)
        self.btn = wx.Button(self, label="Run Mecatron rule checks on this project")
        self.out = wx.TextCtrl(self, style=wx.TE_MULTILINE | wx.TE_READONLY | wx.HSCROLL)
        s.Add(self.btn, 0, wx.ALL, 6)
        s.Add(self.out, 1, wx.EXPAND | wx.ALL, 6)
        s.Add(wx.StaticText(self, label="Not checked automatically: library-use intent, schematic grid/labels, PCB aesthetics beyond grid/silk text, THT sourcing in BOMs."), 0, wx.ALL, 6)
        self.SetSizer(s)
        self.btn.Bind(wx.EVT_BUTTON, self.run)

    def run(self, _):
        pdir, pcb = self.app.project()
        if not pdir:
            return
        self.out.SetValue("running...\n")

        def work():
            f = rules.check_project_folder(pdir)
            if pcb:
                f += rules.check_pcb(pcb)
            for sch in sorted(Path(pdir).glob("*.kicad_sch")):
                f += rules.check_schematic(sch)
            fails = sum(x.level == "FAIL" for x in f)
            text = "\n".join(str(x) for x in f) + f"\n\n{fails} failure(s)"
            wx.CallAfter(self.out.SetValue, text)
        threading.Thread(target=work, daemon=True).start()


class ReviewTab(_Base):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        s = wx.BoxSizer(wx.VERTICAL)
        self.btn = wx.Button(self, label="Generate review package into <project>/review/")
        self.out = wx.TextCtrl(self, style=wx.TE_MULTILINE | wx.TE_READONLY)
        s.Add(self.btn, 0, wx.ALL, 6)
        s.Add(self.out, 1, wx.EXPAND | wx.ALL, 6)
        self.SetSizer(s)
        self.btn.Bind(wx.EVT_BUTTON, self.run)

    def run(self, _):
        pdir, pcb = self.app.project()
        cli = rules.find_kicad_cli()
        if not pdir:
            return
        if not cli:
            self.out.SetValue("kicad-cli not found")
            return
        self.out.SetValue("generating...\n")

        def work():
            steps = review.build(pdir, cli, pcb=pcb, progress=lambda m: None)
            lines = [f"{'OK  ' if ok else 'FAIL'} {label} {detail}" for label, ok, detail in steps]
            wx.CallAfter(self.out.SetValue, "\n".join(lines))
        threading.Thread(target=work, daemon=True).start()


class WizardTab(_Base):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        s = wx.FlexGridSizer(2, 8, 8)
        s.AddGrowableCol(1, 1)
        self.kind = wx.Choice(self, choices=["SMD passive (0603+)", "Pin header (non-connector, pin-1 mark)", "Pin header (connector, + mark)", "IC symbol (rectangle)"])
        self.kind.SetSelection(0)
        self.name = wx.TextCtrl(self)
        self.size = wx.TextCtrl(self, value="0603")
        self.pins = wx.TextCtrl(self, value="2")
        self.plus = wx.TextCtrl(self, value="1")
        self.pinlist = wx.TextCtrl(self, style=wx.TE_MULTILINE, value="1,VIN,L\n2,GND,L\n3,OUT,R")
        self.go = wx.Button(self, label="Create in library")
        self.out = wx.StaticText(self, label="")
        for lab, w in (("Type", self.kind), ("Name", self.name), ("SMD size", self.size), ("Pins (header)", self.pins),
                       ("Positive pin (connector)", self.plus), ("Symbol pins: number,name,L|R", self.pinlist)):
            s.Add(wx.StaticText(self, label=lab), 0, wx.ALIGN_CENTER_VERTICAL | wx.LEFT, 6)
            s.Add(w, 1, wx.EXPAND | wx.RIGHT, 6)
        s.Add(self.go, 0, wx.ALL, 6)
        s.Add(self.out, 1, wx.ALL, 6)
        self.SetSizer(s)
        self.go.Bind(wx.EVT_BUTTON, self.run)

    def run(self, _):
        lib = self.app.library_root()
        if not lib:
            return
        k = self.kind.GetSelection()
        name = self.name.GetValue().strip()
        try:
            if k == 3:
                pins = [tuple(x.strip() for x in ln.split(",")) for ln in self.pinlist.GetValue().splitlines() if ln.strip()]
                blk = wizard.ic_symbol(name, pins)
                p = wizard.add_symbol_to_library(blk, name, lib / "symbols" / "mecatron-common2.kicad_sym")
            else:
                if k == 0:
                    txt = wizard.smd_passive(name, self.size.GetValue().strip())
                else:
                    txt = wizard.pin_header(name, int(self.pins.GetValue()), connector=(k == 2),
                                            positive_pin=int(self.plus.GetValue()) if k == 2 and self.plus.GetValue().strip() else None)
                p = wizard.write_footprint(txt, name, lib / "footprints" / "mecatron-lib.pretty")
            self.out.SetLabel(f"Created {p}\nVerify against the datasheet, then run scripts/validate_library.py and open a PR.")
        except Exception as e:  # shown to the user, not swallowed
            self.out.SetLabel(f"Error: {e}")


class MainFrame(wx.Frame):
    def __init__(self, pcb=None):
        super().__init__(None, title="Mecatron EE tools", size=(980, 640))
        self._pcb = Path(pcb) if pcb else kicad_ctx.open_board_path()
        nb = wx.Notebook(self)
        self.status = wx.TextCtrl(self, style=wx.TE_MULTILINE | wx.TE_READONLY, size=(-1, 60))
        s = wx.BoxSizer(wx.VERTICAL)
        s.Add(nb, 1, wx.EXPAND)
        s.Add(self.status, 0, wx.EXPAND)
        self.SetSizer(s)
        for label, cls in (("Parts", PartsTab), ("Rule check", CheckTab), ("Review package", ReviewTab), ("New part", WizardTab)):
            nb.AddPage(cls(nb, self), label)
        self.status.AppendText(f"Board: {self._pcb or 'not detected (will ask)'}\n")

    def project(self):
        if not self._pcb:
            dlg = wx.FileDialog(self, "Select the .kicad_pcb", wildcard="*.kicad_pcb|*.kicad_pcb", style=wx.FD_OPEN)
            if dlg.ShowModal() != wx.ID_OK:
                return None, None
            self._pcb = Path(dlg.GetPath())
        return kicad_ctx.project_dir_for(self._pcb), self._pcb

    def library_root(self):
        dlg = wx.DirDialog(self, "Select your Mecatron-Kicad checkout (contains footprints/ and symbols/)")
        if dlg.ShowModal() != wx.ID_OK:
            return None
        p = Path(dlg.GetPath())
        if not (p / "footprints" / "mecatron-lib.pretty").is_dir():
            wx.MessageBox("Not a Mecatron-Kicad checkout", "Error")
            return None
        return p


def main(pcb=None):
    app = wx.App()
    MainFrame(pcb).Show()
    app.MainLoop()
