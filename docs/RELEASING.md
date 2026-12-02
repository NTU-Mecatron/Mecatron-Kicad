# Releasing

The GitHub Action **Release KiCad PCM** (`.github/workflows/release.yml`) makes releases. A person starts it by hand.

## Start a release
1. Open GitHub: Actions, then Release KiCad PCM, then Run workflow.
2. Enter the version as `X.Y.Z`. Do not add `v`.

## What the workflow does
1. It checks the version and checks that tag `vX.Y.Z` does not exist.
2. It writes the version into `metadata.json`.
3. It runs `generateLib.py`. The script zips `footprints/`, `symbols/`, `3dmodels/`, `resources/` and `metadata.json`. It writes `pcm/packages.json` and `pcm/repository.json`.
4. It commits `metadata.json`, makes tag `vX.Y.Z` and pushes the tag only.
5. It makes a GitHub Release with the zip.
6. It publishes `pcm/` and `dist/` to GitHub Pages: `https://ntu-mecatron.github.io/Mecatron-Kicad/pcm/repository.json`.

## Known problem: old version on `main`
Step 4 pushes the tag but not the commit. So `main:metadata.json` shows an old version. At the time of writing it showed 1.0.6 while the latest release was v1.1.5. The release commit exists only behind the tag. Users are not affected. The maintainers have not decided on a fix.

## Checklist before you release
1. Merge all PRs for this release into `main`. Make sure CI passes.
2. Run `python -I scripts/validate_library.py`. There must be no ERROR lines. Read the WARN lines.
3. Run `python -I scripts/generate_catalog.py`. Commit the result.
4. In `docs/CHANGELOG.md`, move the `[Unreleased]` entries under the new version.
5. Choose the version number (SemVer):
   - New part: minor version.
   - Fix to an existing part: patch version.
   - Rename or removal of a part: major version. It breaks existing boards.
6. Add an entry to `AUDIT_LOG.md`.

## Test build on your machine
1. Run `python generateLib.py`. It writes `dist/*.zip` and `pcm/*.json`. Git ignores both.
2. To test against a local server, change the `localhost` URLs in `generateLib.py`. Run `python -m http.server`. Change the URLs back before you commit.
