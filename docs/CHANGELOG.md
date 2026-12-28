# Changelog
All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> Entries for v1.0.1–v1.1.5 were backfilled on 2026-12-02 from git history and merged PRs. Release tags are
> created by CI on side commits (see [RELEASING.md](RELEASING.md)), so a tag's contents are
> "its base commit on `main` + a `metadata.json` bump". Tags v1.0.3 never existed.

## [Unreleased]
- Fixed (breaking for placed parts): `CONN_MR30PW-F_Horizontal` had U and W swapped, so U met W on `CONN_MR30PW-M_Horizontal`. Boards that already use it need their U and W tracks checked before updating the footprint. Added a pin-1 dot and key marks to `CONN_MR30PB-F_Vertical`.
- Added: SAUVC box board-to-board connectors, 31 footprints with embedded 3D models and 31 symbols: `CONN_SLOT-{J,VCU,UIO,VN,PWR,SW,EIO,ESC-A,ESC-B}_{Card,Backplane-Power,Backplane-Signal}`, `CONN_LINK_2x10_Backplane-{Power,Signal}` and `CONN_T-LINK_2x25_{Header-RA,Socket}`. `SLOT-VCU` and `SLOT-UIO` have the same pads but their own footprints, because the silkscreen names every pin (style of the `Aess` / `Cess Connector` footprints). Pin assignment follows the SAUVC box model: check it before laying out a board. Not checked on real parts.
- Added: 5 breakout modules, each with a symbol (`mecatron-common2`), a footprint and an embedded 3D model. `CUS-M100_Jetson-Carrier_40P` / `M100_40P`, `CUS-DG-1108_8P-GbE-Switch` / `DG-1108`, `CUS-USB2-Hub_FE1.1s` / `USB2-Hub_FE1.1s`, `CUS-CR3520_Buck` / `CR3520`, `CUS-XHR_Boost` / `XHR_Boost`. Not checked on real parts: the hub and the M100 header positions come from listing photos (about 0.2 mm).
- Fixed footprints from the audit (PCB rules): pin-1 marker (silkscreen dot) on `CUS-IP5306 LiPo Charger`, `ESP32-C3-SuperMini`, `ESP32-S3-DevKitC` (+ Original), `ESP32-S3-SuperMini`, `FK407ZG` (pad 1A), `Lipo_Charge`, `Teensy40`; silkscreen `+` on `CONN-XT90PB-F/M_Vertical` and `CONN_XT60-F/M_Vertical`; courtyards redrawn or enlarged on `CP_Radial_D10.0mm_P5.00mm`, `CUS-IP5306 LiPo Charger`, `CUS-TPS54560 KangWeiTech`, `FK407ZG`, `FUSE-MIDI-BOLTDOWN`, `Teensy40`, `ESP32-S3-DevKitC`, `Lipo_Charge`, and the connectors above. Anchors moved to the new courtyard centres where the courtyard changed (up to 0.72 mm). `RELAY-G8PM1AW7RDC12`: pads renamed to the symbol's numbering 1 to 6 (was 14, 14, A1, 13, 13, A2), pin-1 dot added. Boards that already routed this footprint by its old pad names need the nets checked.
- Fixed: `CP_Radial_D10.0mm_P5.00mm` anchor is back on the pad center (its courtyard is a flat line, so centring on it moved the anchor the wrong way in the earlier anchor change).
- Added `scripts/audit_footprints.py` (report-only audit against the PCB rules) and an `--at` option for `scripts/recenter_footprints.py`.
- Changed: symbol `Conn_UVW` pin names `Pin_1..3` are now `U`, `V`, `W`; its footprint filter now also matches `mecatron-lib:CONN_MR*`. Pin numbers (`u`, `v`, `w`) are unchanged.
- Added (draft, not reviewed in a live KiCad): 5 Amass connector footprints with simple 3D models: `CONN_MR30PB-F_Vertical`, `CONN_MR30PW-M_Horizontal`, `CONN_MR30PW-F_Horizontal`, `CONN_MR60PB-M_Vertical`, `CONN_MR60PW-M_Horizontal`. Generator: `scripts/gen_mr_connectors.py`. Pins are marked U, V, W on the silkscreen; pads are named `u`, `v`, `w` to match the symbol `Conn_UVW`.
- Changed (breaking for placed parts): moved the anchor (origin) of 21 footprints to the center of the courtyard (org rule). Pads and 3D models keep their shape; their position relative to the origin changes. Boards that update these footprints see them shift by up to ~10 mm. Script: `scripts/recenter_footprints.py`.
- Changed: reference designators are now hidden on the silkscreen in 24 footprints (org PCB rule). No pad, outline or 3D change.
- Docs: PCM install guide, contributing/release guides, generated component catalog, AGENTS.md/CLAUDE.md, `.claude/` skills, audit log.
- Added `parts-db/` (frequently used parts, rule validator) and `scripts/` (library validator, catalog generator).
- Added `plugin/`: Mecatron EE tools KiCad IPC plugin (parts DB, rule checks, review package, new-part wizard) — unpublished, not yet verified in a live KiCad.
- Added org rules as the `ee-rules/` submodule (Mecatron-EE-Rules).
- Fixed: broken 3D model links on `CONN_JST_XH_B3B-XH-AM_1x03_P2.50mm_Vertical` and `RELAY-G8PM1AW7RDC12`.
- Removed: `docs/SOP.md` (moved to Mecatron-EE-Rules), `component-directory/` (replaced by `parts-db/`), `custom-components/` source projects, 5 unreferenced 3D models (MR30PB-FB/M, ATO/MiniBlade/NanoLite fuses) — all recoverable from git history; placeholder docs/HDK, docs/SDK, docs/datasheets index files and `test.txt`.
- Open elsewhere: #23 (fix BUTR_0850 fuse silkscreen).

