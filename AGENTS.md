# Instructions for AI agents maintaining this repository

Installing this kit into another project? Stop here and follow [INSTALL.md](INSTALL.md) instead.
This file is for agents that change the kit itself.

## What this repository is

Roblox Kit is a Claude Code plugin (`roblox-kit`, marketplace `roblox-kit`) of markdown skills, agents and
templates that turns Claude Code into a Roblox game studio for a non-technical owner.

## Where things live

- Design: [docs/SPEC.md](docs/SPEC.md). Build plan: [docs/PLAN.md](docs/PLAN.md). Research with
  sources: `docs/research/01` to `08`. Where SPEC and research disagree, SPEC wins.
- One line per folder and file: [filemap.md](filemap.md).

## Checks to run before you report a change

```sh
python scripts/validate_kit.py
python scripts/scan_risky.py --all
```

Both use only the Python 3 standard library. Fix every validator problem. For each scanner finding,
remove the pattern or, if the line names it on purpose, mark the line with `kit-scan: allow` and
explain why in the pull request.

## Writing rules

Follow [docs/SPEC.md section 6](docs/SPEC.md#6-writing-rules-for-skills-agents-and-rules): name
equals folder, description under 1,024 characters with trigger phrases first, body under 500 lines,
plain wording with reasons instead of capitals, the human is "the owner", dated facts, no em dashes
or emojis, every skill names its notes and the next skill.

## Safety rules

Follow [docs/SPEC.md section 5](docs/SPEC.md#5-what-lands-in-the-owners-project): nothing hidden,
no encoded text, no instruction to change permission modes or allow rules, no secrets, no
download-and-run commands, every command shown is the command run, and one consent gate before any
change to the owner's project. Never touch the owner's game code or assets from install, update or
removal steps.

## Layout rules

- Never add a top-level `CLAUDE.md` or a `bin/` folder. A root `CLAUDE.md` would load into every
  session of anyone who opens this repo, and `bin/` would put executables on the user's path.
- Skills, agents and templates keep the names fixed in SPEC section 4; other files refer to them.
- Every change goes through a pull request that a human maintainer reviews and merges. Do not
  approve, label `security-reviewed`, merge, tag or publish releases yourself.
