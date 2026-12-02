# Mecatron EE tools (KiCad plugin)

This plugin opens one window from the PCB editor toolbar. It needs KiCad 10 and `kicad-cli`.

## Tabs
| Tab | Function |
|---|---|
| Parts | Search `parts-db/parts.csv`. Shows LCSC, JLCPCB class, sourcing and gaps. |
| Rule check | Checks the project against the Mecatron rules. See the list below. |
| Review package | Writes `review/schematic-*.pdf`, `pcb-*.pdf`, `render-{top,bottom,iso}.png` and `bom-*.csv` with `kicad-cli`. |
| New part | Makes a footprint or a symbol in a Mecatron-Kicad checkout. |

Rule checks:
- Project folder `HDK/<Name>-vX`.
- Retired `scottcjx-*` libraries.
- BOM packages smaller than 0603.
- Review package present.
- PCB edges on the 1 mm grid.
- Silkscreen text 1 mm high or more.
- Reference designators hidden on silkscreen.
- Minimum track 0.2 mm and minimum via 0.6 mm / 0.3 mm. These use `kicad-cli pcb drc` with `mecatron.kicad_dru`.

New part:
- SMD passive: 0603, 0805 or 1206. The plugin refuses sizes below 0603.
- Pin header: marks pin 1, or marks `+` for a connector.
- IC symbol: a rectangle with the pins that you list.
- The plugin never overwrites a file.
- **Check each new part against the datasheet.**

## Limits
1. KiCad 10 runs plugins in the PCB editor only. KiCad 11 adds the schematic editor. Schematic services work on files. The plugin cannot place symbols in an open schematic.
2. The KiCad IPC API cannot plot or export. The review package uses `kicad-cli`. The layer list and BOM columns are proposed defaults.
3. The plugin does not check these items: library-use intent, schematic style, PCB style (except grid and silkscreen text), THT sourcing in project BOMs.

## Test status
Tested (KiCad 10.0.8, Windows):
- All logic modules (9 unit tests).
- KiCad loads the generated footprints and symbols.
- The DRC rules flag a bad track and a bad via.
- The review package builds.
- The window opens and searches in the Python that KiCad includes.

**Not tested in a live KiCad:**
- Start from the toolbar.
- Install of `kicad-python` from `requirements.txt`.
- Detection of the open board (`kicad_ctx.py`). If it fails, the plugin asks for the file.
- Install through PCM.

Nobody published the zip. `pcm/` and `generateLib.py` are unchanged.

## Develop and test
```
python -I -m unittest discover -s plugin/tests -v
"C:\Program Files\KiCad\10.0\bin\python.exe" plugin/plugins/mecatron_launcher.py [board.kicad_pcb]
python -I plugin/build_plugin.py
```

## Manual install (for tests)
1. Run `python -I plugin/build_plugin.py`.
2. Unzip the `plugins/` folder of the zip into `<Documents>\KiCad\10.0\plugins\com.mecatron.ee-tools\`.
3. Enable the API in KiCad (Preferences, Plugins). Restart KiCad.
