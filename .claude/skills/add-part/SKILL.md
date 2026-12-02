---
name: add-part
description: Add or modify a footprint, symbol or 3D model in the Mecatron KiCad library following project conventions.
---
1. Read `docs/CONTRIBUTING.md`.
2. Ask the human for: the part number, the datasheet, the name, the matching symbol and the source of the 3D model (check the licence).
3. Create a branch. Edit the part.
4. Run the `validate-library` skill.
5. Update `docs/CHANGELOG.md` and `AUDIT_LOG.md`.
6. Open a PR. Do not push to `main`.
