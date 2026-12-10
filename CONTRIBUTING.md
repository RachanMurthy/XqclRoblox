# Contributing to XqclRoblox

Thank you for wanting to help. This kit turns Claude Code into a Roblox game studio for people who
are not programmers. Its skills and agents are instructions that other people's AI agents read and
follow on their own computers. That makes every change matter: a careless line can confuse
someone's AI, and a harmful one could damage their project. So we review carefully, and this guide
explains how to make that review quick and painless.

Please read the [Code of Conduct](CODE_OF_CONDUCT.md) before taking part. Found a security problem?
Do not open a public issue; follow [SECURITY.md](SECURITY.md) instead.

## What we welcome

- **Bug reports**: a skill or agent did the wrong thing, gave a confusing answer, or an install,
  update or removal step failed.
- **Improvements to existing skills**: clearer wording, better questions for the owner, a missing
  step, an outdated Roblox fact replaced with a current, cited one.
- **New skills or agents** that fit the kit's purpose. Please open an issue first so we can agree
  on the idea before you spend time writing it.
- **Docs and templates**: fixes to README, INSTALL, the note templates and examples.
- **Checks**: improvements to `scripts/validate_kit.py`, `scripts/scan_risky.py` or CI.

Small fixes such as typos and broken links can go straight to a pull request. For anything bigger,
open an issue first with the "New skill or improvement" form.

## How to propose a change

1. Fork the repository on GitHub.
2. Create a branch with a short, descriptive name, for example `fix-park-idea-wording`.
3. Make your change. Keep each pull request to one topic; small pull requests are reviewed faster.
4. Run the checks (see "Checking your change" below).
5. Commit with a sign-off: `git commit -s` (see the next section).
6. Open a pull request against `main` and fill in the template, including the review checklist and
   a short summary of your test session.

## Sign your commits (DCO)

Every commit needs a `Signed-off-by:` line with your name and email. `git commit -s` adds it for
you. If you forgot, `git commit --amend -s` fixes the last commit.

Why: by signing off you confirm the [Developer Certificate of Origin 1.1](https://developercertificate.org),
which says in short that you wrote the change, or have the right to submit it, and that it can be
shared under this project's license (Apache-2.0). It replaces a contributor license agreement: no
paperwork, just one line per commit. A check on each pull request confirms the sign-off is there.

## Writing rules for skills, agents and rules

The full rules are in [docs/SPEC.md section 6](docs/SPEC.md#6-writing-rules-for-skills-agents-and-rules).
In short:

- **One skill, one folder**: `skills/<name>/SKILL.md`, with optional reference files beside it, one
  level deep, linked directly from SKILL.md.
- **Frontmatter**: `name` equals the folder name, uses only lowercase letters, digits and hyphens,
  is at most 64 characters, and never contains "claude" or "anthropic". `description` is written in
  the third person, says what the skill does and when to use it with trigger phrases first, and stays
  under 1,024 characters.
- **Length**: the SKILL.md body stays under 500 lines. Long detail goes into a reference file.
- **Agents**: `name` (equal to the file name) and `description`, and only the fields listed in the
  research. Each agent prompt says what to return and that large output goes to a file.
- **Plain wording**: no ALL CAPS emphasis and no stacks of "CRITICAL" or "MUST". Give the reason for
  a rule instead; the AI follows reasons better than shouting.
- **Voice**: standing instructions to the AI, addressed as "you". The human is "the owner". Never name
  a real person in skills, agents, rules or templates.
- **Facts that change** (versions, Roblox policies, prices) carry the date they were checked and tell
  the AI to re-check the official page before relying on them. Do not state unverified claims as
  fact.
- **No em dashes or en dashes, no emojis** in skills, agents, rules and templates.
- **Hand-offs**: every skill says which notes it reads and writes, and ends by naming the next skill.
- **Safety** ([SPEC section 5](docs/SPEC.md#5-what-lands-in-the-owners-project)): nothing hidden, no
  encoded text, no instruction to change permission modes or allow rules, no secrets, no
  download-and-run commands, every command shown is the command that runs, and one consent gate
  before any change to the owner's project.

## Checking your change

Run both checks from the repository root. They need only Python 3 and work on Windows, macOS and
Linux:

```sh
python scripts/validate_kit.py
python scripts/scan_risky.py --all
```

`validate_kit.py` checks the structure and the writing rules above. `scan_risky.py` lists lines a
maintainer must read, such as hidden characters, encoded blobs, deletion commands and permission
bypasses. A finding is not an accusation; it means a person has to look. If your change names one of
these patterns on purpose (for example, documentation that explains what is not allowed), add the
text `kit-scan: allow` to that line and say why in the pull request.

## Testing a skill in a real Claude Code session

Checks catch structure problems, not behaviour. Before you open a pull request, try your change
the way the owner would:

1. Make a throwaway Roblox project folder (never your real game).
2. Start Claude Code there with your branch loaded as a plugin:
   `claude --plugin-dir <path-to-your-checkout>`.
3. Trigger the skill with the kind of short, casual message the owner would send, for example
   "make the shop look cooler" or "do the thing from before".
4. Check that the AI picked the right skill, asked at most one plain question at a time, did what
   the skill says, and handed off to the next skill.
5. Write a short summary in the pull request: what you asked, what the AI did, and anything
   surprising. Remove secrets and personal details.

If your change touches Luau code examples, run them in Roblox Studio first.

## How review works

- A maintainer reads every line of every pull request, in the raw file as well as the rendered view,
  so hidden content cannot slip through.
- Changes to install, update or removal steps, and anything that tells the AI to run commands,
  download files or contact a website, get extra scrutiny. Expect questions and please explain each
  command in the pull request.
- CI must be green. If `scan_risky.py` reports findings, the check stays red until a maintainer has
  read each one and added the `security-reviewed` label. Only maintainers can add it.
- We squash-merge, so your pull request becomes one commit on `main`.
- Reviews can take a few days. A friendly ping after a week is welcome.

## AI-written contributions

You are welcome to use an AI to help write your contribution. You must have read every line and
tested the change yourself, and you are responsible for it, just as if you had typed it. Tick the AI
box in the pull request template. Pull requests that look generated in bulk and untested may be
closed without a detailed review.

## Release process

Releases are made by the maintainer:

1. A pull request named "release: vX.Y.Z" moves the items under `[Unreleased]` in
   [CHANGELOG.md](CHANGELOG.md) to a new version section with the date.
2. CI passes and the maintainer merges it.
3. The maintainer tags that commit on `main` as `vX.Y.Z` and creates a GitHub release with the
   changelog section as its notes. Release tags are never moved; mistakes are fixed with a new patch
   release.

Versions follow [Semantic Versioning](https://semver.org): a removed or renamed skill or agent, or
a change in behaviour people rely on, is a major version; a new skill, agent or template is a minor
version; wording and link fixes are a patch. `plugin.json` deliberately has no `version` field, so
installs follow the reviewed commits on `main`; users who want a fixed version install from a tag.

## Questions

Ask in [GitHub Discussions](https://github.com/RachanMurthy/XqclRoblox/discussions). See
[SUPPORT.md](SUPPORT.md) for where each kind of question goes.
