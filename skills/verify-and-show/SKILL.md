---
name: verify-and-show
description: "When building is finished and before anything is called done: after build-feature, after a tweak, or when the owner asks 'is it done', 'does it work', 'can I try it', 'show me'. Runs the project's checks, a playtest through the playtester agent and, for visible changes, the visual-reviewer agent; never claims done without evidence. Then gives the owner plain demo steps (open Studio, press Play, walk to...), asks if he likes it, and on acceptance saves a checkpoint and updates the notes."
---

# Verify and show

Work that looks done is not done. Prove it works, then show the owner exactly how to see it for
himself, then let him decide.

## Reads

- The brief under "Now doing" in `docs/notes/current-focus.md`, especially "Done means".
- The plan file, if there is one (`docs/notes/plans/<feature-name>.md`).
- `docs/game/systems-map.md`: how to reach the feature in the game, for the demo steps.

## Writes

- `docs/notes/current-focus.md`: "Verified, waiting for the owner" or what failed.
- On acceptance, through `remember`, `lessons` and `checkpoint-undo`: the changelog line, the
  systems map, the design doc, the cleared focus, any new project rules and the commit.

## Steps

### 1. Run the checks

Run the project's checks as defined in `roblox-kit:roblox-setup`, on the changed code. Read that
skill for the exact commands; do not guess them. Keep the command and its result as evidence.

If a check fails, fix it (or send it back through `build-feature` for anything more than a small
fix) and run it again. Show the owner only work whose checks pass. A failure that could happen
again is a moment for `lessons`.

### 2. Playtest

Run the agent `roblox-kit:playtester` with:

- the brief and its "Done means" list,
- concrete things to try, in player terms ("walk to the stall, press E, buy the speed boost with
  enough coins, then with too few"),
- where the feature lives (from the systems map or the plan).

It uses the Roblox Studio connection when present: starts a playtest, reads the output log for
errors and exercises the feature. When there is no connection it says so and returns a list of
things the owner should try by hand. Errors in its report go back to `build-feature`.

### 3. Look at it (visible changes only)

If players will see something new or different (a screen, lighting, a model, effects), run the
agent `roblox-kit:visual-reviewer` with the brief and what changed. It applies the visual checklist
and uses screenshots when the Studio connection allows. Fix blocking findings before showing.

### 4. Decide what you can claim

Claim only what has evidence: a check result, a playtest log, a screenshot. If something could not
be verified (for example something that needs two real players, or there was no Studio
connection), say so plainly and put it in the demo steps for him to try.

### 5. Show the owner

Demo first. The first line says it is ready; then numbered steps he can follow without knowing
anything about Studio; then at most three bullets of what changed; then the question.

> **The shop is ready to try!**
> 1. Open your game in Roblox Studio.
> 2. Press the **Play** button at the top.
> 3. Walk to the wooden stall next to the spawn and press **E**.
> 4. Buy the speed boost. Your coins go down and you run faster.
> 5. Stop and press Play again: the boost is still there.
>
> - Also added: a buy sound and a "not enough coins" message.
> - I couldn't test it on a phone screen; worth a quick look if you have one.
>
> **Do you like it?**

Use player words and the names of things he can see. Explain any Studio term the first time
("the Output window, the panel at the bottom that shows messages").

### 6. Act on his answer

- **He likes it** ("yes", "nice", "perfect", or moves on to something new): in this order,
  `remember` (changelog, systems map, design doc, current focus), then `lessons` (anything that
  went wrong, new or corrected project rules), then `checkpoint-undo`, so one commit holds the
  change, the notes and the rules. Celebrate in a few words. Then offer the next thing: a paused
  task from `current-focus.md`, or one parked idea ("Earlier you mentioned pets; want that
  next?").
- **He wants a change** ("make it bigger", "different colour"): send it through `new-request`;
  it is usually a tweak.
- **He does not like it:** taste, not a bug. Do not defend the work. Ask one either/or about the
  direction through `ask-owner`, or offer 2 or 3 visibly different directions, and remind him
  undo is one step ("I can put it back exactly as it was"). Record what he disliked with
  `remember`, then `lessons`.
- **He found a bug:** reproduce it first, then fix through `new-request` as a tweak or feature.
  When the fix is verified, the same order applies: `remember`, then `lessons` (the cause and
  how to prevent it), then `checkpoint-undo`.
- **He makes a big decision** while looking at it ("make the whole game cosy", "no paid items
  ever"): `remember`, then `lessons`, then `checkpoint-undo` for any notes and rules changed.

## Rules

- Never say "done", "works" or "fixed" without evidence from steps 1 to 3.
- Keep logs, code and file paths out of messages to the owner. Evidence is for you and the
  notes; give him a plain summary of it if he asks.
- Always stop the playtest when finished, so Studio is not left in play mode.

## Next

Accepted, bug fixed or big decision: `remember`, then `lessons`, then `checkpoint-undo`, then
offer the next step. Changes wanted:
`new-request`. Undo: `checkpoint-undo`.
