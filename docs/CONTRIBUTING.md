# Contributing

Follow the org rules in [Mecatron-EE-Rules](https://github.com/NTU-Mecatron/Mecatron-EE-Rules) (`ee-rules/rules/`). Use a branch. Open a PR. Get a review. Do not push to `main`.

## Get the repo
```
git clone --recurse-submodules https://github.com/NTU-Mecatron/Mecatron-Kicad.git
git submodule update --init   # if you cloned without submodules
```

## Layout
| Path | Content |
|---|---|
| `footprints/mecatron-lib.pretty/` | One `.kicad_mod` per footprint |
| `symbols/*.kicad_sym` | Symbol libraries (`mecatron-common1`, `mecatron-common2`) |
| `3dmodels/<Group>.3dshapes/` | STEP/STP models, one folder per part family |
| `docs/CATALOG.md` | Generated list. Do not edit by hand |

## Tools
- KiCad 10. `scripts/validate_library.py` uses `kicad-cli`.
- Python 3.11 or later. Use the standard library only.

## Add or change a footprint
1. Create a branch from `main`. Name it `feat/<part>` or `fix/<part>`.
2. Edit the footprint in the KiCad Footprint Editor. Save it in `mecatron-lib.pretty`.
3. Name it like the existing footprints. Keep the name safe for file systems. Patterns in use: `CONN_<series>-<F|M>_<Vertical|Horizontal>`, `FUSE-…`, `IC-<partno>`, `RELAY-…`, `SWITCH-…`, `CUS-…` (custom boards). The maintainers did not approve these patterns formally.
4. Fill in the description and the keywords.
5. Put the 3D model in `3dmodels/<Group>.3dshapes/`. Reference it as `${KICAD9_3RD_PARTY}/3dmodels/mecatron-kicad-lib/<Group>.3dshapes/<file>`. Do not use absolute paths. Do not use stock paths such as `${KICAD8_3DMODEL_DIR}`.
6. Make the pad numbers match the symbol pin numbers.
7. Follow the PCB rules in `ee-rules/rules/04-pcb.md`:
   - Silkscreen text: 1 mm high or more, stroke 0.1 mm or more.
   - Hide the reference designator on the silkscreen.
   - Mark pin 1. Exception: connectors.
   - Mark `+` at the positive pin of a connector.
8. SMD parts: the smallest size is 0603. Add the part to `parts-db/` with an LCSC number. Use Basic parts when possible. THT parts: add a supplier and a link.
9. Run `python -I scripts/validate_library.py` and `python -I scripts/generate_catalog.py`. Commit the part and the new catalog.
10. Add one line to `docs/CHANGELOG.md` under `[Unreleased]`.
11. Open a PR. A reviewer must work without KiCad. Add a render of the footprint (`kicad-cli fp export svg`), the 3D view and the validator output.

## Add a symbol
1. Add it to `symbols/mecatron-common1.kicad_sym` or `symbols/mecatron-common2.kicad_sym`.
2. Set `Footprint` to `mecatron-lib:<footprint name>`.
3. Fill in `Description`.
4. Run the two scripts from step 9 above.

## Do not
- Run `kicad-cli fp upgrade` on the whole library in a normal PR. It rewrites every file. Use a separate PR.
- Commit KiCad lock files (`~*.lck`) or backups.
