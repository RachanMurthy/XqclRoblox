---
name: plan-feature
description: "After new-request picks the feature or big track: 'make a shop', 'add pets', 'add trading', 'make a quest system'. Explores the existing game and the systems map, runs the system-mapper agent to find what the feature depends on and which systems it touches, researches unfamiliar areas with parallel researcher agents, and writes a plan of small tasks with files and a verification step each. Defaults to a complete, polished feature. The owner sees only a 3-5 line plain summary."
---

# Plan a feature

A feature request is the tip of an iceberg. "Make a shop" quietly needs coins, saving, a screen,
a way to open it, and server checks so nobody cheats. Planning finds all of that before anyone
writes code, builds missing foundations first, and turns the work into small tasks a builder can
finish and prove.

Keep the plan high level about technique. Say what each task must achieve and how to check it;
let the builder pick the technical detail, because detailed technical choices made up front
cascade into errors later.

## Reads

- The brief under "Now doing" in `docs/notes/current-focus.md`.
- `docs/game/systems-map.md`: what exists, where it lives, its status.
- `docs/game/design.md`: vision, core loop, art direction, monetisation stance.
- `docs/notes/decisions.md` and `docs/notes/preferences.md`: settled choices and taste.
- `docs/notes/lessons.md`: mistakes not to repeat in this kind of work.
- The game code itself, as far as the feature reaches.

## Writes

- `docs/notes/plans/<feature-name>.md`: the technical plan (create the folder if missing). It
  survives compaction and new sessions; `remember` folds the lasting parts into the design doc
  and systems map after acceptance and then deletes the plan file.
- `docs/notes/current-focus.md`: a one-line pointer to the plan file and the current step.
- `docs/research/<topic>.md`: written by researcher agents.
- `docs/game/design.md`: for big features, a one-page section through `game-design`.

## Steps

Copy this checklist into your working notes and tick it off:

- [ ] 1. Explore the existing code and docs
- [ ] 2. Map dependencies with `roblox-kit:system-mapper`
- [ ] 3. Research unfamiliar areas with `roblox-kit:researcher`
- [ ] 4. Add the polish list
- [ ] 5. Write the plan file
- [ ] 6. Show the owner a 3-5 line summary; ask only taste questions

### 1. Explore

Read the systems map first; it is cheaper than searching. Then look at the code the feature will
reach: the systems it mentions and their neighbours. For a wide search across many files, use
the built-in Explore agent so the file dumps stay out of your context. If the systems map is
missing or clearly stale, note that; the system-mapper will help rebuild it.

### 2. Map dependencies

Run the agent `roblox-kit:system-mapper` with a self-contained brief: the plain brief, the path of
`docs/game/systems-map.md`, and the folders that hold game code. It returns:

- **Depends on:** systems the feature needs (saved data, currency, UI framework, networking,
  progression, input).
- **Touches:** existing systems that will be used or affected.
- **Must change:** existing systems that need edits, and why.
- **Missing foundations:** needed systems that do not exist yet.
- **Risks:** data loss, cheating, performance, breaking something that works.
- **Suggested order.**

Missing foundations become the first tasks of the plan. If a foundation is a whole system
(saving, currency), the request is now big: plan it in phases and say so in the summary.

### 3. Research when the area is unfamiliar

Research when the mechanic is new to this project, depends on a Roblox service or policy you
have not used here, or the owner asked for "the best way". Skip research for things the craft
skills (`roblox-code`, `roblox-visuals`, `roblox-ui`) already cover.

Scale the number of `roblox-kit:researcher` agents to the question:

- A simple lookup ("how does Roblox limit text in chat bubbles?"): 1 agent.
- A comparison ("three ways to make pets follow the player"): 2 to 4 agents, one per option.
- Broad research ("how do top simulator games structure rebirths, shops and pets?"): more
  agents, at most about 5 at once, each with a clearly divided area.

Give each researcher one question, the reason it matters, what is already known or ruled out,
and the file to write: `docs/research/<topic>.md`. Launch them in one message so they run in
parallel. Multi-agent work costs many times the tokens of a chat, so fan out for value, never by
reflex; one good researcher beats four overlapping ones.

### 4. Add the polish list

The owner wants a complete, polished feature, not the minimum. By default the plan includes:

- **Feedback:** a sound and a visual reaction for every action (buy, fail, open, close).
- **Empty states:** what shows when there is nothing yet (no pets, empty inventory).
- **Error cases:** not enough coins, inventory full, double clicks, leaving mid-action.
- **Phone and PC:** touch-friendly buttons and layouts that fit small and large screens.
- **Persistence:** anything the player earns survives leaving and rejoining.
- **Server authority:** the server decides prices, rewards and ownership; the client only asks.
- **Rules:** if the feature involves Robux, random rewards, chat or player-made content, include
  a check against `roblox-rules`.

Write down which of these you added so you can tell the owner in one line.

### 5. Write the plan file

For a big feature, first add a one-page section for the new system to `docs/game/design.md`
using `game-design` (what it is for the player, how it fits the core loop, what is out of
scope). The plan then follows that page.

Small tasks, each finishable and checkable on its own. Format per task:

```
### Task N: <few words, reused as the agent description>
- Goal: what this task achieves, in one or two sentences
- Files or areas: where the work happens; what not to touch
- Done when: concrete checks drawn from the brief's "Done means"
- Verify: the check to run (project checks from roblox-setup, a playtest step, a screenshot)
- Runs: parallel, or sequential after task M
- Tier: light, medium, careful, heavy or fable (see build-feature)
- Craft skills: roblox-code, roblox-visuals, roblox-ui as needed
```

Rules for the task list:

- Foundations first, then the feature, then polish, then a final playtest task.
- Two tasks that edit the same files are sequential, never parallel.
- Tightly coupled code stays in one task; split only where the work separates cleanly.
- Big features are split into phases; each phase ends in something the owner can see and try.
- Note at the top which systems-map entries must be updated after acceptance.

### 6. Show the owner

He never sees the technical plan. Show 3 to 5 plain lines:

> Plan for the **shop**:
> - First I'll add **coins that save**, since the game doesn't have them yet.
> - Then the shop stall in the lobby: walk up, press E, buy speed and jump boosts.
> - I'm also adding buy sounds, a "not enough coins" message, and phone-friendly buttons.
> About 6 steps. Starting now.

Ask only taste questions, through `ask-owner`, and only the ones that change what the player
sees (style, prices). Ask the most important one now; decide the rest. For big features, ask at
most one or two. Start building unless he objects.

## Next

Hand the plan file to `build-feature`.
