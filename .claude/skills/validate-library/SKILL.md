---
name: validate-library
description: Run the Mecatron KiCad library health checks (3D link resolution, format/variable consistency, kicad-cli load test) and regenerate the component catalog. Use before any PR or release.
---
1. From the repo root, run `python -I scripts/validate_library.py --kicad-cli "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"`. Change the path for your KiCad version.
2. Fix each ERROR line. An ERROR blocks the PR. Report each WARN line. Do not fix unrelated warnings without approval.
3. Run `python -I scripts/generate_catalog.py`. Include the `docs/CATALOG.md` diff in the PR.
4. State what you did not check: electrical correctness and datasheet match.
5. Add an entry to `AUDIT_LOG.md`.
