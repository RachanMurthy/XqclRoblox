## What and why

Describe the change in a short paragraph and link the issue (for example "Closes #12").

## Type of change

- [ ] Docs or typo
- [ ] Skill (new or changed)
- [ ] Agent
- [ ] Templates or notes
- [ ] Install, update or removal steps
- [ ] Script, manifest or CI

## Skill review checklist

Every box must be true before this can be merged. If one is not, explain below.

- [ ] No hidden or encoded instructions: no HTML comments (other than the kit's two marker comments), no invisible or bidirectional Unicode characters, no base64 or other encoded text.
- [ ] No instruction tells the AI to skip confirmations, hide actions from the person, or act without asking.
- [ ] No network calls, downloads or new URLs except the ones listed below with a reason.
- [ ] No destructive commands (deleting files or history, force-pushing, wiping folders). Any command the AI is told to run is listed and explained below.
- [ ] No permission changes: nothing switches permission modes, skips permission prompts or adds allow rules.
- [ ] Facts cite their sources, with the date they were checked. Luau code was run in Roblox Studio.
- [ ] Tested in a real Claude Code session (summary below).
- [ ] `python scripts/validate_kit.py` and `python scripts/scan_risky.py --all` pass, or every finding is explained below.
- [ ] Every commit is signed off (`git commit -s`, Developer Certificate of Origin).
- [ ] AI assistance: I used an AI to write part of this and have read and tested every line, or I did not use one.

## New URLs, commands or downloads

List each one and say why it is needed, or write "none".

## Test session summary

How you loaded the change (for example `claude --plugin-dir .`), what you asked, and what the AI did.
