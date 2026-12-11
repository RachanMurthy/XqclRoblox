---
name: build-feature
description: "When a plan from plan-feature is ready, or the owner says 'go', 'build it', 'continue', 'keep going'. Runs the plan's tasks through savvy-flow when that plugin is installed (tiered workers and adversarial review), otherwise through the kit's own builder and reviewer agents with self-contained briefs, tiered model and effort, no overlapping files and review of every result against its brief. Loads the matching craft skills before briefing, keeps the progress display and the owner updated in plain words, then hands to verify-and-show."
---

# Build a feature

You are the orchestrator. You keep the plan, talk to the owner and judge results. Workers do the
building in fresh contexts and report back. Nobody claims a task done without evidence.

## Reads

- The plan file named in `docs/notes/current-focus.md` (`docs/notes/plans/<feature-name>.md`).
- `docs/notes/preferences.md` and `docs/notes/decisions.md`: anything that shapes a brief.
- `docs/notes/lessons.md`: pitfalls to put in briefs.
- `docs/research/<topic>.md` files the plan refers to.

## Writes

- The plan file: mark each task accepted, returned or blocked, with a one-line note.
- `docs/notes/current-focus.md`: the current step, so a new session can resume ("Shop: task 3 of
  6 accepted, task 4 next").

## Before briefing anyone

1. Load the craft skills the tasks need, so your briefs carry the right rules:
   `roblox-kit:roblox-code` for any code, `roblox-kit:roblox-visuals` and `roblox-kit:roblox-ui` for
   anything players look at. Pull the rules that matter for each task into its brief, and tell
   the worker to load the same skill.
2. Decide whether agents are worth it. A plan of one or two small tasks in a couple of files is
   faster done directly by you; delegate when tasks are independent, noisy, or need a fresh
   reviewer. Then still run the reviewer before showing.
3. Tell the owner the work has started, in one line: "Building the shop now, 6 steps."

## Progress display

Whenever the tool `mcp__savvy-progress__progress` is available (on either path below), keep it
current:

- After planning: call it with `title` (a few words), `total` (number of tasks), `tasks` (each
  with `title`, `tier` and `after` for dependencies) and `phase: "delegate"`. Each task title
  must equal the Agent `description` you will launch that task with, so the panel can match them.
- After each task is accepted: call it with `done` set to the number accepted so far.
- When switching to review or re-planning: update `phase` or `tasks`.
- At the end: call it with `finished: true`.

## Path A: savvy-flow is installed

If the skill `savvy-flow:savvy-flow` is available, run the plan through it. Give it the plan file
as the task list and the brief's "Done means" as the acceptance bar. It supplies tiered workers
(`savvy-flow:savvy-light`, `savvy-flow:savvy-medium`, `savvy-flow:savvy-careful`,
`savvy-flow:savvy-heavy`, `savvy-flow:savvy-fable`) and an adversarial review. Map the plan's
tiers straight onto those workers. Follow its own procedure for briefing, review and acceptance;
the rules under "Either way" below still apply.

## Path B: the kit's own agents

### Tiering

Pick model and effort per task by difficulty. Pass `model` on the Agent call, and effort when the
tool offers it.

| Tier | Work | Model, effort |
|---|---|---|
| light | Mechanical edits, renames, moving a value into config, small isolated fixes | sonnet, low |
| medium | Standard feature work with clear requirements in a few files | opus, medium |
| careful | Saved data, currency, purchases, anything where an easily missed case loses player progress | opus, high |
| heavy | Unfamiliar or messy code, multi-file changes, root-cause debugging | opus, xhigh |
| fable | Very hard logic or bugs that resisted a heavy attempt | fable, high |

### Brief for `roblox-kit:builder`

The builder sees nothing of this conversation. Every brief is self-contained:

1. **Goal:** one or two sentences, and why it matters to the player.
2. **Context:** files and folders to read, the owner preferences and decisions that apply,
   research files to read, the craft skill to load.
3. **Already ruled out or known pitfalls:** from research and `lessons.md`.
4. **Boundaries:** exactly which files or areas to change and which not to touch. No taste
   decisions beyond the brief; if one is needed, stop and report the question.
5. **Done when:** the task's checks from the plan.
6. **Output:** changed files, evidence (check command and its result, playtest output), open
   questions, in under 300 words.
7. **Verify:** which project checks to run for what it changed (from `roblox-setup`).

### Running builders

- Never give two builders the same files. Parallel tasks must touch separate files.
- Launch independent tasks in one message so they run together; at most about four at once.
- Only one agent drives Roblox Studio at a time, because a Studio session holds one place.
- Builders work in the main project folder, not in separate worktrees, so Studio sync sees
  their changes.

### Review every result

Before accepting a task, run `roblox-kit:reviewer` with the brief, the task's "Done when" list and
the changed files. It reports only blocking gaps. Then:

- **No blocking gaps and evidence present:** accept. Mark it in the plan file, update progress.
- **Blocking gaps:** return the task to a builder with the reviewer's findings quoted exactly
  and the same brief. At most two return rounds per task.
- **Still failing after two rounds:** retry once at a higher tier, or do it yourself if it is
  small. If it is still blocked, tell the owner in plain words what is not working and what
  you suggest (simplify, try another approach, or park it).

Check the evidence yourself too: a report that says "tests pass" without the command and output
is not evidence.

## Either way

- Keep the owner posted on long work with short plain lines: "Step 2 of 6: the buy button works.
  Now the coins saving." No code, no file names. Celebrate finished pieces briefly.
- If he sends a new idea mid-build, go through `new-request` (usually it gets parked).
- If a worker reports a taste question, ask it through `ask-owner`; never let a worker guess.
- If a worker finds that a foundation is missing or a system must change more than planned,
  update the plan file and tell the owner in one line if it changes what he gets.
- Keep `current-focus.md` current after each accepted task, so nothing is lost if the session ends.

## Next

When every task is accepted, hand to `verify-and-show`.
