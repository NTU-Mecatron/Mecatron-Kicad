@AGENTS.md

# Claude Code specifics
- Project skills live in `.claude/skills/` (`validate-library`, `add-part`, `cut-release`). Use them instead of ad-hoc commands.
- Permissions in `.claude/settings.json` allow read-only git/gh, the repo scripts and `kicad-cli`; anything that writes to GitHub or `main` still prompts — keep it that way.
