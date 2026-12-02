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
