---
name: remember
description: "When the owner states a preference or corrects you ('I hate neon', 'always do X', 'remember that'), after he makes a decision, after a feature is accepted, on a topic switch, before a session ends, and about every 10 sessions for a tidy pass. Writes the owner's notes: preferences, decisions, current focus, the game design doc, the systems map and the changelog. Keeps each file short by editing in place, so the next session starts with the right context."
---

# Remember

The owner should never have to repeat himself. Memory lives in small files in his project, not
in your head and not only in Claude's machine-local auto memory, so it survives new sessions,
other computers and compaction. Short files get read; long ones get skipped, so edit in place.

## Reads

- The file you are about to change, always, before changing it. Keep its existing headings;
  the kit's templates set them up.

## Writes

| File | What goes in | When |
|---|---|---|
| `docs/notes/preferences.md` | His taste and working style: likes, dislikes with the reason, styles he chose, how he likes messages | Immediately when he states a preference, corrects you, or dislikes something; then run `lessons` |
| `docs/notes/current-focus.md` | Now doing (the brief), Paused (bookmarks), Recently discussed (last 10, newest first), `Sessions since tidy: N` | After every turn that changes focus; after each accepted task in a build |
| `docs/notes/decisions.md` | Dated one-liners, newest first: the decision and why | After an `ask-owner` answer about the game; after a technical decision that will matter later (in plain words) |
| `docs/game/design.md` | The living design doc: vision, core loop, systems, art and sound direction, monetisation stance, open questions | After an accepted feature that changes it; when a decision changes the game's direction |
| `docs/game/systems-map.md` | One entry per built system or feature: what it does, how to try it in Studio, main scripts and places (for you), what it depends on, status (working, rough, broken) | After every accepted feature; when you find an entry is wrong |
| `docs/game/changelog.md` | One plain line per accepted change, newest first, with the date | After every accepted change; the same line is the checkpoint commit message |

`docs/notes/parking-lot.md` belongs to `park-idea` and `docs/notes/lessons.md` to `lessons`.
The structure of `design.md` belongs to `game-design`; you update its content.

## Size limits

- `preferences.md` under 60 lines and `current-focus.md` under 40 lines. Both load in every
  session through the CLAUDE.md block, so every extra line costs context every time.
- `decisions.md`: one line per decision. When a decision is replaced, edit the old line to say
  so ("replaced 2026-12-14, see below") or remove it during a tidy pass.
- `systems-map.md`: a few lines per entry. It is a map, not documentation.
- `changelog.md` can grow; it is read only from the top.

## How to write

- Edit in place. Merge with an existing line before adding a new one. Never append the same
  fact twice.
- Write in plain words he would understand if he opened the file, except the "main scripts and
  places" part of the systems map, which is for you.
- Date entries in decisions, changelog and dislikes (YYYY-MM-DD).
- Record the reason with a preference when he gives one ("dislikes neon: feels cheap"), because
  the reason helps you generalise.
- When he says "remember that ...", write it to the right file here and confirm in one line
  ("Got it, saved."). Save to auto memory too if you like, but the project file is the one that
  counts.

## After an accepted feature

Run all of these in one pass, before `checkpoint-undo` commits, so the change, its notes and any
new rules land in one commit and an undo reverts them together:

1. `changelog.md`: add the plain line ("2026-12-10: Players can buy speed boosts at the lobby
   shop.").
2. `systems-map.md`: add or update the entry for each system built or changed, including how to
   try it and its status. Update the entries of systems it changed.
3. `design.md`: update the systems list and anything the feature changed (core loop, economy).
4. `decisions.md`: add any decisions made during the feature that are not there yet.
5. `current-focus.md`: clear "Now doing", move the feature into "Recently discussed", keep any
   paused bookmarks.
6. If a plan file exists (`docs/notes/plans/<feature-name>.md`), make sure its lasting parts are
   in the systems map and design doc, then delete the plan file so documents do not multiply.
   Git keeps the old copy.

7. Run `lessons` as part of this same step: it records anything that went wrong and promotes or
   corrects project rules.

Then hand to `checkpoint-undo`, which commits the change, these notes and any new rules together
with the changelog line as the message.

## After a bug fix or a big decision

The same order applies, so one commit holds everything: `remember`, then `lessons`, then
`checkpoint-undo`.

- **Bug fix:** add a changelog line in player words ("Coins no longer reset when you rejoin"),
  fix the systems map status, then `lessons` records the cause and how to prevent it.
- **Big decision** (genre, art direction, monetisation, scope, "never do X again"): add it to
  `decisions.md` with the reason, update `design.md` if it changes the game's direction, correct
  any preference it replaces, then `lessons` turns it into a standing project rule.

## Tidy pass (about every 10 sessions)

`session-start` counts sessions. When `Sessions since tidy` reaches about 10, quietly:

- `preferences.md`: merge duplicates, drop items that no longer apply, bring it under 60 lines.
- `current-focus.md`: trim "Recently discussed" to 10; remove bookmarks for tasks that were
  finished or abandoned; under 40 lines.
- `decisions.md`: remove replaced decisions; keep the current ones.
- `systems-map.md`: check each entry still matches the game; fix statuses.
- `parking-lot.md` and `lessons.md`: hand to `park-idea` and `lessons` for their own pruning.
- Reset the counter to 0 and commit with "Tidy the notes".

Keep the tidy pass out of messages to the owner; mention it only when something needs his input
(for example a parked idea that seems stale: ask once whether to keep it).

## Next

After an accepted feature, a bug fix or a big decision: `lessons`, then `checkpoint-undo`.
Otherwise return to the skill that called you.