## [v1.1.5] - 2026-10-19
- Docs: README update (PR #24). No library content change.

## [v1.1.4] - 2026-10-19
- Docs: README update.

## [v1.1.3] - 2026-10-06
- Added `R_2512_6332Metric` footprint (PR #21).

## [v1.1.2] - 2026-10-06
- Added `3S_Holder` footprint and 3D model (PR #22).

## [v1.1.1] - 2026-10-06
- BUTR_0850 fuse footprint fixes: rectangles replaced by pads (PR #20).

## [v1.1.0] - 2026-10-06
- Footprint fixes (PR #18): XT90PW line width 0.15, full exposed copper under standoffs, removed the BUTR_0850 variant with holes, new BUTR_0850 3D model.
- XT90 silkscreen fix, overlapping silkscreen removed (PR #17).
- `4S_Holder`: pin labels match `Conn_02x04_Odd_Even`, exposed pads removed, 3D link fixed (PR #16).

## [v1.0.13] - 2026-10-04
- Added BUTR-0850 fuse standoff footprint + 3D models, `4S_Holder` symbol and footprint.
- Fixed XT90 horizontal female name; added model links for XT30 vertical (PR #13).

## [v1.0.12] - 2026-09-23
- Added Mecatron logo footprint (PR #12).

## [v1.0.11] - 2026-09-21
- Added LM74502 3D model (PR #11); fuse option with no holes (PR #9).

## [v1.0.10] - 2026-09-21
- Updated XT90 footprint source (PR #8).

## [v1.0.7 – v1.0.9] - 2026-09-20
- Connector naming updated, XT90 added, old footprints removed (PR #7). Build script creates `pcm/` and `dist/` (PR #5).

## [v1.0.1 – v1.0.6] - 2026-09-15 … 2026-09-18
- Initial PCM packaging: metadata.json, `generateLib.py`, GitHub Pages hosting, release workflow, library rename, footprint/3D-model linking and naming, SN74LVC1G17 buffer IC footprint, logo.
