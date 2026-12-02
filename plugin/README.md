# Mecatron EE tools (KiCad IPC plugin)

Opens one window from the **PCB editor** toolbar with four services. Requires **KiCad 10** (IPC API) and `kicad-cli`.

| Tab | What it does |
|---|---|
| Parts | Search `parts-db/parts.csv` (LCSC/JLCPCB, THT sourcing, gaps per the component rules). |
| Rule check | Layout (`HDK/<Name>-vX`), retired `scottcjx-*` libraries, BOM packages < 0603, review package present, PCB edges on 1 mm grid, silkscreen text ≥ 1 mm, references hidden, and min track 0.2 mm / via 0.6/0.3 mm via `kicad-cli pcb drc` with the Mecatron design rules. |
| Review package | Writes `review/schematic-*.pdf`, `pcb-*.pdf`, `render-{top,bottom,iso}.png`, `bom-*.csv` with `kicad-cli`. |
| New part | Creates a rule-conformant footprint (SMD passive ≥ 0603, pin header with pin-1 mark or connector `+`) or a rectangle IC symbol in a Mecatron-Kicad checkout. Refuses sizes below 0603 and refuses to overwrite. **Always verify against the datasheet.** |

## Limits (read before relying on it)
- KiCad 9/10 only host IPC plugins in the **PCB editor**; schematic support arrives in KiCad 11. Schematic services work on files (checks, PDF, BOM). The plugin cannot place symbols in an open schematic.
- The IPC API cannot plot/export, so review output uses `kicad-cli`. Layer list and BOM columns are *proposed defaults* (see Mecatron-EE-Rules).
- Not checked by the tool: library-use intent, schematic aesthetics, PCB aesthetics beyond grid/silk text, THT sourcing in project BOMs.

## Verified vs. not verified
Verified (this repo's tests, KiCad 10.0.8, Windows): all logic modules; generated footprints/symbols load in KiCad; DRC rules fire; review package builds; the wx GUI constructs and searches in KiCad's bundled Python.
**Not verified in a live KiCad session:** that KiCad launches the action from the toolbar; that the plugin environment installs `kicad-python` from `requirements.txt` and provides wxPython; the board-detection code in `kicad_ctx.py` (falls back to a file dialog); installing through PCM (plugin.json placement inside the package; mixing a v2 package into the existing v1 `packages.json`). The zip is **not** published or added to `pcm/`.

## Develop / test
```
python -I -m unittest discover -s plugin/tests -v        # from repo root
"C:\Program Files\KiCad\10.0\bin\python.exe" plugin/plugins/mecatron_launcher.py [path\to\board.kicad_pcb]   # run the GUI standalone
python -I plugin/build_plugin.py                          # builds dist/mecatron-ee-tools-<ver>.zip
```
Manual install for testing: copy `plugin/plugins/` to `<Documents>\KiCad\10.0\plugins\com.mecatron.ee-tools\` (plus `data/` from the built zip), restart KiCad.
