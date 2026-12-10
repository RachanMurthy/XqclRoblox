# Build plan

Research tasks 1-8 are done (`docs/research/`). Build tasks run in parallel on separate files.
Each worker reads `docs/SPEC.md` first and verifies its own files (frontmatter fields, name equals
folder, description under 1,024 characters, JSON parses, no em dashes).

| # | Task | Tier | Owns | Source |
|---|------|------|------|--------|
| 9 | Build kit core and install flow | careful | `.claude-plugin/`, `INSTALL.md`, `skills/setup-kit`, `skills/check-github`, `skills/remove-kit`, `templates/` | research 01, 02, 06 |
| 10 | Build way-of-working skills | careful | the ten way-of-working skills, agents `researcher`, `system-mapper`, `builder`, `reviewer`, `playtester` | research 01, 06 |
| 11 | Build Roblox engineering skills | medium | `skills/roblox-setup`, `skills/roblox-code` | research 03, 04 |
| 12 | Build visuals and UI skills | medium | `skills/roblox-visuals`, `skills/roblox-ui`, `skills/polish-pass`, agent `visual-reviewer` | research 05 |
| 13 | Build design and publishing skills | medium | `skills/game-design`, `skills/roblox-rules`, `skills/publish-game` | research 07 |
| 14 | Build contributor rules and checks | medium | community files, `.github/`, `scripts/`, `AGENTS.md`, `filemap.md` | research 08 |
| 15 | Build README and artwork | fable | `README.md`, `assets/` | SPEC, orchestrator's design brief |

After review: one validation pass over the whole repo, first commit, push, then repository
protection settings.
