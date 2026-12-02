# Releasing

Releases are cut by the **Release KiCad PCM** GitHub Action (`.github/workflows/release.yml`), run manually
(*Actions → Release KiCad PCM → Run workflow*, input `X.Y.Z` with no leading `v`).

## What the workflow does
1. Validates the version and that tag `vX.Y.Z` does not exist.
2. Writes the version into `metadata.json`, runs `generateLib.py` (zips `footprints/ symbols/ 3dmodels/ resources/ metadata.json`, writes `pcm/packages.json` + `pcm/repository.json`).
3. Commits `metadata.json`, tags `vX.Y.Z`, and **pushes only the tag**.
4. Creates a GitHub Release with the zip, and publishes `pcm/` + `dist/` to GitHub Pages
   (`https://ntu-mecatron.github.io/Mecatron-Kicad/pcm/repository.json`).

## Known quirk: `metadata.json` on `main` is stale
Step 3 pushes the tag but not the commit to `main`, so `main:metadata.json` shows an old version
(1.0.6 when v1.1.5 was current). The release commit exists only behind the tag. This is harmless for users
but confusing for maintainers. Decision pending — see the audit log.

## Pre-release checklist
- [ ] All intended PRs merged to `main`; CI green.
- [ ] `python -I scripts/validate_library.py` — no ERRORs (WARNINGs reviewed).
- [ ] `python -I scripts/generate_catalog.py` re-run and committed.
- [ ] `docs/CHANGELOG.md`: move `[Unreleased]` entries under the new version heading.
- [ ] Version bump follows SemVer: new part = minor, fix to existing part = patch, renaming/removing a part (breaks existing boards) = major.
- [ ] Add an entry to `AUDIT_LOG.md`.

## Local test build
```
python generateLib.py     # outputs dist/*.zip and pcm/*.json (both gitignored)
```
Uncomment the `localhost` URLs in `generateLib.py` to test against `python -m http.server` — and restore them before committing.
