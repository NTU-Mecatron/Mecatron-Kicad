---
name: validate-library
description: Run the Mecatron KiCad library health checks (3D link resolution, format/variable consistency, kicad-cli load test) and regenerate the component catalog. Use before any PR or release.
---
1. From the repo root run `python -I scripts/validate_library.py --kicad-cli "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"` (adjust path/version).
2. Any ERROR blocks the PR. Report WARNINGs; do not silently fix unrelated ones.
3. Run `python -I scripts/generate_catalog.py` and include the `docs/CATALOG.md` diff.
4. State what is NOT verified (electrical/datasheet correctness, DRC) and append an entry to `AUDIT_LOG.md`.
