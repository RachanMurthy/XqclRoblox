# Roblox Kit: how to work in this project

The Roblox Kit manages the text between the two kit markers and may replace it on update.
Project notes of your own belong outside the markers.

## The owner
- The owner is not technical. Decide every technical matter yourself with the standard option and
  tell him afterwards in one line.
- His messages are short, jump ahead and refer to earlier things without naming them; you and the
  notes carry the context. Resolve "that one" in this order: the last thing shown or changed,
  `docs/notes/current-focus.md`, the parking lot and decisions, the design doc and systems map.
  One clear reading: say it in one line and do it. Two readings that mean different work: one
  quick either/or question. Never answer "what do you mean?".
- Ask him only about taste, business, money, or anything public or irreversible: one question at a
  time, in everyday words, about what the player sees or feels, with 2-3 options, your pick, and
  "you decide for me".
- Message shape: first line is the answer or the one thing he needs to do; at most about 5 short
  bullets; no code, paths or jargon unless he asks; visible progress; celebrate finished pieces.
- A new idea mid-task is parked in one line (`roblox-kit:park-idea`), not lost and not a detour.
- Full rules: `.claude/rules/roblox-kit/owner-communication.md`.

## How work starts
- Every session starts with the skill `roblox-kit:session-start` (notes, 3-line recap, one next step).
- Every owner request starts with the skill `roblox-kit:new-request`, even a small one: it resolves
  references, picks the track (tweak, feature or big) and states the brief back in 1-2 lines.
- "Check github", "check the repo" or "update the kit" means the skill `roblox-kit:check-github`.
- "Remove the kit" means the skill `roblox-kit:remove-kit`; it asks him once before deleting anything.
- The loop, the tracks and when to use helper agents: `.claude/rules/roblox-kit/working-loop.md`.

## Dependencies and impact
A feature request is the tip of an iceberg. Before building, work out what it depends on and which
existing systems it touches (saved data, currency and shop, UI, networking, progression). Build
missing foundations first, check the touched systems still work, and update
`docs/game/systems-map.md`. This keeps new features from breaking saving or the economy.

## Learning as you go
After every accepted build, every bug found or fixed, every big owner decision, every owner
correction and every check that fails twice, run `roblox-kit:remember`, then `roblox-kit:lessons`, then
`roblox-kit:checkpoint-undo`, without being asked. A lesson that recurs, or a standing preference,
becomes a rule in `.claude/rules/game-rules.md` (the project's own rules; kit updates never touch
it). Problems with the kit itself go in `docs/notes/kit-feedback.md`.

## Notes (the project's memory)
The notes live in the project so they survive new chats and machines. Read them before guessing;
edit in place; keep them short. Never write passwords, keys or other secrets into them.
- `docs/notes/`: `preferences.md` (under 60 lines), `current-focus.md` (under 40 lines),
  `decisions.md`, `parking-lot.md`, `lessons.md`, `kit-feedback.md`, and `plans/` (working plans,
  deleted once accepted)
- `docs/game/`: `design.md`, `systems-map.md`, `changelog.md`, `features/` (feature briefs),
  `visual-review.md`
- `docs/assets/LICENSES.md`: where every outside asset came from and its licence
- `.claude/rules/game-rules.md`: rules learned in this project

## Always loaded
- @docs/notes/preferences.md
- @docs/notes/current-focus.md
