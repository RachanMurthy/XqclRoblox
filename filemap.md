# File map

One line per folder and significant file: `path`: what lives here, and when to touch it.

## Root

- `README.md`: what the kit is, safety notice, install pointer, welcome; touch when the pitch or the skill list changes.
- `INSTALL.md`: steps an AI follows to install, update and remove the kit; touch only with extra review, it changes the owner's project.
- `AGENTS.md`: instructions for AI agents maintaining this repo; touch when checks, rules or layout change.
- `filemap.md`: this map; touch when a folder or significant file is added, moved or removed.
- `LICENSE`: Apache-2.0 text; never edit.
- `CONTRIBUTING.md`: how to contribute, writing rules summary, review and release process; touch when the process changes.
- `CODE_OF_CONDUCT.md`: Contributor Covenant 3.0 with the reporting contact; touch only to change the contact.
- `SECURITY.md`: private reporting and what counts as a security issue; touch when scope or contact changes.
- `SUPPORT.md`: where questions, bugs and ideas go; touch when channels change.
- `CHANGELOG.md`: Keep a Changelog history; add a line under `[Unreleased]` with every user-visible change.
- `.gitattributes`: line-ending rules (LF, CRLF for Windows scripts); touch when adding a new binary or script type.
- `.editorconfig`: editor defaults (UTF-8, LF, indentation); touch rarely.
- `.markdownlint.jsonc`: markdownlint settings for CI; touch when a lint rule blocks valid content.

## Plugin

- `.claude-plugin/marketplace.json`: marketplace `roblox-kit` listing the plugin; touch when the plugin entry changes, never add a `version`.
- `.claude-plugin/plugin.json`: plugin `roblox-kit` metadata, no `version` field; touch for metadata changes only, with extra review.
- `skills/`: one folder per skill, run as `/roblox-kit:<name>`; names are fixed in SPEC section 4.
- `skills/<name>/SKILL.md`: the skill itself (frontmatter plus body under 500 lines); touch to change how that skill behaves.
- `skills/<name>/*.md`: reference files beside a SKILL.md, one level deep, linked from it; touch for long detail.
- `skills/setup-kit/`, `skills/check-github/`, `skills/remove-kit/`: install sync, update and uninstall; extra review, they change the owner's project.
- `skills/session-start/`, `new-request/`, `ask-owner/`, `plan-feature/`, `build-feature/`, `verify-and-show/`, `remember/`, `park-idea/`, `checkpoint-undo/`, `lessons/`: the way of working with the owner.
- `skills/roblox-setup/`, `roblox-code/`, `roblox-visuals/`, `roblox-ui/`, `polish-pass/`, `game-design/`, `roblox-rules/`, `publish-game/`: Roblox craft; touch when Roblox practice or policy changes (re-check dates).
- `agents/`: one file per subagent (`researcher`, `system-mapper`, `builder`, `reviewer`, `playtester`, `visual-reviewer`); touch to change an agent's job or return format.
- `templates/CLAUDE.block.md`: text placed between the kit markers in the owner's `CLAUDE.md`, at most 70 lines; touch with care, it loads every session.
- `templates/rules/`: rule files copied to `.claude/rules/roblox-kit/` in the owner's project; touch to change standing rules.
- `templates/notes/`: starting files for the owner's notes and game docs (SPEC section 5); touch to change their starting shape.
- `assets/`: original SVG artwork for the README; touch when the artwork changes.

## Checks and GitHub

- `scripts/validate_kit.py`: structure and writing-rule checks run by CI; touch when SPEC rules change.
- `scripts/scan_risky.py`: flags hidden, encoded, destructive or permission-bypass content for human review; touch to add patterns, with extra review.
- `.github/workflows/ci.yml`: CI jobs (validate, risky-content, markdownlint, link-check); touch with extra review, never use `pull_request_target`.
- `.github/ISSUE_TEMPLATE/`: issue forms (bug, new skill or improvement) and contact links; touch when intake questions change.
- `.github/PULL_REQUEST_TEMPLATE.md`: pull request form with the skill review checklist; touch when review rules change.
- `.github/CODEOWNERS`: the maintainer owns every file; touch when maintainers change.
- `.github/dependabot.yml`: weekly updates for pinned GitHub Actions; touch rarely.

## Design docs

- `docs/SPEC.md`: the design; it wins over research. Touch when a design decision changes.
- `docs/PLAN.md`: build tasks and owners; touch when planning work.
- `docs/research/`: dated research with sources (01 to 08); add a new file rather than rewriting old findings.
