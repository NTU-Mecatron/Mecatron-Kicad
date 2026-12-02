# Contributing to the library

Follows the review rules in the SOP (branch → PR → review; no direct pushes to `main`).

## Layout
| Path | Contents |
|---|---|
| `footprints/mecatron-lib.pretty/` | one `.kicad_mod` per footprint |
| `symbols/*.kicad_sym` | symbol libraries (`mecatron-common1/2`) |
| `3dmodels/<Group>.3dshapes/` | STEP/STP models, grouped by part family |
| `custom-components/` | source KiCad projects used to design custom parts (not shipped in the PCM zip) |
| `docs/CATALOG.md` | **generated** list of everything above |

## Tooling
- KiCad 10 (matches the newest files; `kicad-cli` is used by `scripts/validate_library.py`).
- Python 3.11+ (stdlib only).

## Adding or changing a footprint
1. Branch from `main` (`feat/<part>` or `fix/<part>`).
2. Edit in KiCad's Footprint Editor, saving into `mecatron-lib.pretty`.
3. Name it following the existing pattern (observed, not formally ratified):
   `CONN_<series>-<F|M>_<Vertical|Horizontal>`, `FUSE-…`, `IC-<partno>`, `RELAY-…`, `SWITCH-…`, `CUS-…` for custom boards. Keep names filesystem-safe.
4. Fill in **Description** and **Keywords/tags**.
5. Add the 3D model under `3dmodels/<Group>.3dshapes/` and reference it as
   `${KICAD9_3RD_PARTY}/3dmodels/mecatron-kicad-lib/<Group>.3dshapes/<file>` (the form used by 27 of the current footprints).
   Do **not** use absolute paths (`/Users/...`) or `${KICAD8_3DMODEL_DIR}`-style stock paths for Mecatron parts.
6. Pad numbering must match the symbol's pin numbers.
7. Run `python -I scripts/validate_library.py` and `python -I scripts/generate_catalog.py`; commit both the part and the regenerated catalog.
8. Add a line to `docs/CHANGELOG.md` under `[Unreleased]`.
9. Open a PR; include a screenshot of the footprint and the 3D view.

## Adding a symbol
Add it to `symbols/mecatron-common1.kicad_sym` or `…common2.kicad_sym`, set `Footprint` to `mecatron-lib:<footprint name>`, fill in `Description`, then run the same two scripts.

## Do not
- Run `kicad-cli fp upgrade` on the whole library as a drive-by — it rewrites every file (mixed format versions are currently tolerated). Do it as its own PR.
- Commit KiCad lock files (`~*.lck`) or backups.
