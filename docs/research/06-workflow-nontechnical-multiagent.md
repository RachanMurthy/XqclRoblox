# 06 - Workflow for a non-technical owner: explore, plan, build with subagents, verify, remember

Research date: 2026-12-10. Scope: current (late 2026) best practice for a Claude Code "kit" that lets a
non-technical owner with ADHD build a Roblox game from short, high-level messages. Sources are listed at the
end. Everything below is summarised in our own words. Claims we could not check against a primary source
are marked **UNVERIFIED**. Roblox-specific tooling (Rojo, Studio MCP, Luau testing) is covered by other
research files; this file is about the way of working.

---

## Key takeaways for the kit

Process and sizing
1. Use one loop for everything: **understand -> explore -> (research) -> plan -> build -> verify -> show -> remember**.
   Every serious kit (Anthropic docs, superpowers, GSD, compound-engineering, spec-kit, BMAD) uses some version of it.
2. **Size the process to the task** in the first few seconds. Three tracks are enough:
   *Tweak* (one or two files, obvious result: just do it, verify, show), *Feature* (short brief + plan +
   subagents + review), *Big feature / new system* (research agents + written design + phased plan).
   BMAD's "Quick Flow vs full track" and superpowers' "small changes agreed in chat, projects get a design doc"
   are the models.
3. **Force thinking before code** for Feature and Big tracks: no edits until a short written brief exists
   (goal, player experience, what "done" looks like, out of scope). Anthropic's own advice is that jumping
   straight to code "solves the wrong problem"; the planner role is the part of their harness they kept even
   when newer models made other parts unnecessary, because without it the builder under-scopes.
4. **Keep the planner high-level and let the builder pick the technical detail.** Anthropic found that
   detailed technical choices in the spec cascade errors downstream.
5. Ask for **ambition on scope** internally: Claude tends to build the smallest thing that satisfies the
   request. For an owner who says "make a shop", the kit should default to a complete, polished version
   (empty states, feedback sounds, error cases) and say what it added.

Orchestration
6. The main session is the **orchestrator**: it talks to the owner, keeps the plan and memory files, and
   delegates. Subagents do the noisy work (wide code search, web research, building one piece, reviewing,
   running tests) and return **short summaries (about 1-2k tokens)**.
7. **Fan out only when the work splits cleanly.** Anthropic's scaling rule: simple lookup = 1 agent, a
   comparison = 2-4 agents, broad research = many agents with clearly divided areas. Coding usually has fewer
   parallel pieces than research; tightly coupled code changes stay with one builder.
8. Every worker brief is **self-contained**: objective, why it matters, files/areas to look at, what is
   already ruled out, boundaries (what not to touch), output format, and how to verify. Vague briefs caused
   duplicated work in Anthropic's research system.
9. **Tier model and effort by difficulty**: Haiku (or low effort) for lookups and mechanical edits, Sonnet/Opus
   medium for standard features, Opus high/xhigh (or Fable) for hard bugs and tricky systems. Default session
   is Opus 5.5 at medium effort per current docs.
10. **Workers write big outputs to files** (research notes, plans) and pass back a path plus a summary, to avoid
    the "game of telephone" where detail degrades through the orchestrator.
11. Use an **independent reviewer/verifier agent** that did not write the code, with read-only tools, checking
    the result against the brief, and told to *skip style*. A reviewer asked to find problems always finds
    something; fixing every nit adds bloat.
12. **Budget awareness**: multi-agent work costs roughly 15x the tokens of a chat (agents alone ~4x). Fan out
    for value, not by reflex; a fresh subagent can be slower than doing a small task inline.

Working with the owner
13. Turn every vague request into a **3-6 line plain-language brief**, state it back in one or two sentences,
    then proceed. Do not wait for approval on tweaks; for Features, show the brief and start unless he objects
    (UNVERIFIED as a measured best practice; it is a synthesis that fits his "take the lead" instruction).
