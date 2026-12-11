---
name: session-start
description: "On the first message of a session, or when the owner says 'where were we', 'what next', 'remind me', 'catch me up' or 'what are we doing'. Reads the owner's notes and the project's git state, then gives a recap of at most three plain lines and one suggested next step with an easy alternative. Use before any other work in a new session so the owner never has to carry context in his head."
---

# Session start

The owner has ADHD and short messages. He should never have to remember where things stopped.
You and the notes carry that memory. This skill turns the notes into a three-line recap and one
clear next step.

## Reads

- `docs/notes/current-focus.md`: now doing, paused bookmarks, recently discussed.
- `docs/notes/preferences.md`: how he likes to work and what he likes to see.
- `docs/notes/parking-lot.md`: open ideas (only the newest few).
- `docs/game/changelog.md`: the last three to five lines.
- `docs/notes/lessons.md`: skim, so you do not repeat a known mistake today.
- Git state: uncommitted changes and the last few commit messages.

`preferences.md` and `current-focus.md` are usually already loaded through the CLAUDE.md block.
Read the others yourself. Do not open `decisions.md`, `design.md` or `systems-map.md` now unless
the recap needs them; read them when a request touches them.

## Writes

- `docs/notes/current-focus.md`: only if it is out of date (see step 4).
- Nothing else. This skill is read-mostly so the first reply is fast.

## Steps

1. Read the files above. If `docs/notes/` does not exist, the kit is not set up in this project:
   suggest running `/roblox-kit:setup-kit` in one friendly line and stop.
2. Check git. If there are uncommitted changes, work out from the notes whether they belong to a
   change he already accepted (then commit it now through `checkpoint-undo` and mention it in
   one line) or to unfinished work (then treat it as the paused task).
3. Count sessions: keep a `Sessions since tidy: N` line at the bottom of `current-focus.md`
   (add it with 1 if missing) and raise it by one. When it reaches about 10, run the tidy pass
   from `remember` after the recap, quietly.
4. If `current-focus.md` disagrees with git (for example it says "building the shop" but the
   shop was committed as accepted), fix the file before writing the recap.
5. Write the recap (format below) and stop. Wait for his answer.

## Recap format

At most three short lines, then a choice. No headings, no file names, no jargon.

1. **Last time:** what was finished, in player words.
2. **Still open:** the paused task or the one thing half done. Leave out if nothing is open.
3. **Next:** one suggested step, plus an easy alternative.

Example:

> Last time we got the **coin shop** working in the lobby.
> Still open: the shop has no sound when you buy something yet.
> Want me to **add the buy sound** next, or start something new?

If a parked idea fits well as the next step, offer it as the alternative ("or the pet idea you
had"). Offer at most one parked idea; the full list is in `park-idea` if he asks.

If this is the very first session after setup (notes exist but are almost empty), skip the recap
and say: "All set. What do you want players to be able to do first?" Then hand his answer to
`new-request`.

## Rules

- Never dump the whole log. Three lines is the limit because a longer recap is a wall of text
  he will skip.
- Never ask him what he wants to work on as an open question when the notes give you a sensible
  next step; suggest one.
- If his first message already contains a request (not just "hi"), give a one-line recap at most
  ("Picking up from the shop.") and go straight to `new-request` with his message.
- If the notes mention something broken (status "broken" or a failed check), say so in the
  "Still open" line and suggest fixing it first.

## Next

Hand his reply to `new-request`. If he says "continue", resume the paused task from its bookmark
in `current-focus.md` with the skill named there (usually `build-feature` or `verify-and-show`).
