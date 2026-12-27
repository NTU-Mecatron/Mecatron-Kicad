# Audit Log — Mecatron-Kicad library maintenance

Append-only. One entry per action taken by the maintainer agent (Claude). Newest at the bottom.

## 2026-12-02 — Session start: read-only survey
Actions (all read-only; no files in tracked content modified):
- `git fetch --all --prune`; reviewed branches, tags, `gh pr list`.
- Read `.github/workflows/release.yml`, `generateLib.py`, `metadata.json`, `docs/*`, SOP from `documentation-sop`.
- Checked toolchain: KiCad 7.0 and 8.0 installed (`kicad-cli` present); python 3.11, node, gh present.

Findings:
1. Branches: `main` (d699c1f); `origin/documentation-sop` (PR #14, OPEN, 1 commit: PCM install guide + SOP, review required); `origin/fix_fuse` (PR #23, OPEN, 1 commit rewriting FUSE-MIDI-STANDOFF_BUTR_0850_NO_HOLE.kicad_mod, review required, empty PR body).
2. Release tags v1.1.0–v1.1.5 are bot commits ("Release vX") that live OFF main (workflow commits metadata.json bump on a detached checkout and pushes only the tag). Consequence: `main:metadata.json` still says version 1.0.6 while the latest release is v1.1.5.
3. `docs/CHANGELOG.md` is an unfilled template (no entries for v1.0.x–v1.1.x).
4. `docs/README.md` contains a "To Do" (add 3D models to footprints missing them; un-embed midi-fuse standoff 3D model). `test.txt` is an empty stray file on main.
5. Footprint file-format versions are MIXED: 36 × 20241229 (KiCad 9), 2 × 20240108 (KiCad 8), 4 × 20260206 (KiCad 10). Symbols 20241209 (KiCad 9). Installed KiCad 7/8 cannot open the newest ones. (Initial note claiming all were 20260206 was wrong — corrected.)
6. Library: 42 footprints, 32 symbols (19 + 13; an earlier count of 55 wrongly included sub-units), 32 3D-model files in 6 dirs.

Open questions asked of the user: see conversation (scope, log location, tooling, PR handling).

## 2026-12-02 — New requirement from user
- Create (a) documentation for the library and (b) documentation for AI agents so future maintainers can use AI from the start. Awaiting answers on scope/location before writing (nothing written yet).
- Created this file (AUDIT_LOG.md, untracked, repo root) and two memory notes outside the repo.

## 2026-12-02 — User decisions
- Delivery: new branch `docs/maintainer-docs` + PR to main; AUDIT_LOG.md is committed.
- Docs scope: component catalog, contributing guide, release process, CHANGELOG backfill (v1.0.x–v1.1.5).
- Agent docs: AGENTS.md (+ CLAUDE.md pointer) and `.claude/` skills + MCP config.
- Tooling: install newer KiCad for validation/rendering.
- PRs #14, #23: review only, report back; no merge, no GitHub comments.

## 2026-12-02 — Tooling installed
- `winget install KiCad.KiCad` -> KiCad 10.0.8 at `C:\Program Files\KiCad.0` (UAC accepted by user's machine). Reason: user approved; needed to load/render format-20260206 files.
- Verified: kicad-cli 10.0.8 loads all 42 footprints (SVG export) and all 32 symbols. `fp upgrade` run on a scratch COPY only (repo untouched) — it rewrites all files to 20260206, so NOT applied.

## 2026-12-02 — PR review (read-only; nothing posted to GitHub)
- PR #23 `fix_fuse` (jerryrzhang): one file, FUSE-MIDI-STANDOFF_BUTR_0850_NO_HOLE.kicad_mod. Removes the outer silkscreen box lines at x=±20 and regenerates all UUIDs. No pad/model changes seen in the diff. Empty PR body. Mergeable, review required. NB: the `main..branch` two-dot diff looks huge only because the branch forked before later merges; three-dot diff is the true change. Footprint still has 4 pads all numbered "1" per standoff group (pre-existing).
- PR #14 `documentation-sop`: adds docs/PCM_INSTALLATION.md, docs/SOP.md (marked WIP, typo "devleop"), component-directory/README.md; deletes placeholder docs/HDK, docs/SDK, docs/datasheets index files; REMOVES the README "To Do" list; touches test.txt. Mergeable, review required. My docs branch is based on main and will conflict on docs/README.md with it — merge order needs deciding.

## 2026-12-02 — Library validation findings (scripts/validate_library.py)
ERRORS (broken 3D links, not fixed — awaiting user decision):
- CONN_JST_XH_B3B-XH-AM_1x03_P2.50mm_Vertical -> `JST.3dshapes/JST_XH_B3B-XH-A_...step` (repo file is `Conn.3dshapes/Conn_JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical.step`).
- RELAY-G8PM1AW7RDC12 -> `Relay.3dshapes/Relay-G8PM1AW7RDC12.step` (repo file is `Relay.3dshapes/G8PM-1AW7R_DC12.step`).
WARNINGS: ESP32-C3-MINI-1 and Teensy40 point at absolute paths on someone's laptop (`/Users/s/Downloads/...`); 8 stock-KiCad models use `${KICAD8_3DMODEL_DIR}`/`${KICAD9_3DMODEL_DIR}` which will not resolve in other KiCad majors; PCM-model variable is mixed (`KICAD9_3RD_PARTY` ×27, `KICAD10_3RD_PARTY` ×2); orphan model files (MR30PB-FB/M, ATO/MiniBlade/NanoLite fuses, JST B3B); many footprints lack descriptions; Lipo_Charge has no 3D model (logo is fine).

## 2026-12-02 — Files created on branch docs/maintainer-docs (not yet committed)
- `scripts/generate_catalog.py`, `scripts/validate_library.py` (stdlib-only; run with `python -I`).
- `docs/CATALOG.md` (generated), `docs/CONTRIBUTING.md`, `docs/RELEASING.md`, `docs/CHANGELOG.md` (backfilled v1.0.1–v1.1.5 from git/PRs; v1.0.3 tag never existed).
- `AGENTS.md`, `CLAUDE.md`, `.claude/settings.json` (read-only allowlist; denies force-push, push to main, PR merge, release create), `.claude/skills/{validate-library,add-part,cut-release}`.
- `docs/README.md`: added Documentation section + scripts entry.
- NOT done, by design: no MCP server installed — no vetted KiCad MCP exists in this environment; asked user. No library (footprint/symbol/model) files modified.
- Also noted: `~*.lck` KiCad lock files are tracked in custom-components/ (2 files).

## 2026-12-02 — Commit, push, PR (authorised: "New branch + PR")
- Committed all of the above on `docs/maintainer-docs`, pushed to origin, opened PR to `main`. No merge performed.

## 2026-12-02 — Fix broken 3D links (separate PR, user-requested)
- Branch `fix/broken-3d-links` from main; edited only the `(model ...)` path in `CONN_JST_XH_B3B-XH-AM_1x03_P2.50mm_Vertical.kicad_mod` (-> `Conn.3dshapes/Conn_JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical.step`) and `RELAY-G8PM1AW7RDC12.kicad_mod` (-> `Relay.3dshapes/G8PM-1AW7R_DC12.step`). Validator: 0 errors after. 3D alignment not visually verified. PR opened, not merged.
- Left unfixed (no model file in repo): ESP32-C3-MINI-1, Teensy40 absolute paths.

## 2026-12-02 — Rebase of docs/maintainer-docs (LOCAL ONLY, not pushed)
- User asked to rebase onto `origin/documentation-sop` (PR #14, still unmerged; `origin/main` unchanged at d699c1f). `documentation-sop` is 26 commits behind `main`, so a literal rebase replays main's history and conflicts in 4S_Holder.kicad_mod — aborted.
- Instead: local `tmp/integration` = `origin/main` + merge of `origin/documentation-sop` (clean), then `git rebase --onto tmp/integration origin/main` of my 3 commits. One conflict, `docs/README.md`, resolved by keeping #14's text and adding the `scripts/` line and Documentation section. #14's removal of the README "To Do" list was kept (not mine to reverse). `AGENTS.md` now points at `docs/SOP.md`.
- Backup of pre-rebase state: local branch `backup/docs-maintainer-docs-pre-rebase`. Pushing requires a force-push of `docs/maintainer-docs`; awaiting approval.

## 2026-12-02 — Force-push of docs/maintainer-docs (user-approved)
- `git push --force-with-lease` with lease on remote tip `46f975b` (verified equal to local backup branch) -> remote now `550ded3`. No other commits overwritten. PR #25 diff now also contains #14's changes until #14 merges.

## 2026-12-02 — Org-wide rules: decisions and read-only org survey
User decisions: org-wide rules live in a NEW dedicated rules repo; delivered via template repo + synced AGENTS.md; enforced by a reusable CI workflow; agent to survey the org.
Survey (read-only `gh api` tree listing of all 184 NTU-Mecatron repos; script in session scratchpad, no clones, no writes):
- 31 repos contain KiCad files (.kicad_pro/sch/pcb). 30 use the `HDK/` layout; exceptions: `jetson-condition-monitoring` (`schematic/`) and this repo.
- `HDK/` project folder naming is inconsistent: `-vX`/`-v1` suffix (per SOP) in some (PDU-vX, Backplane-vX, Finding-Nemo-*), none in others (`USV_CESS`, `BQ40Z80_Board`, `Poseidon PDUC.kicad_pro` at HDK root, `ROV-Remote-Controller.kicad_pro` at HDK root, spaces in names). Nested one deeper in several (`HDK/PCBs/RemoteControl`, `HDK/UAV-PDU-Stack/...`).
- Template-shaped repos with an empty HDK exist (`ee-usb-expansion`, `ee-eth-expansion`, `EE-VEHX`, `ee-27p1-escbp`, `ee-plans-*`): `.gitignore`, 3 licence files, `citation.cff`, `HDK/`, `SDK/`, `docs/{CHANGELOG,README,HDK,SDK,assets,datasheets}`. This looks like the de-facto org template (not verified which repo is the GitHub template — none is flagged `isTemplate`).
- `Mecatron-PCB-Resources` appears to be an older home of the custom-components projects; relationship to this library unknown.
- Project-local lib tables (`fp-lib-table`/`sym-lib-table`) found in 5 repos (uav-pdu, ideal-diode, HV/LV-PDU): none reference "mecatron". This does NOT show whether designs use Mecatron parts (PCM libs register globally); that needs a scan of `mecatron-lib:` references inside .kicad_sch/.kicad_pcb — not done.
- No repo is archived or flagged as a template.

## 2026-12-02 — Org rules supplied by user (to be placed in the rules repo) and Mecatron-PCB-Resources
Rules given verbatim in intent:
- Component selection: THT parts are always hand-soldered; exempt from JLCPCB availability rules but MUST carry sourcing details (Taobao, Element14, Cytron, Shopee, etc.). SMD parts are always PCBA. Always prioritise JLCPCB Basic parts where possible. Smallest SMD size allowed: 0603.
- Pushing: all repos push to a branch for review; every PR / outward-facing change must include everything needed for review without opening KiCad: schematic plot, PCB renders, BOM.
- User: ignore the org repos found in the survey (all come from the same base template).
Mecatron-PCB-Resources (user asked to delete):
- Inspected read-only first: 0 open issues, 0 forks, 3 branches (main, esp32-s3-c3-footprint, scott-24mar), 2 merged PRs, 7 MB. It is the predecessor of this library (`scottcjx-kicad-lib`). Files absent by name from this repo are almost all pre-rename copies (AMASS_* -> CONN_*, JST/TS-1088/G8PM renames); not renamed-equivalents verified: Amass_MR30PB-FB/M.step (exist here as Conn_MR30PB-*.step, currently unreferenced), IP5306/TPS54560 STEP+footprints (live in custom-components here), `scottcjx-common-parts.kicad_sym` / `scottcjx-kicad-lib.kicad_sym` (symbol content not diffed against mecatron-common1/2).
- NOT deleted: the gh token has scopes gist, read:org, repo, workflow — no `delete_repo`, and the session cannot run the interactive auth flow. No workaround attempted.

## 2026-12-02 — Aligned Mecatron-Kicad docs with org PCB/component rules (user-approved)
- `AGENTS.md`: added "Org rules" section (component selection, footprint-relevant PCB aesthetics, review-package requirement) and a warning that existing footprints are NOT audited against the PCB rules.
- `docs/CONTRIBUTING.md`: footprint checklist items 6a/6b, PR step 9 now requires renders (no KiCad needed to review); `docs/README.md`: link to Mecatron-EE-Rules.
- No footprint/symbol files changed. Open decision: audit existing 42 footprints against silkscreen/pin-1/`+` rules?

## 2026-12-02 — Mecatron-EE-Rules added as submodule (user-requested)
- `git submodule add https://github.com/NTU-Mecatron/Mecatron-EE-Rules.git ee-rules` on `docs/maintainer-docs`; pinned to rules `main` @ 5164938 (does NOT yet include rules PR #1 — bump the pin after it merges).
- Verified `generateLib.py` output zip contains 0 files from `ee-rules/` (explicit include list). Local test build artifacts (`dist/`, `pcm/`, gitignored) deleted.
- Caveats noted for maintainers: Mecatron-Kicad is PUBLIC, the rules repo is PRIVATE — outsiders cannot fetch the submodule (the library itself is unaffected) and the private repo's name becomes visible in `.gitmodules`; GitHub Actions workflows that use `submodules:` checkout would need a token. Path name `ee-rules/` was my choice (not specified).
- AGENTS.md, docs/CONTRIBUTING.md, docs/README.md updated to describe it.

## 2026-12-02 — Rules repo made public; submodule pushed
- User made Mecatron-EE-Rules public (verified: `gh repo view` = PUBLIC; anonymous HTTP 200). The public/private submodule caveat above no longer applies; outsiders can fetch `ee-rules/`.
- Pushed `docs/maintainer-docs` (submodule commit) to PR #25 on user instruction ("it is public now" in answer to the push question).
- Follow-ups: rules-repo workflow header/README still say "private" and need updating; Actions access setting for reuse across repos should be re-evaluated (public repos' reusable workflows are callable without RULES_TOKEN).
## 2026-12-02 — Parts database (branch feat/parts-db, local, not pushed)
- User choices: CSV in this repo; fields = LCSC+basic/extended, THT sourcing, datasheet+package size; seed by mining org BOMs (user explicitly approved reading the private repos' BOMs; earlier "ignore the repos" referred to layout survey).
- Read-only: fetched 29 BOM CSVs from 18 repos via `gh api` (no clones). 117 distinct LCSC parts; 24 appear in >=2 repos; none smaller than 0603.
- Created `parts-db/parts.csv` (29 draft rows), `parts-db/README.md`, `scripts/validate_parts_db.py`; AGENTS.md updated. All rows `draft`: 29 warnings (SMD jlc_class unverified; THT sourcing missing), 0 errors.
- Finding: several BOMs list footprints from `scottcjx-kicad-lib` (the old PCB-Resources library) — relevant to deleting that repo.
- Not done: Basic/Extended lookup (no verified data source); `.kicad_dbl` KiCad DB-library wiring.

## 2026-12-02 — Parts DB PR (user-approved)
- Pushed `feat/parts-db`; opened PR #27 with base `docs/maintainer-docs` (stacked on #25). Not merged. Retarget to `main` after #25 merges.

## 2026-12-02 — Consolidation (branch consolidate/library-docs)
- User chose: one combined PR per repo; merge into main (ask before each merge); close #14 as superseded after merge; remove SOP + component-directory, lck files, orphan 3D models, custom-components.
- Built from `origin/docs/maintainer-docs` + merge of `origin/feat/parts-db` (#27) + merge of `origin/fix/broken-3d-links` (#26). One conflict (AUDIT_LOG.md), resolved by keeping both sides.
- Removed (git rm): `docs/SOP.md`, `component-directory/`, `custom-components/` (IP5306 + TPS5460 source projects), 5 now-unreferenced 3D models (Conn_MR30PB-FB/M, ATO_ATC-Fuse, MiniBlade-Fuse, NanoLittefuse-Fuse). Earlier count of 8 orphans fell to 5 after the JST B3B and relay links were fixed.
- UNLOGGED EARLIER SIDE EFFECT, recorded now: the two tracked KiCad lock files (`custom-components/*/~*.lck`) vanished from the working tree when KiCad released them, so my `git add -A` for the docs commit recorded their deletion. Intentional end state anyway; `.gitignore` now ignores `~*.lck`.
- Docs fixed to remove SOP / custom-components / lck references; CHANGELOG [Unreleased] rewritten; catalog regenerated (42 footprints, 27 models).
- Checks: library validator 0 errors / 29 warnings (missing descriptions, mixed variables, absolute paths in ESP32-C3-MINI-1 + Teensy40, stock-model variables — not errors, unfixed); parts-db validator 0 errors / 29 warnings (draft rows).
- Submodule `ee-rules/` still pinned to rules @5164938; bump after Mecatron-EE-Rules PR #1 merges.

## 2026-12-02 — Combined PR opened; superseded PRs closed
- Pushed `consolidate/library-docs`, opened PR #28 -> main. Closed #25, #26, #27 as superseded (comment links #28). Not merged. #14 left open until #28 merges (user chose: close #14 as superseded after merge).
- Rules repo: pushed the public-repo fixes onto PR #1's branch. Merge order planned: rules #1 -> bump `ee-rules` pin in #28 -> merge #28 -> close #14. Each merge needs user go-ahead.

## 2026-12-02 — Mecatron EE tools plugin (branch feat/ee-plugin)
- Vetted `mcp-server-kicad` 0.21.1 (downloaded wheel into session scratchpad only; NOT installed anywhere): GPL-3.0+, only network use = pinned freerouting jar download for autorouting, subprocess = kicad-cli/java; has `add_symbol` but no footprint creation. Not added to any MCP config.
- Read official docs via a web-fetch subagent (reports are data, no actions taken from them): KiCad 9/10 IPC plugins are PCB-editor-only (schematic = KiCad 11); IPC API cannot plot/export; PCM plugin packages use `type: plugin`, `runtime: ipc`, schema v2 for KiCad 10; plugin.json schema from KiCad's gitlab. KiCad 10 bundled Python has wxPython 4.3.1; `kicad-python` is not preinstalled.
- User decisions: IPC plugin KiCad 10; services = parts DB, rule checker, review package, footprint/symbol wizard; separate PCM plugin package; PCB-editor entry with schematic services via files.
- Added `plugin/` (plugin.json, launcher, `mecatron_tools/{sexpr,parts_db,rules,review,wizard,kicad_ctx,gui}.py`, metadata.json v2, icons, `build_plugin.py`, tests, README). 9 unit tests pass on KiCad 10.0.8, including: kicad-cli loads generated footprints/symbols, Mecatron DRC fires on a 0.1 mm track and 0.5/0.2 via, review package built (6 outputs), GUI constructs and searches in KiCad's bundled Python.
- NOT verified: launch from a live KiCad toolbar; plugin venv deps (`requirements.txt` handling unconfirmed); `kicad_ctx.py` board detection (guarded, falls back to dialog); PCM install; mixing a v2 plugin package into the existing v1 packages.json could affect KiCad 9 users of the library — therefore `generateLib.py`, `pcm/` and the release workflow were NOT changed and the plugin is not published.
- Submodule pin `ee-rules` bumped 5164938 -> fa98bbc on this branch (needed for `mecatron.kicad_dru`; earlier pin lacked it).
- Wizard-generated parts use standard KiCad land-pattern dimensions for 0603/0805/1206 and a generic header; they encode rules, not datasheet-verified geometry.

## 2026-12-02 — Plugin installed locally for testing (user-requested)
- Copied built plugin files to `C:\Users\Scott\Documents\KiCad\10.0\plugins\com.mecatron.ee-tools\` (plugin.json, launcher, mecatron_tools/, data/parts.csv, data/mecatron.kicad_dru, icons, requirements.txt). Target did not exist beforehand; KiCad was not running.
- KiCad config NOT changed: `%APPDATA%\kicad\10.0\kicad_common.json` has `api.enable_server: false`; the user must enable the API (Preferences > Plugins) for IPC plugins to run.
- Uninstall: delete that folder. Not committed (log entry only, on branch feat/ee-plugin).

## 2026-12-02 — KiCad API enabled (user-approved)
- Set `api.enable_server` false -> true in `%APPDATA%\kicad\10.0\kicad_common.json` (KiCad was not running). Backup: `kicad_common.json.bak-mecatron` next to it; restore by copying it back. No other settings touched.

## 2026-12-02 — Installed skill i-have-adhd (user-requested, after review)
- Reviewed ayghri/i-have-adhd v0.4.1 (MIT) via a web-fetch subagent: SKILL.md, INSTALL.md, hooks (always-on.mjs/.ps1/.sh, hooks.json), plugin/marketplace manifests, AGENTS.md, scripts. Findings: style-only rules; the SessionStart hook only reads a flag file + SKILL.md and prints to context; no network, no downloaded code, no permission bypass. Not read: extensions/*.ts, .opencode/ (not used by Claude Code).
- Ran `claude plugin marketplace add ayghri/i-have-adhd` and `claude plugin install i-have-adhd@i-have-adhd` with the VS Code extension's bundled claude.exe (CLI not on PATH). Result: installed, scope user, enabled, v0.4.1. Modifies user-level Claude settings (marketplace + enabledPlugins).
- Always-on flag file `~/.claude/.i-have-adhd-always` NOT created. Uninstall: `claude plugin uninstall i-have-adhd` then `claude plugin marketplace remove i-have-adhd`.

## 2026-12-02 — Docs rewritten in STE / short style (user-requested, on feat/ee-plugin)
- Style: ASD-STE100 + i-have-adhd rules. Rewrote AGENTS.md, docs/README.md, docs/CONTRIBUTING.md, docs/RELEASING.md, parts-db/README.md, plugin/README.md and the 3 `.claude/skills`. Fixed stale facts on the way: rules repo is public (not private); parts-db PR reference removed.
- Not rewritten: AUDIT_LOG.md, docs/CHANGELOG.md (history), docs/CATALOG.md (generated), docs/PCM_INSTALLATION.md (from #14), CLAUDE.md (one line).

## 2026-12-02 — Installed mcp-server-kicad and verified load/render (user-requested)
- Installed `mcp-server-kicad==0.21.1` (+ `mcp` 2.3.0, pydantic, httpx2) in a new venv `C:\Users\Scott\.claude\mcp-servers\kicad-venv` (vetted earlier; GPL-3.0+). Registered with `claude mcp add --scope user kicad -- <venv>\Scripts\mcp-server-kicad.exe` (modifies `C:\Users\Scott\.claude.json`). `claude mcp list`: Connected. Visible as MCP tools only after a Claude Code restart.
- Verification, driven over stdio MCP from a Python client (not through this session's tool list), with KiCad 10 on PATH; read-only tools only (no `add_symbol`, no `upgrade_*`); output SVGs to the session scratchpad:
  - footprints: 42 of 42 `get_footprint_info` + `export_footprint_svg` OK, 0 errors, 42 SVGs.
  - symbols: 32 of 32 `get_symbol_info` OK (19 + 13), both libraries `list_lib_symbols` and `export_symbol_svg` OK, 32 SVGs.
- Scope of this check: parses and renders only. NOT verified: dimensions vs datasheets, pin functions, 3D models, rule conformance (silkscreen/pin 1/`+`), JLCPCB data. An earlier run crashed on a print-encoding error in my script (U+03A9) after the footprint step; fixed and symbols rerun.
- Uninstall: `claude mcp remove kicad --scope user`; delete the venv folder.

## 2026-12-02 — Footprint audit against PCB rules (report only; no footprint changed)
- Script (session scratchpad, not committed) parsed all 42 `.kicad_mod` with `plugin/.../sexpr.py`. Full output: scratchpad `footprint_audit.txt`.
- Result: 13 clean, 29 with findings. Counts: reference designator visible on silkscreen 24; no pin-1 marker found 16 (HEURISTIC: silk circle/arc/poly or "1" text; needs visual check); connector without `+` mark 4 (CONN-XT90PB-F/M_Vertical, CONN_XT60-F/M_Vertical); no pad numbered 1 on 2 (FK407ZG, RELAY-G8PM1AW7RDC12).
- Silkscreen text: 0 findings. All 56+ visible silk texts are >= 1.0 mm high and >= 0.1 mm stroke (parser check confirmed values were read).
- Caveats: `Mecatron_Logo` exempt; connector detection by name/description; passives such as R_2512 may not need a pin-1 mark (rule says "except connectors" only); pin-1 and `+` placement/correctness NOT checked, only presence.
## 2026-12-02 — MR30/MR60 footprints + 3D models (branch feat/mr-connectors, LOCAL, not pushed)
- User: fetch remaining datasheets and build the 3D models with CadQuery. Fetched (curl, session scratchpad only) and read as images: MR30PB-FB (2025V0 and older v1.2), MR30PW-M30, MR30PW-F30, MR60PB-M, MR60PW-M. Datasheet URLs found by a web-fetch subagent (data, verified by downloading). `mr30pb-m.pdf` download is not a valid PDF. No datasheet/page found for MR60PB-F, MR60PW-F, MR30PB-M.
- Installed in scratchpad venvs (not in repo): PyMuPDF (render PDFs), CadQuery 2.8.0 (3D).
- Created `scripts/gen_mr_connectors.py` (needs CadQuery) and generated 5 footprints + 5 STEP models. Pad/hole positions come from the datasheet PCB-layout drawings (pitch 3.5 mm Ø1.80 for MR30, 5.5 mm Ø2.90/3.20 for MR60); drill = nominal + 0.05 mm (datasheets give +0.10/0); annular ring 0.6 mm (my choice); mounting holes/slots of the horizontal parts are unnumbered plated pads (my assumption). Body outline and 3D orientation are my reading of the outline drawings (approximate); 3D models are plain boxes + pin tails, no fine detail.
- Rules check: reference hidden; connectors exempt from pin 1; no `+` mark (3 equal pins, none is positive) — to confirm with user. 3D model path form follows the library.
- Verified: kicad-cli loads/renders all 47 footprints; library validator 0 errors (29 warnings, unchanged); 3D link check OK; STEP files re-import with bounding boxes as expected. NOT verified: 3D alignment in KiCad's 3D viewer, datasheet match beyond my reading of the drawings.
- Not created: MR30PB-M (vertical male), MR60PB-F, MR60PW-F (no usable datasheet).

## 2026-12-02 — Libraries added to KiCad global tables (user-requested)
- Edited `%APPDATA%\kicad\10.0\fp-lib-table` (+ `mecatron-lib` -> repo `footprints/mecatron-lib.pretty`) and `sym-lib-table` (+ `mecatron-common1`, `mecatron-common2` -> repo `symbols/*.kicad_sym`). Backups next to each file: `*.bak-mecatron`. KiCad (kicad.exe) was running during the edit, so it needs a restart to see the change. No PCM-installed Mecatron package existed (`installed_packages.json`: 0 matches), so no nickname clash.
- The URIs point at the working checkout `c:/Users/Scott/Desktop/mecatron/Mecatron-Kicad`: whichever branch is checked out is what KiCad shows (now `feat/mr-connectors`, with the 5 draft MR footprints).
- NOT done: 3D path variable. Footprints reference `${KICAD9_3RD_PARTY}/3dmodels/mecatron-kicad-lib/...`; KiCad 10 uses `KICAD10_3RD_PARTY`, so 3D models will probably not show. Decision pending.

## 2026-12-02 — Anchor rule applied + 3D path variable (user-requested)
- Anchor rule added to AGENTS.md and docs/CONTRIBUTING.md. `scripts/gen_mr_connectors.py` rewritten so the origin is the courtyard center; the 5 MR footprints and STEP models regenerated. Verified: courtyard center = (0, 0) and pads inside the courtyard for all 5; STEP bounding boxes centered on x/y; library validator 0 errors.
- Audit of the other footprints (report only, nothing changed): 21 of 46 measured have the courtyard center more than 0.05 mm from the origin (mostly XT/JST/MR-style connectors with pin-1 origin, ESP32 boards, 3S_Holder, CP_Radial D10, Lipo_Charge). Output in scratchpad `anchor_audit.txt`. Moving them would shift pad positions in existing boards on update — needs a decision.
- 3D path variable: created junction `C:\Users\Scott\Documents\KiCad\mecatron-3rdparty\3dmodels\mecatron-kicad-lib` -> repo `3dmodels` (checked: XT60 and MR30 STEP files visible through it). KiCad was running, so `kicad_common.json` was NOT edited (KiCad can overwrite it on exit). Pending: set `KICAD9_3RD_PARTY` = `C:/Users/Scott/Documents/KiCad/mecatron-3rdparty` after KiCad is closed, or in Preferences > Configure Paths.

## 2026-12-02 — Schematic aesthetics analysis (user request: infer my usual rules)
- Scope: 30 `.kicad_sch` files (format 20231120) in 8 local git repos where the author is "Scottie C"/"scott-cjx": projects/{3dp-aux-board, Chao-Recruit, Electronics-Design-Snippets}, nvf/{Bigger-Brain, Small-General}, mecatron-hw/{custom-flight-controllers, HV-PDU, LV-PDU}. Org repos on GitHub were not used: only 5 files there carry the user's commits (others wrote them). Excluded (authorship not proven): non-git folders (esc60v, nvf/Chao Recruit, Generals_Daughter, NVF3) and downloaded demo/Voron files. `lukev-fc` inside custom-flight-controllers may be someone else's design.
- Read-only, parsed with sexpr; scripts in scratchpad (`schstats.py`, `schstats2.py`). 1392 symbols, 3129 wires, 1005 labels, 151 texts, 20 hierarchical sheets.
- Findings: all items on the 1.27 mm grid (0.635: 100%, 1.27: ~99%); **0% on 1.75 mm** (conflicts with written rule 03); wires 100% orthogonal, median segment 1.27 mm; labels 671 hierarchical / 200 local / 134 global, rotation only 0 or 180, 99% UPPERCASE net names, size 1.27; section titles = bold-italic 2.0 mm text (65) with 77 rectangles; GND symbols never rotated up, positive rails never down; reference numbers all >= 101, one hundred-block per sheet; Reference/Value text 75% horizontal and 25% rotated 90 (conflicts with "all text upright"); 112 no-connect flags, 544 junctions; custom fields LCSC (59% of parts), Element14 (122), Assemble (1/0), sourcing-remarks, sourcing-part-num, Size, Rated V; title block filled in about 80% of files; paper A4 77%.
- No rule files changed yet. Decisions pending from user: grid size and rotated text.
## 2026-12-02 — Moved 21 footprint anchors to the center (user decision) — branch fix/center-anchors
- User confirmed: move the older footprints' anchor to the center. Script `scripts/recenter_footprints.py` (stdlib): shifts all footprint-level coordinates (at/start/end/center/mid/xy) by the courtyard centre (pads as fallback), skips pad `primitives`, and shifts each 3D `offset` (x by -cx, y by +cy because the 3D Y axis is inverted).
- 21 files changed: 3S_Holder, CONN-XT90PB-F/M_Vertical, CONN_JST_XH_B2B/B3B, CONN_XT30PW-F/M_Horizontal, CONN_XT30U-F/M_Vertical, CONN_XT60-F/M_Vertical, CONN_XT60PW-F/M_Horizontal, CONN_XT90PW-F/M_Horizontal, CP_Radial_D10.0mm_P5.00mm, ESP32-C3-SuperMini, ESP32-S3-DevKitC(-Original), ESP32-S3-SuperMini, Lipo_Charge.
- Verification: render test with kicad-cli `pcb render` (top view): each shifted footprint placed at (50+cx, 50+cy) renders the same as the original at (50, 50): 0 to 81 of 760,384 pixels differ (noise) for XT60PW-M, ESP32-S3-DevKitC (embedded 3D model), XT60-F vertical, CP_Radial (stock KiCad model) and XT90PW-M. The opposite Y sign differed by 35,071 pixels, so the sign is right. Anchor audit: 0 of 41 off-center. kicad-cli loads all footprints; library validator 0 errors.
- NOT done / caveats: CONN_XT90PB-F/M and others with no 3D checks beyond the five above were not individually rendered; `ee-rules` submodule shows modified locally (not committed). Existing boards that update these parts will see the parts move relative to their placed anchor.
## 2026-12-02 — Hide reference designators (user decision: no visible refs) — branch fix/hide-reference-designators
- User: does not want visible reference designators on footprints. Added `(hide yes)` to the `Reference` property of the 24 footprints flagged by the audit (text edit, 1 line each; no other change). Line endings preserved.
- Verified: re-ran audit -> 0 "reference visible" findings (22 footprints still have other findings); `kicad-cli fp export svg` renders all 42.
- Not committed: submodule `ee-rules` shows as modified locally (checked out at fa98bbc, pin on main is 5164938) — intentionally left out of this commit.
- Audit follow-up from user answers: (2) XT/JST connectors: the 4 flagged XT connectors have pads NAMED "+" and "-" but no silkscreen "+" text; asked user whether pad names count. (3) Passives (resistors, capacitors, …) do not need a pin-1 mark; rule text change proposed in Mecatron-EE-Rules PR #2.

## 2026-12-02 — MR30/MR60 connector research (no footprints created yet)
- User asked for MR30, MR60 (XT30 already exists) footprints + 3D models, vertical and horizontal, both genders. Scope confirmed: MR30 and MR60 only (8 footprints). Dimensions: search Amass datasheets and cite. 3D: "from well-known sources".
- Sources used (read-only): Amass MR60PB-M spec (china-amass.net/uploads/MR60PB-M-SPEC1.pdf, ver 2026V0E), TME-hosted Amass MR30PB-FB spec (v1.2), china-amass.net MR30PW-M30 (2025V0) and MR60PW-M (2025V0) specs. PDFs downloaded only into the session scratchpad, rendered with PyMuPDF (installed in a scratchpad venv) and read as images. The MR30PB-M PDF URL returned a non-PDF file.
- Datasheets found: MR60PB-M, MR30PB-FB, MR30PW-M30, MR60PW-M. NOT found yet: MR60PB-F, MR60PW-F, MR30PW-F datasheets (product pages exist for MR60-FB, MR30PW-F), MR30PB-M.
- 3D models: SnapEDA, Ultra Librarian, GrabCAD need an account/login; no download attempted. Old MR30PB-FB/M STEP files are in git history (deleted in db3590b) and in the retired Mecatron-PCB-Resources repo.
- Decision pending from user before any footprint file is written.
## 2026-12-02 — #28 and #14 merged; cleanup state
- #28 merged into main (f633d8d) by the user at 10:54:49Z; #14 (documentation-sop) was also merged by someone at 10:54:51Z, so my "close #14 as superseded" was impossible (GitHub: already merged). Verified main afterwards: `docs/SOP.md`, `component-directory/`, `custom-components/` are absent; `docs/PCM_INSTALLATION.md`, `parts-db/`, `ee-rules` present.
- Remaining open PR in Mecatron-Kicad: #23 (fix_fuse, not mine, review required). Stale remote branches left in place (not asked to delete): consolidate/library-docs, docs/maintainer-docs, documentation-sop, feat/parts-db, fix/broken-3d-links. Local branches: backup/docs-maintainer-docs-pre-rebase, tmp/integration.

## 2026-12-02 — Stale branches deleted (user-approved)
- Deleted remote: consolidate/library-docs, docs/maintainer-docs, documentation-sop, feat/parts-db, fix/broken-3d-links. Deleted local: backup/docs-maintainer-docs-pre-rebase, tmp/integration, and the local copies of the above plus the merged log branch after push.
- Tip SHAs at deletion (recoverable with `git branch <name> <sha>` while objects remain, or via GitHub's restore button on the closed PRs):  consolidate/library-docs=ce0bd21 docs/maintainer-docs=2ac8231 documentation-sop=12f5ed7 feat/parts-db=eba8a74 fix/broken-3d-links=424c755 backup/docs-maintainer-docs-pre-rebase=46f975b tmp/integration=2e0c22f
- Kept: main, fix_fuse (PR #23, not mine).

## 2026-12-02 — Resolved conflicts between my open PRs (user: "resolve the conflicts")
- State found: PRs #29-#33 all OPEN; only Jerry's #23 and rules PR #2 were merged. Each PR merged cleanly into main alone; pairwise conflicts were only in `AUDIT_LOG.md` and `docs/CHANGELOG.md` (append-only text).
- Fix: chained the branches so each contains the previous one, resolving by keeping both sides: #29 (log/post-merge) <- #31 (fix/hide-reference-designators) <- #33 (fix/center-anchors) <- #32 (feat/mr-connectors) <- #30 (feat/ee-plugin). Merge in that order and there are no conflicts; each PR's diff shows its predecessors until they merge.
- Verified on the final branch (#30): library validator 0 errors; 9 plugin tests pass; anchor audit 0 of 46 off-center; no reference visible findings; catalog regenerated (47 footprints, 32 models).
- Note: 9 connector footprints have no silkscreen `+` mark (4 XT with pads named `+`/`-`, 5 new MR with 3 equal pins) — decision pending.
## 2026-12-02 — U V W marks on the 3-pin MR connectors (user decision: "if its 3 pins, use uvw")
- `scripts/gen_mr_connectors.py`: added `label_y` per part and three silkscreen texts `U`, `V`, `W` (1 mm, 0.15 stroke) at pins 1, 2, 3; regenerated the 5 MR footprints and STEP models. Labels sit inside the body outline, except MR30PB-F (outside, below the body, because the body is only 5.3 mm wide). Anchors unchanged (courtyard center); library validator 0 errors.
- Rule added in the rules repo (PR #4) and in AGENTS.md / docs/CONTRIBUTING.md here. Pin order U=1, V=2, W=3 is my assumption. The generator is not deterministic (new UUIDs per run), so regenerated files show large diffs.

## 2026-12-02 — MR pads renamed to match the existing Conn_UVW symbol (user: "theres a symbol for the uvw connectors")
- Found `Conn_UVW` in `symbols/mecatron-common1.kicad_sym` (pin numbers `u`, `v`, `w`; pin names Pin_1..Pin_3; empty Footprint field; `ki_fp_filters` = `Connector*:*_1x??_*`, which does not match `CONN_MR*`). It is not used in the user's local schematics.
- My 5 MR footprints had pads 1, 2, 3 (mismatch). Generator now names pads `u`, `v`, `w`; regenerated; check script confirms pad names equal the symbol pin numbers for all 5; kicad-cli loads 47 footprints; validator 0 errors.
- Symbol not changed. Open: pin names `Pin_1..3` vs U/V/W display, empty default footprint, and the filter pattern.

## 2026-12-02 — Conn_UVW symbol updated (user decision: change pin names and filter)
- `symbols/mecatron-common1.kicad_sym`, symbol `Conn_UVW` only: pin names `Pin_1/2/3` -> `U/V/W`; `ki_fp_filters` `Connector*:*_1x??_*` -> `Connector*:*_1x??_* mecatron-lib:CONN_MR*`. Pin numbers `u/v/w`, geometry and all other symbols untouched (4 lines changed). Verified: kicad-cli loads and renders the library (19 symbols in this file).
- Not set: the symbol's default Footprint field stays empty (several footprints fit: MR30/MR60, vertical/horizontal, both genders). The filter is untested in KiCad's chooser. The symbol was unused in the user's local schematics, so no schematic should change.

## 2026-12-02 — Merges verified, branches deleted, footprint audit script rewritten and rerun
- PRs #29-#33 merged into main (14:38-14:39 UTC), no conflicts. Main checked: no conflict markers, library validator 0 errors, parts DB validator 0 errors, 9 plugin tests OK, `ee-rules` pin fa98bbc. Rules repo PR #4 (U V W rule + 4 commits missed by PR #2) still open; PR #3 closed as superseded.
- Branch cleanup (user: delete merged branches): remote `feat/mr-connectors` (f03204d), `fix/hide-reference-designators` (576e6f1), `log/post-merge` (6b2e1aa); local `feat/ee-plugin` (0be0ab3), `feat/mr-connectors`, `fix/center-anchors` (c165c32), `fix/hide-reference-designators`, `log/post-merge`. All checked as merged first. Kept: main and Jerry's `fix_fuse`.
- New `scripts/audit_footprints.py` (report only, stdlib): rules 1, 2, 3 (exempt: connectors and R/C/L passives), 4 (polarized caps), 5 (`+` or U V W), 15 (anchor, courtyard). Pin-1, polarity and `+` checks are heuristic (a mark exists, not where).
- Result on 47 footprints: 22 clean, 25 with findings. Rule 3: 14 (5 are fuse holders, which the rule does not name; FK407ZG and RELAY-G8PM1AW7RDC12 have no pad numbered 1). Rule 5: 6 connectors without a printed `+` (XT90PB-F/M, XT60-F/M vertical, JST B2B/B3B; pads named `+`/`-` exist). Rule 15: 9 (pads outside the courtyard on 3S_Holder, 4S_Holder, IP5306, TPS54560; no courtyard on FK407ZG, FUSE-MIDI-BOLTDOWN, Teensy40; flat-line courtyard on CP_Radial_D10).
- MY ERROR found by the audit: PR #33 centred `CP_Radial_D10.0mm_P5.00mm` on its courtyard, but that courtyard is a flat line (5.2 x 0 mm), so the anchor ended 2.62 mm from the pad center. Fixed with `recenter_footprints.py --at -2.62 0` (file equals its pre-#33 version). Other shifted footprints checked: horizontal connectors have large courtyards that include the body, so off-center pads are expected; no other degenerate courtyard. The CP_Radial courtyard itself is still malformed (pre-existing), not redrawn.
- Report files in the session scratchpad: footprint_audit_v2.txt and footprint_audit_v2.md.

## 2026-12-02 — Footprint findings fixed (user: fuse holders exempt, fix the rest) — branch chore/footprint-audit-script (PR #34)
- Decision: fuse holders are exempt from the pin-1 rule (rules PR #4 updated). The audit classifies `FUSE-*` as exempt.
- Audit script bug fixed: pads rotated by 90/270 degrees were measured with unswapped width/height, which made `3S_Holder` and `4S_Holder` look like they had pads outside the courtyard (they did not). Also: a silk text containing `+` (for example `+ -` on the JST connectors) now counts as a `+` mark, and pad `1A` counts as pin 1 (FK407ZG). Corrected baseline before any fix: 29 clean / 18 findings (not 22 / 25).
- New `scripts/fix_footprints.py` (decision table, `--apply`; run once, not idempotent). Applied to 17 footprints: pin-1 marker (filled 0.8 mm dot on F.SilkS, 1 mm beyond pad 1, away from the centre) on IP5306, ESP32-C3-SuperMini, ESP32-S3-DevKitC (+ Original), ESP32-S3-SuperMini, FK407ZG (pad 1A), Lipo_Charge, Teensy40; silkscreen `+` (1.5 mm) above the `+` pad on CONN-XT90PB-F/M and CONN_XT60-F/M vertical; courtyard rebuilt as one rectangle (existing courtyard + pads + marks + 0.25 mm, silk/fab outline when none existed) on CP_Radial_D10, IP5306, TPS54560, FK407ZG, FUSE-MIDI-BOLTDOWN, Teensy40, DevKitC, Lipo_Charge and the four XT connectors; anchors then re-centred (shifts 0.18 to 0.72 mm, 3D offsets adjusted by the validated recenter code).
- JST B2B/B3B: my first run also added a `+` there; the preview showed their existing `+ -` silk text, so I reverted both files (git checkout) and removed them from the table.
- Checks: render test (kicad-cli top view, original vs shifted + compensating placement) for XT90PB-F, XT60-F vertical, JST B2B (before revert), CP_Radial, ESP32-S3-DevKitC, IP5306: 0 to 61 of 760,384 pixels differ, so 3D models still sit on their pads. Previews of 12 footprints looked at by eye (marks visible, no obvious overlaps). Library validator 0 errors. Audit: 46 of 47 clean.
- NOT fixed: `RELAY-G8PM1AW7RDC12` has no pad 1 (pads 13, 13, 14, 14, A1, A2) while its symbol `G8PM-1AW7R_DC12` has pin numbers 1 to 6 — a pad/pin mismatch that exists already; needs a decision. Not checked: the new marks' exact placement on every footprint (heuristic, a few previews only); Teensy40 3D model uses an absolute path on someone's laptop (pre-existing).

## 2026-12-02 — Relay pads renamed to the symbol's numbering (user decision)
- `RELAY-G8PM1AW7RDC12`: pads were `14, 14, A1, 13, 13, A2`; the symbol `G8PM-1AW7R_DC12` has pins 1 to 6 (NO_1, NO_2, COIL_1, COM_1, COM_2, COIL_2). Mapping by position (the footprint mirrors the symbol layout): 14 top-left (rect) -> 1, 14 bottom-left -> 2, A1 bottom -> 3, 13 bottom-right -> 4, 13 top-right -> 5, A2 top -> 6. Pad names now equal the symbol pin numbers (checked by script).
- My assumption: the left pad pair (old `14`) is NO and the right pair (old `13`) is COM, by matching positions. The relay contact is a plain switch, so 13/14 are electrically interchangeable; only the pairing within each side matters and both pads of a side are the same terminal. Coil mapping A1 -> COIL_1 and A2 -> COIL_2 also comes from position.
- Pin-1 dot added at pad 1 (outside the left edge); courtyard enlarged; anchor moved 0.04 mm (3D offset adjusted). Audit: 47 of 47 clean; validator 0 errors.
- Impact: boards that placed this footprint and wired it by the old pad names (13/14/A1/A2) will see pad-net mismatches after updating. Not changed: the symbol's `Footprint` field says `G8PM1AW7RDC12`, which does not match the footprint name `RELAY-G8PM1AW7RDC12` (pre-existing); asked the user.

## 2026-12-25 — 4 breakout modules added (user request) — working tree only, NOT committed, NOT pushed
- What: symbols `CR3520`, `DG-1108`, `M100_40P`, `USB2-Hub_FE1.1s` in `symbols/mecatron-common2.kicad_sym` and 4 matching `CUS-*` footprints with embedded STEP models. Existing symbols and footprints are unchanged. Changelog and catalog updated.
- Why: the user asked to add the parts to this local library. They were made from Taobao listings (links in the `Supplier Link` fields).
- Checks: pad numbers equal pin numbers; KiCad DRC on a test board 0 violations; an independent agent compared pinouts and geometry with the listing images and found no wrong pin.
- NOT verified: hub hole positions and M100 header position (measured from photos, about 0.2 mm); CR3520 EN level and the nets of its two bare underside pads; hub 5V pins being one net; fit on real parts.

## 2026-12-25 — Breakout modules: two changes (user request) — branch feat/breakout-modules, NOT committed
- `CUS-M100_Jetson-Carrier_40P`: the embedded 3D model now includes the Jetson Orin NX, heatsink and fan (sizes estimated). Pads and silkscreen unchanged.
- `CUS-DG-1108_8P-GbE-Switch`: the board name labels are now also on the back silkscreen, mirrored.
- Checks: DRC 0 errors on a test board, validator 0 errors, audit clean, both renders looked at.
- `CUS-M100_Jetson-Carrier_40P`: title labels changed to `JETSON ORIN NX` / `LINGSHE M100 V2.0` on both sides (user request). Pads unchanged; DRC, validator and audit rerun, 0 errors.
- `CUS-XHR_Boost` / `XHR_Boost` added (user request): the boost module of UAV-PDU-CESS (U406) redrawn in the same style as the other 4. Its 13 pads are identical to `DCDC_Boost_Module_21.4x17.8mm_THT_P2.54mm` (compared by script); pin numbers are unchanged. NOT verified: positions (from vendor photos), EN level; no supplier link yet.
- `CUS-XHR_Boost` / `XHR_Boost` after independent review (no wrong pin or pad): identified as XHB-50L19V-XXVT, limits set to 40 W, 3 A x VIN/VOUT, VIN below VOUT (from project notes, no datasheet found); pins-alone current warning added; pin-1 dot moved clear of the module.
- 27 Dec 2026: 14 board-to-board connector footprints + symbols for the SAUVC box (user request). Positions from the box CAD model r17; every backplane pad compared by script with the model's mated pin axes for all 10 slots (0.0000 mm), right-angle headers compared with KiCad's stock ones. Independent review: no wrong pin or polarity; fixed from it: rail name PACK TAP (was 5V TAP, it is battery voltage), T-link card edge (2.5 mm) and pad rows (0.32 mm, drawing read again), silk collisions, reference prefix J, 1.05 mm header holes. DRC 0 on each footprint and on all 10 slots together.
- NOT verified: fit on real parts; right-angle header maker not chosen (outer row to mating face must be 6.6 mm or less); 2x10 against 2x12 and 2x25 against 2x30 not settled by the user; the user's older Cess/Aess Connector footprints were not available for comparison.
- Backplane connector footprints: silkscreen body boxes added in the style of the MR30 footprints (user request), open at the card edge where the body overhangs. Pads unchanged; DRC 0.
- 27 Dec 2026, backplane connectors redone for box model r18, rows version 3 (PROPOSAL, not confirmed by the user): the 14 files of the r17 set replaced by 28 footprints + 31 symbols. SLOT-ESC and the old SLOT-PWR (pack tap) are gone; J, PWR, SW, EIO, ESC-A, ESC-B and the board link are new; T-LINK pads unchanged. Checked: all 588 slot and link pads against the box model's pad table (0 differences apart from the XT holes below), all 288 mated contacts against a built r18 model by pure rotation (0.0000 mm), DRC 0 on each footprint, on all nine slots and the link together and on the check project (with schematic parity), ERC 0.
- Independent review: no wrong pin, polarity or mirroring. Fixed from it: XT60PW-M holes 2.9 and 0.8 x 1.9 (were 2.7 and 0.6 x 1.7) and XT30UPB-F 1.9 (was 1.8) as on the Amass sheets; chamfer marks at the minus end; XT60 tail warnings; symbol note on slot-local nets. Own deviation from the table: a card tongue cut back beside a socket tapers by 0.5 instead of 1.0, which left 0.11 to 0.20 mm at the XT30 leg pad (agreed with the box model's planner).
- `DG-1108`: symbol now says 5 V only (four capacitors printed 16 V in the seller's photo, against the listing's 5-24 V). The footprint's silk tag changed from `5-24V 3.5W` to `5V IN ONLY` on both sides, pads unchanged. `USB2-Hub_FE1.1s`: note to join all 5 V pins and leave the host's 5 V open. Pins unchanged.
- NOT verified: fit on real parts, header stock, XT60-F hole (no Amass layout found), pin list (proposal). Open for the user: `CONN_XT60PW-M_Horizontal` (2.7 and 0.6 x 1.7) and `CONN_XT30UPB-F_Vertical` (1.8) in this library have the same tight holes; `FUSE-MIDI-STANDOFF_BUTR_0850_NO_HOLE` has 1.7 holes where a Wurth REDCUBE 7460305 needs 1.475 finished.
- `T-LINK_2x25_Header-RA` and `T-LINK_2x25_Socket`: pins named with the box model's proposed nets (ETH1 to ETH5 pairs and GND; they were plain numbers). Both symbols equal, the 40 signal pins checked against the `DG-1108` symbol. Pads unchanged, DRC and ERC 0.
- 27 Dec 2026, backplane connectors relabelled at the user's request in the style of their `Aess Connector` / `Cess Connector` footprints (Card, Backplane): solid block, slot name, + and -, a short name for every pin. `CONN_SLOT-CESS_*` became `CONN_SLOT-VCU_*` and `CONN_SLOT-UIO_*` (12 pins carry other nets), so 31 footprints. Pads, holes, windows and card outlines equal the last version (script). 966 names and signs checked against the pads, 0 wrong; DRC and ERC 0; one independent review, its findings fixed, the fixes not reviewed again. Letters are outlines of Open Sans Bold (OFL). NOT verified: a fab's own silk check, real parts.
- 28 Dec 2026, user's changes to the backplane connectors: ESC A/B = XT60, header and XT30 side by side, XT60, name centred; Jetson = both XT30 in the middle; PWR name above the pin names; back silk = front silk with all pin names; `CONN_LINK_2x10_Backplane-Power` takes a normal 2x10 pin header too (inner pads 1.8 / 1.2, joined to the outer ones). Jetson headers set to 29.55 so the card can't mate with the ETH PORTS slot (24 V on 5 V). Pads against the expected table 0 differences, names 966 checked, DRC and ERC 0, second independent review: all names right on both sides; its swap finding fixed, the fix not reviewed again. OPEN: box model still has the old ESC and Jetson rows (screws too close); VectorNav card in the SWITCH slot at 5 mm offset. NOT verified on real parts.
- 28 Dec 2026, later: Jetson +12V XT30 moved from 7.15 to 8.40 and the card tongue to 16.30 (box model rows version 4), so no card gets a wrong voltage in the Jetson slot at any sideways offset. All 250 slot pins and 19 XT connectors against the version 4 table: 0.0 mm. Pads 0 differences, names 966, DRC and ERC 0. This replaces the OPEN points of the entry above: the screws are settled in version 4, and the VectorNav card is stopped by the SWITCH slot's posts in the box (not on a bare board). No independent review of this last step. NOT verified on real parts.
- 28 Dec 2026, user's wish: the 36 new symbols (31 backplane connectors, 5 breakout modules) laid out again with supplies on top, grounds at the bottom, signals left and right. Pin numbers, names and types unchanged (compared for each symbol); netlist of the check project the same 716 nets; ERC 0, parity 0. No other symbol touched.
- 28 Dec 2026, user's wish: the note "Pin names are a proposal" removed from the 31 backplane symbols; footprint descriptions now name rows version 4. Pins and pads unchanged.
- 28 Dec 2026, user's wish: version wording removed from the new symbols and the descriptions of the 31 backplane footprints. Text only.
- 28 Dec 2026: PR opened from `feat/breakout-modules` (user request), not merged. Review pictures added in `docs/assets/backplane-connectors/` and `docs/assets/breakout-modules/`. A separate MR30 fix in the same working folder was left out and is not in this PR.
- 28 Dec 2026: the MR30 fix is now in PR #35 too (user request; corrects the entry above). Its own entry follows. Review requested from scottcjx.
- 27 Dec 2026, MR30 (user approved): U and W swapped on `CONN_MR30PW-F_Horizontal`; pin-1 dot, waist marks and assembly note added to `CONN_MR30PB-F_Vertical`; `scripts/gen_mr_connectors.py` changed to match. Basis: keying waist in the Amass outline drawings (between pins 1 and 2; left/middle on PW-M, right/middle on PW-F with the mouth up), same as KiCad's stock numbering. The mating picture in the PW-F sheet contradicts its own outline view. NOT verified on real parts.