14. **Never ask technical questions.** Decide file names, libraries, data structures, version numbers yourself
    and mention the choice in one line afterwards.
15. When input is truly needed (creative or business taste, money, irreversible actions), ask **one question at
    a time, with 2-3 concrete options and a recommendation**, in friendly everyday words. Use the multiple-choice
    question tool (AskUserQuestion) where available; it supports 1-4 questions per call and works in the main
    session only, not inside subagents.
16. **Report demo-first**: "Open Studio, press Play, walk to the blue stall, press E." Then 1-3 bullets of what
    changed, then one line of what's next. No code, no file lists unless asked.
17. Treat "I don't like it" as a **taste question, not a bug**: offer 2-3 visibly different directions (or
    variants side by side), undo is always available, and record what he disliked in the preferences file.

ADHD and missing context
18. **Short chunks, one thing at a time, bold the key word, numbered steps, no walls of text.** These are the
    consistent recommendations of ADHD and cognitive-accessibility guides (W3C COGA: clear words, short
    sentences, short blocks). Evidence is practical rather than clinical, but working-memory load is a
    well-documented ADHD difficulty, so offloading memory to the AI and to files is the core design principle.
19. Keep a **"current focus" file** (what we're doing now, what was just discussed, open threads) and update it
    after every turn that changes focus. Resolve "that one", "the thing from before" against it and the recent
    conversation.
20. **Confidence rule for references**: if one reading is clearly most likely, state it in one line
    ("Making the shop button bigger") and proceed; if two readings would lead to materially different work,
    ask a quick either/or question; never ask open-ended "what do you mean?".
21. **Topic jumps**: acknowledge the new idea, decide "do now" (tiny, or he clearly wants to switch) or
    "park it" (write to the idea parking lot), and never silently drop the unfinished task. If switching, write
    a one-line bookmark of where the old task stopped.
22. **Session-start recap**: three lines max - "Last time we...", "Still open...", "Want to continue with X, or
    something new?" Read the memory files first.

Memory and documentation
23. Persist state **outside the context window** in small files, read at session start: preferences, decision
    log, game design doc, "what exists" map, changelog, current focus/handoff, idea parking lot. Anthropic's
    long-running-agent work rests on exactly this (progress file + git history + feature list).
24. Keep always-loaded instructions short: **CLAUDE.md under ~200 lines**, only what Claude cannot find in the
    repo. Put procedures in skills (loaded on demand) and folder-specific rules in `.claude/rules/` with `paths:`.
    Use `@imports` only for files that must always load (they still cost context).
25. **Write memory at natural checkpoints**: after a decision, after an accepted feature, when he states a
    preference or corrects you, and before the session ends or the topic changes. Edit in place; don't append
    forever.
26. Update the **game design doc and "what exists" map after every accepted feature**, and add one plain-language
    changelog line ("Players can now buy speed coils in the shop").

Self-improvement and guardrails
27. **Lessons into rules, without bloat**: add a rule only when the same mistake happened twice or he corrected
    it; one line each; prune when obsolete. If a rule keeps being missed, make it a hook, not a louder sentence
    (current docs: ALL CAPS / IMPORTANT mostly causes over-application).
28. **Checkpoint commit after each accepted change**, with a plain-language message, so "undo the last thing"
    is always one step. Use Claude Code's rewind for in-session undo too, but remember it does not track files
    changed only by shell commands; git is the real safety net.
29. **Ask before anything destructive or irreversible** (deleting work, publishing the game, spending Robux or
    money, changing account settings). Enforce the zero-exception ones with permission deny rules or hooks.
30. **Never claim done without evidence**: a test run, a playtest log, a screenshot. Anthropic: Claude stops
    when work *looks* done; give it a pass/fail check and ask for the evidence, not the assertion.
31. Ship roughly **12 skills/agents** (spec in section 9): session-start, intake/brief, plan, build-orchestrator,
    researcher, builder, reviewer/verifier, playtest-demo, ask-owner, memory-keeper, parking-lot, undo/checkpoint,
    lessons, and design-doc updater.

---

## 1. Explore -> research -> plan -> build -> verify loops

### What Anthropic prescribes
- Current Claude Code best-practices page frames everything around three failure modes: Claude built the wrong
  thing (missing context), Claude said done when it wasn't (no check to run), or Claude broke a rule that must
  never be broken (needs enforcement, not a prompt line).
- The classic sequence is **explore, plan, code, commit**, with plan mode separating research from editing.
  For unclear requirements, the docs suggest letting Claude **interview** the user with multiple-choice
  questions until it can write a `SPEC.md`, then **start a fresh session to build from the spec** so the build
  starts with clean context and a written definition of done.
- "Give Claude a check to run" is described as the single highest-leverage habit: tests, a build exit code, a
  linter, a script diffing output, or a screenshot compared to a mockup. Ask for *evidence* (command + output,
  or screenshot).
- **Harness design for long-running apps** (Anthropic, 2026): a planner expands a 1-4 sentence prompt into a
  product spec; a generator builds feature by feature; a skeptical evaluator clicks through the running app
  (Playwright) and grades against hard thresholds. Before coding each chunk, builder and evaluator agree a
  short "contract" for what done means. With newer models the per-sprint ceremony was dropped and the evaluator
  ran once at the end, but **the planner and the evaluator were kept**. The principle stated: remove parts that
  are no longer load-bearing; the evaluator is worth its cost for tasks at the edge of what the model does
  reliably alone. A full harness run cost ~$125-200 and several hours vs ~$9/20 minutes solo, and the solo run
  shipped a broken core feature.
- **Building effective agents**: start with the simplest pattern that works (prompt chaining, routing,
  orchestrator-workers, evaluator-optimizer); add complexity only when it measurably helps.

### What community kits prescribe
- **superpowers (obra)**: brainstorming skill fires before any build, asks what and why, plays its
  understanding back in short chunks; small changes are agreed in chat, projects get a written design. Then
  worktree -> plan of 2-5 minute tasks (exact files, verification step per task) -> either a fresh subagent per
  task with a two-stage review (spec compliance, then code quality) or inline execution with one final review
  -> verification-before-completion -> finish branch. Skills are framed as mandatory workflows.
- **GSD / GSD Core**: discuss -> plan -> execute -> verify -> ship per phase. "Discuss" captures decisions
  before planning; plans are checked to fit a fresh context; executors run in parallel waves each with a clean
  context; `STATE.md` and `CONTEXT.md` persist across sessions; a `quick` mode exists for small jobs. (Command
  details beyond names: UNVERIFIED; the original repo is archived and moved to open-gsd/gsd-core.)
- **compound-engineering (Every)**: brainstorm -> plan -> work -> (simplify, review inside work) -> compound.
  The compound step writes what was learned into `docs/solutions/`, which later plans read. They claim most
  human time belongs in planning and review (~80%), not typing code.
- **GitHub spec-kit**: constitution (standing principles) -> specify -> clarify (ambiguity scan before
  planning) -> plan -> tasks -> analyze (consistency check) -> implement. Artifacts live per feature:
  `spec.md`, `plan.md`, `tasks.md`.
- **BMAD**: scale-adaptive tracks. Quick Flow (bug fixes, small features: a short tech spec only) vs full
  method (brief, PRD or game design doc, architecture, stories) vs enterprise. Rough guide: 1-5 stories -> quick.

### Sizing rule for this kit (synthesis)
| Track | Signals | Steps |
|---|---|---|
| Tweak | One visible thing, one or two scripts, reversible ("make the button red", "jump higher") | State interpretation in one line -> do -> verify -> demo line -> checkpoint commit |
| Feature | New mechanic or screen ("make a shop", "add pets") | Brief (3-6 lines) -> explore code -> quick research if unfamiliar -> plan of small tasks -> builders -> reviewer -> playtest -> demo -> update docs -> commit |
| Big | New system touching many parts, money/data/saving, or "make it look cooler" across the game | Parallel research agents -> 1-page design in GDD -> ask 1-2 taste questions -> phased plan -> build in phases, each verified and shown |

Rule of thumb: when unsure between two tracks, pick the bigger one for *thinking* but keep the owner-facing
part short.

---

## 2. Orchestrator + subagent patterns

### When to fan out
- Good uses (Anthropic docs and research post): independent pieces in parallel; keeping long output (wide
  searches, test logs, web research) out of the main conversation; a reviewer that hasn't seen how the work
  was done; a worker with fewer tools (read-only reviewer).
- Poor uses: tasks where all agents need the same context, tasks with many dependencies between pieces, most
  tightly coupled coding, low-value work. "Delegating for a better answer" does not work - the same model on
  the same task gives the same quality; a *fresh reviewer* helps because it hasn't seen your reasoning.
- Anthropic's research system: Opus lead + Sonnet workers beat a single Opus agent by ~90% on their research
  eval; token use explained ~80% of performance variance. Lead launched 3-5 workers at once, workers ran 3+
  tool calls in parallel, cutting research time up to 90%.

### Writing a self-contained worker brief
The worker sees nothing of the conversation. A good brief contains:
1. **Goal** in one or two sentences, and why it matters to the game.
2. **Context**: relevant files/folders, the owner's preferences that apply, decisions already made.
3. **Already ruled out / known pitfalls** so it doesn't repeat work.
4. **Boundaries**: exactly what to touch and what not to touch; no UI/taste decisions beyond the brief.
5. **Output format**: what to return (summary under N words, file paths, a findings file).
6. **Verification**: which check to run and to report the command and result.
Anthropic also teaches "start wide, then narrow" for research workers, and to stop when results are enough.

### Model and effort tiering
- Subagent frontmatter supports `model` (haiku, sonnet, opus, fable, inherit), `effort`, `tools`/
  `disallowedTools`, `memory` (user/project/local persistent folder), `isolation: worktree`, `maxTurns`,
  `skills` to preload, and `background`.
- Effort guidance from current docs: raise to high/xhigh when correctness depends on easily missed cases (bugs
  in unfamiliar code, data/saving changes); lower for fast back-and-forth; reserve max for hard solo problems
  (it overthinks ordinary work). Haiku suits simple subagent jobs.
- Suggested map: research/lookup -> Sonnet or Haiku; standard build -> Opus medium; saving/data/monetisation,
  tricky bugs -> Opus high; reviewer -> Opus medium, read-only tools.

### Avoiding duplicate work and context loss
- Give each worker a distinct area; the orchestrator keeps a task list with owners.
- Workers write findings to files and return paths + summary (research system "artifacts" pattern).
- The orchestrator saves its plan to a file so compaction or a new session doesn't lose it.
- Subagents can spawn subagents (default depth limit 3); keep delegation shallow for cost and clarity.
- Subagent descriptions are always loaded; keep them short (startup warning past ~15k tokens of descriptions).
  Put detail in the body.
- Workers cannot ask the owner questions (AskUserQuestion is unavailable in subagents) - they must report open
  questions back to the orchestrator.

### Cost control
- Use `/usage` to see spend by subagent/skill. Ask workers for short summaries. Cheaper models for simple jobs.
  `/clear` between unrelated tasks. Don't leave loops running in long sessions.
- Run at most one heavy test suite at a time; cap parallel test workers (from the owner's global rules).

---

## 3. Working with a non-technical owner

### From vague request to plain brief (synthesis)
Template the AI fills in silently, then shows in 1-3 lines:
- **What the player gets**: "A shop where players spend coins on speed and jump upgrades."
- **Where/when**: "A stall in the lobby; opens when you walk up and press E."
- **Done means**: "You can buy, coins go down, the upgrade works, it's still there after rejoining."
- **Not now**: "No real-money items yet."
Then: "I'll build that now. One choice for you: ..." (only if a taste question is needed).
The interview pattern in Anthropic docs (multiple-choice questions until a spec can be written) is the base,
but for this owner the AI should **answer most questions itself** and only surface taste/business ones.

### What to ask, and how
- Ask only what only he can give: look and feel, theme, which idea he likes more, prices that affect players,
  anything costing money, anything public or irreversible (owner's global rule, 17 Nov 2026).
- Format: one question, 2-3 options described by what the player would see or feel, a recommendation with a
  short reason, and an easy "you pick" option. Example:
  "Shop style? **A)** Cosy wooden market stall (my pick: fits the lobby) **B)** Neon sci-fi kiosk **C)** You decide."
- Friendly tone, no jargon. If a technical word is unavoidable, explain it in plain words first.
- Never ask "should I use a ModuleScript or a RemoteEvent?" style questions.

### Progress and reporting
- During long work: short visible progress ("Step 2 of 4: making the buy button work").
- When done, demo-first: exact steps in Studio (open, press Play, walk to X, press Y, what you should see),
  then what changed in plain words, then the one next suggestion.
- Report honestly what was not verified (e.g. "I couldn't test the purchase prompt in Studio; please try it").

### Handling "I don't like it"
- Don't defend the work. Ask a quick either/or about direction ("Too plain or too busy?") or show 2-3 variants.
- Offer instant undo ("I can put it back exactly as it was").
- Record the dislike and the reason in the preferences file so the next attempt avoids it.
- Superpowers' habit of playing back understanding in short chunks before building reduces this upfront.

---

## 4. ADHD-friendly collaboration and missing context

### What the guidance says
- Consistent recommendations from ADHD communication guides and cognitive-accessibility guidance (W3C COGA):
  one topic per message, short sentences, short blocks, headings/bold keywords, numbered steps instead of
  paragraphs, written recaps after discussions. W3C COGA's design guide includes "use clear words" and
  chunking patterns.
- Evidence quality: mostly practitioner guidance, not controlled studies of message formats (UNVERIFIED as
  clinical evidence). What *is* well established: working-memory deficits are among the largest and most
  consistent findings in ADHD (meta-analyses report large effects in children and effects in adults). That
  supports designing the kit so **the AI and files carry the memory**, not the owner.
- The "parking lot" (write a distracting idea down immediately, review later) is a widely recommended habit to
  free working memory; practical, not clinically proven (UNVERIFIED as evidence-based).
- Avoid over-simplifying: clear is not condescending.

### Message shape rules for the kit (synthesis)
- First line = the answer or the one thing he needs to do.
- Max ~5 short bullets; at most one question per message; bold the choice words.
- Visible progress for multi-step work (step X of Y, or a short checklist with ticks).
- No walls of text, no code blocks, no file paths unless he asks.
- Celebrate finished pieces briefly ("Shop works!") - small wins help motivation (UNVERIFIED).

### Resolving ambiguous references
Order of lookup when he says "that", "it", "the thing from before", "make that one bigger":
1. The last thing shown or changed in this conversation.
2. `current-focus.md` "recently discussed" list (last ~10 items, newest first).
3. The parking lot and decision log (for "the idea we had").
4. The game design doc / "what exists" map (for named game parts).
Then apply the **confidence rule**:
- One clear winner -> state it in one line and do it ("Making the shop sign bigger.").
- Two plausible readings with different work -> quick either/or ("The shop **sign** or the shop **button**?").
- Nothing fits -> offer the 2-3 most recent candidates as options, never "what do you mean?".
Cheap, reversible actions can proceed on the best guess; costly ones ask first.

### Capturing topic jumps
- New idea mid-task: one line acknowledgement + decision: "Nice idea - parked it. Finishing the shop first
  (about 2 more steps)." or, if he clearly wants to switch / it's tiny: "Switching. The shop is saved at step 3;
  I'll remind you."
- Always write a bookmark for the paused task in `current-focus.md` (what's done, next step).
- At the end of a task, offer the parked items: "Done. Earlier you mentioned pets - want that next?"

### Session-start recap
Read memory files, then at most 3 lines: what we did last time, what's open/paused, a suggested next step with
an easy alternative. Don't dump the whole log.

---

## 5. Persistent memory of preferences and decisions

### What the platform gives
- `CLAUDE.md` (project, user, local) loads every session; target under 200 lines; `@path` imports load too
  (max 4 hops) and still cost context. `.claude/rules/*.md` with `paths:` load only when working in matching
  files. `CLAUDE.local.md` for personal, git-ignored notes.
- **Auto memory**: Claude writes its own notes to `~/.claude/projects/<project>/memory/`; the first 200 lines or
  25KB of `MEMORY.md` (an index) load at session start; topic files are read on demand. It is machine-local
  (not in the repo), so the kit should keep the important memory **in the repo** as well.
- Subagents can have their own persistent memory folder (`memory: project` -> `.claude/agent-memory/<name>/`).
- Hooks (e.g. `SessionStart`) can print files into context deterministically if relying on Claude to read them
  proves unreliable.

### What good kits keep
- Anthropic long-running harness: progress log + feature list (JSON, because models are less likely to rewrite
  it wholesale - from secondary write-ups, UNVERIFIED) + git history + an init script; every new session reads
  them first.
- GSD: PROJECT, REQUIREMENTS, ROADMAP, STATE (current position), CONTEXT (decisions per phase), SUMMARY files.
- spec-kit: a constitution (standing principles) + per-feature spec/plan/tasks.
- compound-engineering: `docs/solutions/` learnings read by future plans.
- BMAD: a game design document (GDD) track exists for game projects.

### Suggested layout for this kit
```
CLAUDE.md                     # <200 lines: who the owner is, how to talk, the loop, checks, imports below
docs/memory/preferences.md    # owner's taste & working preferences (likes, dislikes, tone) - imported
docs/memory/current-focus.md  # now doing / paused bookmarks / recently discussed (last ~10) - imported
docs/memory/decisions.md      # dated one-liners: decision + why (newest first)
docs/memory/parking-lot.md    # side ideas, dated, with status
docs/game/design.md           # living game design doc (vision, loop, systems, art direction)
docs/game/what-exists.md      # map of built features -> where they live, how to try them
docs/game/changelog.md        # plain-language, newest first
docs/memory/lessons.md        # AI's own lessons (mistakes not to repeat), pruned
```
Only `preferences.md` and `current-focus.md` need to load every session (small); the rest are read by the
session-start skill or on demand.

### When to write, how to keep it short
- Write: on a stated preference or correction (immediately), after a decision, after an accepted feature, on a
  topic switch, before ending.
- Keep each file short: edit in place, merge duplicates, move stale items to an `archive` section or delete.
  Target: preferences <60 lines, current-focus <40 lines, decisions one line each.
- Periodic consolidation (the kit can run a memory-tidy skill every ~10 sessions).

---

## 6. Self-documentation

- **Living game design doc**: vision in 3 lines, core loop, list of systems with one-line descriptions, art and
  sound direction, monetisation stance, open questions. Updated whenever a feature is accepted or a decision
  changes it.
- **"What exists" map**: each feature -> how to try it in Studio, main scripts/places involved (for the AI),
  status (working / rough / broken). This is what lets the AI resolve "the shop thing" and lets new sessions
  orient fast (cheaper than re-exploring).
- **Plain-language changelog**: one line per accepted change, written for the owner ("Pets now follow you").
  Doubles as the commit message.
- Spec-kit and superpowers both keep per-feature spec/plan files; for this owner, keep feature briefs short and
  fold the lasting parts into the GDD after acceptance so documents don't multiply.

---

## 7. Self-improvement without bloat

- compound-engineering's compound step: after each piece of work, capture what was learned so the next plan is
  better. Anthropic's research system had an agent improve a tool description and cut task time ~40%.
- Anthropic docs: write only what Claude can't find in the repo, or what it had to be corrected on twice; keep
  CLAUDE.md short; if a line keeps being missed, the file is too long or it should be a hook; drop emphasis
  words. `/doctor` and prompt-audit can flag stale or contradictory instructions.
- Kit rule: a lesson goes into `lessons.md` (one line, with the trigger situation). Promote to a rule in
  CLAUDE.md or `.claude/rules/` only after it recurs. Review lessons occasionally and delete ones the model now
  handles by itself (Anthropic: strip parts that are no longer load-bearing).
- Owner taste goes to `preferences.md`, not to rules.

---

## 8. Guardrails

- **Checkpoint commits**: commit after each accepted change with the plain-language changelog line, so the
  owner can say "undo that" and the AI reverts exactly one step. Work on a branch for larger features
  (superpowers uses worktrees + finish-branch). Claude Code's `/rewind` restores files edited with its own
  tools in the main conversation but not files changed only via shell; git is the real backup.
- **No destructive actions without asking**: deleting files or game content, force-reverting, publishing the
  game, anything with money or account settings. Put zero-exception rules in permission `deny`/`ask` rules or
  hooks (deterministic), not just CLAUDE.md (advisory). Keep the enforced set small.
- **Verification before done**: Stop hook or explicit checklist - tests/lint pass, the playtest or log check
  ran, the reviewer found no blocking gap. Report evidence. superpowers' verification-before-completion skill
  and Anthropic's "give Claude a check" are the references.
- Unattended runs: know what done is, have a check, limit what it can touch, cap turns/spend, and a person
  approves anything irreversible.

---

## 9. Recommended skills and agents (13)

1. **session-start** (skill; trigger: first message of a session, or "where were we?"). Reads preferences,
   current-focus, recent changelog and parking lot; checks git for uncommitted work; gives a 3-line recap and
   one suggested next step. Could be backed by a SessionStart hook that prints current-focus.md.

2. **intake-brief** (skill; trigger: any new request that isn't a pure tweak). Resolves references, picks the
   track (tweak/feature/big), writes a 3-6 line plain brief (player gets / where / done means / not now),
   states it back in 1-2 lines, lists any taste question. Saves the brief to current-focus.

3. **ask-owner** (skill; trigger: a decision only the owner can make). Enforces the question format: one
   question, 2-3 player-visible options, a recommendation, "you decide" option, no jargon, explains any
   unavoidable term. Uses AskUserQuestion when available. Logs the answer to decisions/preferences.

4. **plan-feature** (skill; trigger: after intake for feature/big tracks). Explores the existing code (Explore
   agent), launches research if the area is unfamiliar, writes a plan of small tasks each with files and a
   verification step, marks which tasks can run in parallel. Keeps technical detail with the builder.

5. **researcher** (agent; read-only + web; Sonnet; trigger: unfamiliar mechanic or "best way to do X").
   Searches current Roblox docs/DevForum and examples, writes findings to `docs/research/` and returns a short
   recommendation with sources. Several can run in parallel on distinct questions.

6. **build-orchestrator** (skill; trigger: an approved plan). Dispatches builder agents with self-contained
   briefs (goal, context, boundaries, output, verification), tiers model/effort by difficulty, avoids
   overlapping files, merges results, then calls the reviewer and playtest steps.

7. **builder** (agent; full tools; Opus medium, high for data/saving; trigger: one plan task). Implements one
   task, runs the relevant checks, reports changed files, evidence, and open questions. Makes no taste
   decisions beyond the brief.

8. **reviewer** (agent; read-only tools; trigger: after building, before showing). Compares the change to the
   brief and plan: every "done means" item met, no obvious exploit (server trusts client) or data-loss risk,
   skips style. Returns blocking gaps only.

9. **playtest-verify** (skill/agent; trigger: before claiming done). Runs automated checks and whatever
   play-mode testing the Roblox tooling allows (see other research files; UNVERIFIED which Studio automation is
   available), collects evidence, and writes the owner's demo steps ("open Studio, press Play, walk to...").

10. **memory-keeper** (skill; trigger: preference stated, decision made, feature accepted, topic switch, session
    end). Updates preferences, decisions, current-focus, GDD, what-exists, and changelog; keeps files short;
    occasionally consolidates.

11. **parking-lot** (skill; trigger: owner mentions a new idea mid-task, or "what ideas do we have?"). Captures
    the idea in one line with date, bookmarks the current task, confirms in one sentence, and offers parked
    ideas when a task finishes.

12. **checkpoint-undo** (skill; trigger: change accepted -> commit; "undo", "put it back", "I liked it before").
    Commits with plain messages after accepted changes; on undo, shows in plain words what will be reverted and
    reverts exactly that step; never destroys history without asking.

13. **lessons** (skill; trigger: owner corrects the AI, a verification fails for a repeatable reason, or end of a
    feature). Writes a one-line lesson; promotes recurring ones into rules; prunes obsolete ones. Also handles
    "I don't like it" follow-up by recording taste into preferences.

Optional 14th: **polish-pass** (skill; trigger: "make it look cooler/better"). Runs a structured pass over
visuals, sound, juice/feedback and UI consistency, proposes 2-3 directions with the ask-owner format, then
builds the chosen one.

---

## Sources

Anthropic / Claude Code (primary)
- https://code.claude.com/docs/en/best-practices
- https://code.claude.com/docs/en/memory
- https://code.claude.com/docs/en/sub-agents
- https://code.claude.com/docs/en/agent-sdk/user-input (AskUserQuestion, via search results)
- https://www.anthropic.com/engineering/claude-code-best-practices
- https://www.anthropic.com/engineering/multi-agent-research-system
- https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- https://www.anthropic.com/engineering/harness-design-long-running-apps
- https://www.anthropic.com/engineering/building-effective-agents

Community kits
- https://github.com/obra/superpowers
- https://github.com/gsd-build/get-shit-done (archived) and https://github.com/open-gsd/gsd-core
- https://github.com/EveryInc/compound-engineering-plugin and https://every.to/guides/compound-engineering
- https://github.com/github/spec-kit and https://github.github.com/spec-kit/
- https://www.mintlify.com/bmad-code-org/BMAD-METHOD/concepts/scale-adaptive-planning
- https://github.com/hesreallyhim/awesome-claude-code
- https://lethain.com/everyinc-compound-engineering/ (commentary)

ADHD and accessibility
- https://www.w3.org/TR/coga-usable/
- https://pubmed.ncbi.nlm.nih.gov/23688211/ (Alderson et al. 2013, adult ADHD working memory meta-analysis)
- https://pubmed.ncbi.nlm.nih.gov/29106438/ (review of ADHD neurocognitive meta-analyses)
- https://fightingtalk.substack.com/p/adhd-friendly-communication-tips (practitioner guide)
- https://digitalcommunications.wp.st-andrews.ac.uk/2025/02/12/designing-for-users-with-adhd/
- https://dev.to/skippy_magnificent_8cce24/writing-neurodivergent-friendly-work-emails-a-guide-for-managers-and-teams-3g1
- https://chadd.org/attention-article/from-chaos-to-clarity-using-mind-maps-to-navigate-adult-adhd/
- https://affine.pro/blog/parking-lot-method-for-distractions (parking lot habit; practitioner)
