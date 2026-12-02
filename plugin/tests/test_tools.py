"""Run:  python -I -m unittest discover -s plugin/tests -v   (from repo root)
Tests that need kicad-cli are skipped when it is not installed."""
import csv, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "plugin" / "plugins"))
from mecatron_tools import parts_db, review, rules, sexpr, wizard  # noqa: E402

CLI = rules.find_kicad_cli()
PCB = """(kicad_pcb (version 20260206) (generator "pcbnew") (generator_version "10.0")
 (general (thickness 1.6) (legacy_teardrops no)) (paper "A4")
 (layers (0 "F.Cu" signal) (2 "B.Cu" signal) (25 "F.SilkS" user "F.Silkscreen") (44 "Edge.Cuts" user))
 (setup (pad_to_mask_clearance 0)) (net 0 "") (net 1 "N1")
 (gr_rect (start 0 0) (end 20 20.5) (stroke (width 0.1) (type default)) (fill no) (layer "Edge.Cuts") (uuid "11111111-1111-1111-1111-111111111111"))
 (gr_text "tiny" (at 5 5 0) (layer "F.SilkS") (uuid "44444444-4444-4444-4444-444444444444") (effects (font (size 0.8 0.8) (thickness 0.1))))
 (gr_text "ok" (at 8 8 0) (layer "F.SilkS") (uuid "55555555-5555-5555-5555-555555555555") (effects (font (size 1 1) (thickness 0.15))))
 (segment (start 5 5) (end 10 5) (width 0.1) (layer "F.Cu") (net 1) (uuid "22222222-2222-2222-2222-222222222222"))
 (via (at 12 12) (size 0.5) (drill 0.2) (layers "F.Cu" "B.Cu") (net 1) (uuid "33333333-3333-3333-3333-333333333333")))
"""
SCH = """(kicad_sch (version 20260101) (generator "eeschema") (generator_version "10.0")
 (uuid "66666666-6666-6666-6666-666666666666") (paper "A4") (lib_symbols)
 (sheet_instances (path "/" (page "1"))))
"""


class T(unittest.TestCase):
    def test_sexpr(self):
        t = sexpr.parse('(a "b c" (d 1) e)')
        self.assertEqual(t, ["a", "b c", ["d", "1"], "e"])

    def test_parts_db(self):
        rows = parts_db.load()
        self.assertGreaterEqual(len(rows), 29)
        self.assertTrue(parts_db.search(rows, "100n"))
        self.assertTrue(any("sourcing" in p for r in rows if r["mounting"] == "tht" for p in parts_db.problems(r)))

    def test_wizard_rejects_small(self):
        with self.assertRaises(ValueError):
            wizard.smd_passive("R_0402", "0402")
        with self.assertRaises(ValueError):
            wizard.smd_passive("bad name", "0603")

    def test_wizard_dupe_protection(self):
        with tempfile.TemporaryDirectory() as d:
            t = wizard.smd_passive("R_0603_test", "0603")
            wizard.write_footprint(t, "R_0603_test", d)
            with self.assertRaises(FileExistsError):
                wizard.write_footprint(t, "R_0603_test", d)

    def test_pcb_checks(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "b.kicad_pcb"
            p.write_text(PCB, encoding="utf-8")
            f = rules.check_pcb_text_and_edges(p)
            msgs = " | ".join(map(str, f))
            self.assertIn("off the 1 mm grid", msgs)      # 20.5 edge
            self.assertIn("'tiny' height 0.8", msgs)
            self.assertNotIn("'ok'", msgs)

    def test_layout_and_bom(self):
        with tempfile.TemporaryDirectory() as d:
            proj = Path(d) / "HDK" / "Bad Name"
            proj.mkdir(parents=True)
            (proj / "x.kicad_pro").write_text("{}")
            (proj / "bom.csv").write_text("Ref,FP\nC1,C_0402_1005Metric\n")
            msgs = " | ".join(map(str, rules.check_project_folder(proj)))
            self.assertIn("folder must match", msgs)
            self.assertIn("smaller than 0603", msgs)
            self.assertIn("missing review/", msgs)

    @unittest.skipUnless(CLI, "kicad-cli not installed")
    def test_generated_footprints_load_in_kicad(self):
        import subprocess
        with tempfile.TemporaryDirectory() as d:
            pretty = Path(d) / "t.pretty"
            pretty.mkdir()
            wizard.write_footprint(wizard.smd_passive("R_0603_t", "0603"), "R_0603_t", pretty)
            wizard.write_footprint(wizard.pin_header("HDR_conn", 3, connector=True, positive_pin=1), "HDR_conn", pretty)
            wizard.write_footprint(wizard.pin_header("HDR_plain", 4, connector=False), "HDR_plain", pretty)
            out = Path(d) / "svg"
            out.mkdir()
            r = subprocess.run([CLI, "fp", "export", "svg", str(pretty), "-o", str(out)], capture_output=True, text=True)
            self.assertEqual(len(list(out.glob("*.svg"))), 3, r.stdout + r.stderr)
            svg = (out / "HDR_conn.svg").read_text(encoding="utf-8")
            self.assertIn("+", svg.replace("<", " "))  # '+' stroke text present is checked visually in the report

    @unittest.skipUnless(CLI, "kicad-cli not installed")
    def test_symbol_loads_in_kicad(self):
        import subprocess
        with tempfile.TemporaryDirectory() as d:
            lib = Path(d) / "s.kicad_sym"
            lib.write_text('(kicad_symbol_lib (version 20241209) (generator "x") (generator_version "9.0")\n)\n', encoding="utf-8")
            blk = wizard.ic_symbol("TESTIC", [("1", "VIN", "L"), ("2", "GND", "L"), ("3", "OUT", "R")], "t")
            wizard.add_symbol_to_library(blk, "TESTIC", lib)
            with self.assertRaises(FileExistsError):
                wizard.add_symbol_to_library(blk, "TESTIC", lib)
            out = Path(d) / "o"
            out.mkdir()
            r = subprocess.run([CLI, "sym", "export", "svg", str(lib), "-o", str(out)], capture_output=True, text=True)
            self.assertTrue(list(out.glob("*.svg")), r.stdout + r.stderr)

    @unittest.skipUnless(CLI, "kicad-cli not installed")
    def test_drc_and_review(self):
        with tempfile.TemporaryDirectory() as d:
            proj = Path(d) / "HDK" / "T-vX"
            proj.mkdir(parents=True)
            (proj / "T.kicad_pcb").write_text(PCB, encoding="utf-8")
            (proj / "T.kicad_sch").write_text(SCH, encoding="utf-8")
            (proj / "T.kicad_pro").write_text("{}")
            f = rules.run_drc(proj / "T.kicad_pcb", CLI)
            msgs = " | ".join(map(str, f))
            self.assertIn("track_width", msgs)
            self.assertIn("via_diameter", msgs)
            steps = review.build(proj, CLI, progress=lambda m: None)
            ok = {s[0]: s[1] for s in steps}
            print("\nreview steps:", ok, [s[2] for s in steps if not s[1]])
            self.assertTrue(ok.get("PCB PDF"), steps)
            self.assertTrue(ok.get("schematic PDF"), steps)


if __name__ == "__main__":
    unittest.main()
