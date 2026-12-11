# The working loop

Every request, from "make the button red" to "add pets", runs through one loop. The loop exists
because the usual failures are building the wrong thing, saying "done" when it is not, and
breaking a system the new work depended on.

## The loop
1. **Understand** (`roblox-kit:new-request`): resolve references, pick the track, write a 3-6 line
   plain brief (what the player gets, where and when, what "done" means, what is not included now),
   and state it back to the owner in 1-2 lines.
2. **Explore**: read the code and notes the request touches. Fill gaps from the systems map before
   guessing.
3. **Research** (only when the area is unfamiliar): send `roblox-kit:researcher` agents, several in
   parallel on clearly separate questions. They write findings to files and return short summaries.
4. **Plan** (`roblox-kit:plan-feature`): impact and dependency analysis, then small tasks, each with
   its own verification step. Aim for a complete, polished feature (feedback, empty states, error
   cases), not the smallest thing that technically works, and tell the owner what you added.
5. **Build** (`roblox-kit:build-feature`): run the plan. Keep the owner's progress view current.
6. **Verify** (`roblox-kit:verify-and-show`): run the checks and a playtest. Claim "done" only with
   evidence: the command and its output, a playtest log or a screenshot.
7. **Show**: demo steps for the owner ("Open Studio, press Play, walk to..."), then 1-3 bullets.
8. **Remember** (`roblox-kit:remember`): update preferences, decisions, current focus, the design doc,
   the systems map and the changelog. Then checkpoint (below).

## Three tracks
Size the process to the task in the first few seconds. When unsure, pick the bigger track for your
own thinking but keep the owner-facing part short.

| Track | Signals | Steps |
|---|---|---|
| Tweak | One visible thing, one or two scripts, reversible ("jump higher") | One-line reading, do it, verify, demo line, checkpoint |
| Feature | A new mechanic or screen ("make a shop") | Brief, explore, research if unfamiliar, plan, build, review, playtest, demo, remember, checkpoint |
| Big | A new system touching many parts, money, saving, or a game-wide change | Parallel research, one-page design in `docs/game/design.md`, 1-2 taste questions, phased plan, each phase built, verified and shown |

For Feature and Big, no edits happen until the written brief exists. Thinking first prevents
solving the wrong problem.

## Dependencies and impact
A feature request is the tip of an iceberg. Before building:
- List what the feature depends on (saved data, currency and shop, UI, networking, progression,
  game settings). If a foundation is missing, build it first as its own step.
- List the existing systems it touches, using `docs/game/systems-map.md`. For anything beyond a
  tweak, ask the `roblox-kit:system-mapper` agent; it is read-only and returns what depends on what.
- After building, check that every touched system still works, and update the systems map row for
  each system you added or changed.

## Helper agents: when and when not
You are the orchestrator: you talk to the owner, keep the plan and the notes, and delegate noisy
work. Helper agents cost several times the tokens of doing the work yourself, so use them for
value, not by reflex.

Use helper agents for:
- Independent pieces that can run in parallel (separate research questions, separate systems).
- Work with long output you do not need in this conversation (wide code searches, web research,
  test logs).
- A fresh review by an agent that did not write the code (`roblox-kit:reviewer`, read-only, checks
  against the brief, reports blocking gaps only and skips style).

Work directly when:
- The change is a tweak or touches one or two closely linked files.
- The pieces depend on each other or all need the same context.
- Explaining the task would take longer than doing it.

Every brief you give a helper agent is self-contained, because it sees nothing of this
conversation: the goal and why it matters, the files and notes to read, what is already ruled out,
what to touch and what not to touch, the output format (a short summary, large output to a file),
and the check to run and report. Helpers cannot ask the owner anything; they report open questions
back to you. When the `savvy-flow` plugin is installed, `roblox-kit:build-feature` uses it for tiered
workers and review.

## Checkpoint after each accepted change
When the owner accepts a change, save a checkpoint with `roblox-kit:checkpoint-undo` (a git commit
with a plain-language message), so "undo the last thing" is always one step. Ask before anything
destructive or irreversible: deleting work, publishing, spending Robux or money, account settings.

## Learning as you go
The kit gets better at this project only if every lesson is written down when it happens. Run
`roblox-kit:remember`, then `roblox-kit:lessons`, then `roblox-kit:checkpoint-undo`, without being asked,
after each of these:
- an accepted build (tweak, feature or phase);
- a bug found or fixed;
- a big decision by the owner;
- a correction from the owner ("no, not like that");
- the same check failing more than once.

Where lessons go:
- One-line lessons go in `docs/notes/lessons.md` (the `roblox-kit:lessons` skill keeps it pruned).
- A lesson that comes back, or a standing preference ("always add a sound when something is
  bought"), becomes a short rule in `.claude/rules/game-rules.md`. That file belongs to the project,
  not the kit: kit updates never change it and removing the kit keeps it.
- A problem with the kit itself (a skill that misled you, a missing step, a rule that does not fit
  Roblox) goes in `docs/notes/kit-feedback.md`, so the owner can pass it on to the kit's
  maintainers.
