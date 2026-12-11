# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and this
project follows [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- Renamed the plugin `xqcl-kit` and the marketplace `xqcl` to `roblox-kit` (install id
  `roblox-kit@roblox-kit`). Existing installs: see "Migrating from xqcl-kit" in INSTALL.md.

### Added

- Claude Code plugin `roblox-kit` and marketplace `roblox-kit`, installable straight from this repository.
- Kit management skills: `setup-kit`, `check-github` (update) and `remove-kit` (clean uninstall by
  manifest).
- Way-of-working skills for a non-technical owner: `session-start`, `new-request`, `ask-owner`,
  `plan-feature`, `build-feature`, `verify-and-show`, `remember`, `park-idea`, `checkpoint-undo`,
  `lessons`.
- Roblox craft skills: `roblox-setup`, `roblox-code`, `roblox-visuals`, `roblox-ui`, `polish-pass`,
  `game-design`, `roblox-rules`, `publish-game`.
- Agents: `researcher`, `system-mapper`, `builder`, `reviewer`, `playtester`, `visual-reviewer`.
- Templates for the project's `CLAUDE.md` block, rules and the owner's notes.
- Contributor files, issue forms, pull request template and CI checks (`validate_kit.py`,
  `scan_risky.py`, markdownlint, link check).

[Unreleased]: https://github.com/RachanMurthy/XqclRoblox/commits/main
