# 01 - Claude Code project configuration (formats and best practices, Dec 2026)

Researched 2026-12-10 from the official docs at code.claude.com/docs and platform.claude.com/docs
(primary sources). Version numbers quoted (v2.1.xxx) are the docs' own. Anything not confirmed in a
primary source is marked UNVERIFIED. Items marked "Kit recommendation" are our design choices,
not Anthropic statements.

## Key takeaways for the kit

1. CLAUDE.md is context, not enforced config. Anything that must always happen (format, block a
   file, check before finishing) goes in a hook or a `permissions.deny` rule, not in CLAUDE.md.
2. Project CLAUDE.md lives at `./CLAUDE.md` or `./.claude/CLAUDE.md`. Keep each file under 200
   lines (official target). Imports (`@path`) organize but do NOT reduce context cost.
3. Put in CLAUDE.md only what Claude cannot learn from the repo: exact check commands, misleading
   spots, decisions made outside the repo, anything corrected twice. Cut directory layouts,
   dependency lists and architecture overviews (`/doctor` proposes such cuts).
4. Do not use IMPORTANT / ALL CAPS / "CRITICAL: You MUST". Current models follow plainly worded
   lines; heavy emphasis makes Claude over-apply rules. Explain the reason behind a rule instead.
5. Area-specific rules go in `.claude/rules/*.md` with `paths:` frontmatter (the ONLY field read).
   They load when Claude reads/edits a matching file. Rules without `paths` load every session.
6. Multi-step procedures go in skills: `.claude/skills/<name>/SKILL.md`. Only name+description sit
   in context; the body loads on use. SKILL.md body under 500 lines; details in reference files
   linked directly from SKILL.md (one level deep).
7. Skill `description` decides triggering: third person, what it does + when to use it, key trigger
   words first. Listing truncates description+`when_to_use` at 1,536 chars; the API spec caps
   `description` at 1,024 chars, so stay under 1,024.
8. Skill `name`: lowercase letters, digits, hyphens, max 64 chars, must not contain "claude" or
   "anthropic". Defaults to the folder name.
9. Side-effect workflows (publish, delete, spend Robux) get `disable-model-invocation: true` so
   only the user's `/name` starts them. Background-knowledge skills can use `user-invocable: false`.
10. Skill bodies are not re-read on later turns; write them as standing instructions. After
    compaction only the first 5,000 tokens of each recent skill are re-attached (25,000 total).
11. Subagents: `.claude/agents/<name>.md`, required `name` + `description`. Useful fields: `tools`,
    `disallowedTools`, `model` (sonnet/opus/haiku/fable/full ID/inherit), `effort`
    (low..max), `permissionMode`, `maxTurns`, `skills`, `memory`, `isolation: worktree`,
    `background`, `hooks`, `mcpServers`, `omitClaudeMd`. Field names are exact; unknown fields are
    silently ignored.
12. Subagents start fresh: they get CLAUDE.md (except built-in Explore/Plan/web-fetch) but NOT the
    main conversation, NOT the main auto memory, NOT already-invoked skills. Briefs must be
    self-contained. Forks are the exception (they inherit the whole conversation).
13. Defaults: subagents spawned from the main conversation run in the background; at least 20 can
    run at once (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`); nesting up to 3 layers
    (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`). The tool is named `Agent` (`Task` is an alias).
14. Current models already delegate eagerly; Anthropic warns about subagent overuse. Tell the
    orchestrator when to delegate (parallel, isolated, independent) and when to work directly.
15. Keep combined custom-agent descriptions small: startup warning above 15,000 tokens. Write each
    description to single out one agent; add "use proactively" to encourage auto-delegation.
16. Give read-only roles (reviewer, researcher) `tools: Read, Grep, Glob` - enforced by Claude
    Code, unlike a prompt request. Use `model: haiku` for simple jobs to save usage.
17. Hooks live under `"hooks"` in `.claude/settings.json`: event -> matcher group -> `hooks` array
    of handlers (`type: command|http|mcp_tool|prompt|agent`). Exit 0 = ok, exit 2 = block (stderr
    goes to Claude), other = non-blocking error.
18. On Windows, command hooks run in Git Bash by default (PowerShell if Git Bash is missing); set
    `"shell": "powershell"` per hook for PowerShell scripts. Don't assume `jq` exists on Windows.
19. Useful hooks for the kit: `PostToolUse` matcher `Edit|Write` to format/lint the edited file;
    `SessionStart` (stdout becomes context) to inject a status/progress summary, incl. matcher
    `compact` to re-inject after compaction; `Stop` with exit 2 to refuse "done" until a check
    passes.
20. Auto memory is on by default, stored machine-locally in `~/.claude/projects/<project>/memory/`
    (first 200 lines / 25KB of `MEMORY.md` loaded). It is NOT in the repo and NOT shared across
    machines. "Remember X" requests go to auto memory by default.
21. Kit recommendation: keep the owner's preferences in an in-repo file (e.g.
    `docs/owner-preferences.md`) imported by CLAUDE.md with `@docs/owner-preferences.md`, and tell
    Claude in CLAUDE.md to record new preferences there (not only in auto memory). Keep it short:
    imports load in full every session.
22. Permissions: rules are `Tool` or `Tool(specifier)`; evaluated deny -> ask -> allow, first match
    wins. Lists merge across settings files. `allow` rules in a committed `.claude/settings.json`
    apply only after the user trusts the folder; `deny`/`ask` apply immediately.
23. Safe prompt reduction for a non-technical user: allow the project's own read/check commands
    (e.g. `Bash(rojo build *)`), keep `git push`, deletions and network tools under `ask`/`deny`,
    deny reads of secrets (`Read(./.env)`). `defaultMode` `auto`/`bypassPermissions` cannot be set
    from project settings; new terminal/VS Code sessions already start in auto mode.
24. Give Claude a pass/fail check it can run (build, test, lint). Ask for evidence (the command and
    its output), not "all tests pass".
25. For long multi-session work, Anthropic recommends progress files (freeform notes + structured
    JSON status) and git as the state record, so a fresh session can resume from the filesystem.

## 1. CLAUDE.md and `.claude/rules/`

### Locations and load order (broadest first; all are concatenated, none override)

| Scope | Location |
|---|---|
| Managed policy | Windows `C:\Program Files\ClaudeCode\CLAUDE.md`; macOS `/Library/Application Support/ClaudeCode/CLAUDE.md`; Linux `/etc/claude-code/CLAUDE.md` |
| User | `~/.claude/CLAUDE.md` (Windows: `%USERPROFILE%\.claude\CLAUDE.md`) |
| Project (shared, commit it) | `./CLAUDE.md` or `./.claude/CLAUDE.md` |
| Local (personal, gitignore it) | `./CLAUDE.local.md` |

- Files in the working directory and every parent (except filesystem root) load at launch, highest
  directory first, so the closest file is read last. In each directory `CLAUDE.local.md` comes
  after `CLAUDE.md`.
- `CLAUDE.md` files in subdirectories load on demand, when Claude reads/writes/edits a file there.
  On-demand files have a per-file limit (40,000 chars on a 200K window); beyond it Claude only gets
  the start of the file.
- CLAUDE.md is delivered as a user message after the system prompt. The project-root CLAUDE.md is
  re-read from disk after `/compact`; nested ones and path rules reload on demand.
- Block-level HTML comments (`<!-- note -->`) are stripped before injection: free maintainer notes.
- `AGENTS.md` is read only if no CLAUDE.md / CLAUDE.local.md exists on the path (v2.1.277+). To
  share one file, put `@AGENTS.md` at the top of CLAUDE.md (avoid symlinks on Windows).
- Verify loading with `/context all` (list under "Memory files") or `/memory`. `/init` generates a
  starter file. `/doctor prompt-audit` (v2.1.283+) flags outdated/contradictory instructions.

### Imports

```text
See @README.md for the overview.
# Owner preferences
- @docs/owner-preferences.md
- API conventions @Design\ Docs/api-conventions.md
```

- Relative paths resolve from the importing file. Max recursion depth: four hops.
- Spaces need a backslash; quoted paths are not imported. Imports inside backticks/code blocks
  are ignored (write `` `@README.md` `` to mention a path without importing it).
- Imports resolving outside the working directory trigger a one-time approval dialog.

### Content guidance (official)

- Concrete and verifiable: "Use 2-space indentation" not "Format code properly"; "Run `npm test`
  before committing" not "Test your changes".
- Markdown headers + bullets; remove contradictions (Claude may pick either one arbitrarily).
- Include: how to confirm work (exact test/typecheck/lint commands, single-test command); places
  where the code misleads; decisions not in the repo; anything corrected twice.
- Leave out: what Claude can derive from code (layouts, dependency lists, architecture overviews),
  multi-step procedures (-> skills), area-specific rules (-> path rules), hard rules (-> hooks).
- Official short example:

```markdown
# Commands
- Install: pnpm install
- Run one test file: pnpm vitest run path/to/file.test.ts
# Conventions
- Use the error helpers in src/lib/errors.ts, never throw raw strings
# Gotchas
- Integration tests need DATABASE_URL set, see .env.example
```

### `.claude/rules/*.md`

- All `.md` files under `.claude/rules/` are discovered recursively (subfolders allowed). User
  rules in `~/.claude/rules/` load before project rules.
- No frontmatter: loads at launch with the same priority as `.claude/CLAUDE.md`.
- With `paths`: loads only when Claude uses Read/Write/Edit (or a single-file `cat`/`head`) on a
  matching file. `paths` is the only field read; others are silently ignored. Accepts a YAML list
  or comma-separated string. Bad YAML -> frontmatter ignored, rule loads unconditionally.

```markdown
---
paths:
  - "src/**/*.{lua,luau}"
  - "tests/**/*.spec.luau"
---
# Luau code rules
- Server-only logic lives in src/server/; never trust values sent by the client.
```

Glob notes: `**/*.ts` any depth; `*.md` any depth; `/*.md` only base dir; patterns are relative to
the folder containing `.claude`. Brace expansion budget: 1,000 expanded patterns per rule.

## 2. Skills (`.claude/skills/<name>/SKILL.md`)

Locations: personal `~/.claude/skills/<name>/SKILL.md`; project `.claude/skills/<name>/SKILL.md`;
nested `<subdir>/.claude/skills/...`; plugin `<plugin>/skills/...` (namespaced `/plugin:skill`).
Name conflicts: enterprise > personal > project. Legacy `.claude/commands/<name>.md` still works
(same frontmatter except `name`, `paths`); a skill wins over a same-named command. Skills
live-reload; `/reload-skills` if a new one doesn't appear.

### Frontmatter (Claude Code; all optional, `description` strongly recommended)

| Field | Meaning |
|---|---|
| `name` | Slash command name; defaults to folder name. Lowercase, digits, hyphens, max 64; no "claude"/"anthropic" |
| `description` | What it does + when to use. Front-load the key use case. Max 1,024 chars (API spec) |
| `when_to_use` | Extra trigger phrases/example requests (counted with description in the 1,536-char listing cap) |
| `argument-hint` | Autocomplete hint, e.g. `[feature-name]` |
| `arguments` | Named positional args for `$name` substitution |
| `disable-model-invocation` | `true` = only the user can invoke (description not in context) |
| `user-invocable` | `false` = hidden from `/` menu, Claude can still load it |
| `allowed-tools` | Tools usable without prompting while active; space/comma string or YAML list |
| `disallowed-tools` | Tools removed while active |
| `model` / `effort` | Model / effort for the turn |
| `context` | `fork` = run the skill in a subagent (gets only the skill content, no history) |
| `agent` | Subagent type for `context: fork`, e.g. `Explore` |
| `background` | With `context: fork`, `false` waits for the result |
| `hooks` | Hooks scoped to the skill |
| `paths` | Globs that activate the skill (same format as rules) |
| `shell` | `bash` or `powershell` for `` !`cmd` `` injections |

Substitutions: `$ARGUMENTS`, `$ARGUMENTS[N]` / `$N` (0-based), `$name`, `${CLAUDE_SKILL_DIR}`,
`${CLAUDE_PROJECT_DIR}`, `${CLAUDE_SESSION_ID}`, `${CLAUDE_EFFORT}`. `` !`command` `` runs a
command before Claude sees the skill and inlines its output.

```markdown
---
name: building-features
description: Plans, builds and verifies one new game feature end to end. Use when the owner asks
  for a new mechanic, item, map area, UI screen or game system.
argument-hint: [feature description]
---
# Building a feature
Copy this checklist and track progress:
- [ ] 1. Restate the request in plain words; check docs/owner-preferences.md
- [ ] 2. Write the plan to docs/plans/<feature>.md
...
Details: see [reference/verification.md](reference/verification.md)
```

```yaml
# side-effect skill: only the user starts it
name: publish-game
description: Publishes the current build to Roblox. Use only when the owner types /publish-game.
disable-model-invocation: true
allowed-tools: Bash(rojo build *) Bash(git status *)
```

Permission control: `Skill(name)` exact, `Skill(name *)` prefix with any args (deny to block).

### Lifecycle and size

- Only name+description are in context at startup; invoked body enters as one message and stays.
- Not re-read on later turns -> write standing instructions, not one-time steps ("State what to do
  rather than narrating how or why" - Claude Code skills page).
- After auto-compaction, the most recent invocation of each skill is re-attached: first 5,000
  tokens each, 25,000 tokens combined (most recent first).
- SKILL.md body under 500 lines; reference files load only when read; scripts run without being
  loaded (only output costs tokens).

### Authoring best practices (platform.claude.com "Skill authoring best practices")

- "Concise is key": assume Claude is already very smart; only add what it lacks.
- Descriptions in third person ("Processes Excel files..."), never "I can help" / "You can use".
  Include key terms and triggers. Vague ones ("Helps with documents") fail.
- Naming: gerund form preferred (`processing-pdfs`); avoid `helper`, `utils`, `tools`.
- Match freedom to fragility: high freedom (heuristics) for open tasks; exact scripts with "Run
  exactly this" for fragile ones.
- Progressive disclosure: SKILL.md as table of contents; references ONE level deep (nested
  references get partially read with `head`); reference files >100 lines get a table of contents.
- Workflows: numbered steps plus a copyable checklist; feedback loops (validate -> fix -> repeat).
- Give one default, not many options; consistent terminology; no time-sensitive statements.
- Forward slashes in paths, even on Windows. Say whether to run a script or read it.
- Scripts handle errors themselves; no unexplained constants; list required packages.
- Build evaluations first: 3 scenarios, baseline without the skill, minimal instructions,
  iterate. Test with every model you will use (Haiku needs more detail than Opus).
- Develop with "Claude A" (writes/refines) and test with a fresh "Claude B"; observe what it
  reads, misses or ignores.

## 3. Subagents (`.claude/agents/<name>.md`)

Scope priority: managed > `--agents` CLI JSON > `.claude/agents/` (project) > `~/.claude/agents/`
> plugin `agents/`. Built-ins: Explore, Plan, general-purpose, claude, statusline-setup,
claude-code-guide, web-fetch. Disable one with `"deny": ["Agent(Explore)"]`.

### Frontmatter (camelCase, exact; only `name` and `description` required)

| Field | Values / meaning |
|---|---|
| `name` | Unique id, up to 256 chars, no `:` |
| `description` | When Claude should delegate; keep short; "use proactively" encourages auto-delegation |
| `tools` | Allowlist, e.g. `Read, Grep, Glob, Bash`. Omitted = inherits all subagent tools. `Agent(worker, researcher)` limits which agents it can spawn |
| `disallowedTools` | Denylist, e.g. `Write, Edit` or `mcp__github` |
| `model` | `sonnet`, `opus`, `haiku`, `fable`, full model ID, or `inherit` |
| `effort` | `low`, `medium`, `high`, `xhigh`, `max` |
| `permissionMode` | `default`, `acceptEdits`, `auto`, `dontAsk`, `bypassPermissions`, `plan` |
| `maxTurns` | Turn cap; returns partial output when hit |
| `skills` | Skills preloaded in full at startup (first 32 names); others still usable via Skill tool |
| `mcpServers` | MCP servers for this agent (inline or by name) |
| `hooks` | Hooks active while the agent runs |
| `memory` | `user` (`~/.claude/agent-memory/<agent>/`), `project` (`.claude/agent-memory/<agent>/`, committable), `local` (`.claude/agent-memory-local/<agent>/`) |
| `isolation` | `worktree` = temporary git worktree |
| `background` | `true` = always background |
| `omitClaudeMd` | `true` = skip CLAUDE.md at startup |
| `initialPrompt` | First user turn when run as the session agent via `claude --agent <name>` |

```markdown
---
name: luau-reviewer
description: Reviews changed Luau code for bugs, exploits and rule violations. Use proactively
  after any feature is built, before reporting it done.
tools: Read, Grep, Glob
model: sonnet
effort: high
memory: project
---
You review code you did not write. Report only problems that affect correctness or security,
with file and line. Skip style. Check your memory for patterns seen before, and save new ones.
```

Model resolution: per-call `model` param > agent `model` field > `CLAUDE_CODE_SUBAGENT_MODEL` >
parent's model. With `memory`, the agent's prompt includes the first 200 lines/25KB of its own
`MEMORY.md`, and Read/Write/Edit are added to its tools.

### Startup context, running, limits

- Non-fork subagent gets: its system prompt, the task message, CLAUDE.md hierarchy (built-in
  Explore/Plan/web-fetch skip it), git status, preloaded skills, sibling roster. It does NOT get
  conversation history, files already read, invoked skills, main auto memory, or output style.
- Fork (`/subtask <task>`, or Claude's own choice while fork mode is on - default since v2.1.302):
  inherits system prompt, tools, model and full history; only its final result returns; reuses
  the prompt cache so it is cheaper than a fresh agent for context-heavy tasks; cannot fork again.
- Spawned subagents start in the background by default (except web-fetch). In interactive
  sessions Claude cannot wait for one while fork mode is on; set env `CLAUDE_CODE_FORK_SUBAGENT=0`
  to allow waiting. Background agents' permission prompts surface in the main session.
- Nesting: up to 3 layers below main (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`, `1` = off). Keep a
  reviewer from spawning by omitting `Agent` from `tools`.
- Concurrency: at least 20 at once (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`, v2.1.217+); at the
  limit spawning fails with "Concurrent subagent limit reached".
- Each invocation is a new instance; ask Claude to resume a previous one to keep its history.
- Subagents count toward the same usage limits; a fresh agent must re-gather context, so it can be
  slower than doing the work directly.

### Orchestrator/worker guidance (official)

- Best practices list: design focused subagents; write descriptions that single out one agent;
  limit tool access; check agents into version control.
- Use subagents for verbose self-contained work returning a summary, enforced tool limits,
  parallel work, independent review (a fresh reviewer helps because it hasn't seen the reasoning;
  delegating the same task does not make the answer better). Use the main conversation for
  back-and-forth, shared multi-phase context, and quick targeted changes.
- Anthropic's sample damping prompt for overuse: "Use subagents when tasks can run in parallel,
  require isolated context, or involve independent workstreams that don't need to share state. For
  simple tasks, sequential operations, single-file edits, or tasks where you need to maintain
  context across steps, work directly rather than delegating."
- Reviewer prompt tip from the best-practices page: ask to "report gaps that affect correctness
  and skip style" - a reviewer told to find problems always finds something.

## 4. Hooks (settings.json)

Locations: `~/.claude/settings.json` (all projects), `.claude/settings.json` (project, commit),
`.claude/settings.local.json` (personal), managed policy, plugin `hooks/hooks.json`, skill or agent
frontmatter. Browse with `/hooks`. Kill switch: `"disableAllHooks": true`. Edits are picked up
live. Project hooks need workspace trust (UNVERIFIED wording; docs say `autoMemoryDirectory`
follows "the same workspace trust rule as hooks in settings files").

### Events (most useful; the reference lists ~34)

`SessionStart`, `UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `PostToolUseFailure`,
`Notification`, `SubagentStart`, `SubagentStop`, `Stop`, `InstructionsLoaded`, `FileChanged`,
`PreCompact`, `PostCompact`, `SessionEnd`; others: `Setup`, `PermissionRequest`, `ConfigChange`,
`WorktreeCreate`, `TaskCompleted`, model-switch and MCP elicitation events.

### Shape and handler fields

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          { "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/format.sh", "timeout": 60 }
        ]
      }
    ]
  }
}
```

- `type`: `command`, `http`, `mcp_tool`, `prompt`, `agent` (agent hooks experimental).
- `timeout` seconds (defaults 600 command/http/mcp_tool, 30 prompt, 60 agent). `async: true` runs
  in background; `asyncRewake: true` wakes Claude on exit 2. `onFailure: "block"` makes failure
  block. `args: []` exec form. `if`: one permission rule like `"Edit(*.luau)"` or `"Bash(git *)"`
  (tool events only).
- Matcher: plain names/`|`/`,` lists = exact match on `tool_name`; any other character = unanchored
  JS regex. MCP tools: `mcp__<server>__<tool>`. SessionStart matchers: `startup`, `resume`,
  `clear`, `compact`, `fork`.
- Input: JSON on stdin with `session_id`, `transcript_path`, `cwd`, `permission_mode`,
  `hook_event_name`, plus `tool_name`, `tool_input` (e.g. `tool_input.file_path` for Edit/Write,
  `tool_input.command` for Bash), `tool_use_id`. `${CLAUDE_PROJECT_DIR}` = project root.
- Exit codes: 0 = proceed (JSON on stdout applied; for `SessionStart`/`UserPromptSubmit` plain
  stdout is added to Claude's context); 2 = block, stderr fed to Claude (`PreToolUse` blocks the
  call; `PostToolUse` shows it to Claude; `Stop` sends Claude back to work; `SessionStart` cannot
  block); other = non-blocking error. Exit 0 from PreToolUse does NOT approve the tool.
- Structured output example: `{"hookSpecificOutput": {"hookEventName": "SessionStart",
  "additionalContext": "..."}}`. `PostToolUse`/`Stop` block with top-level `"decision": "block"`.

### Examples

Format on edit (official, Prettier, needs `jq` and bash):
```json
{ "matcher": "Edit|Write", "hooks": [{ "type": "command",
  "command": "f=$(jq -r '.tool_input.file_path') && npx prettier --write --ignore-unknown \"$f\"" }] }
```
For Luau the equivalent would call StyLua (`stylua "$f"`) - tool choice is UNVERIFIED here (see
the Roblox tooling research).

Re-inject context after compaction (official):
```json
{ "hooks": { "SessionStart": [ { "matcher": "compact", "hooks": [
  { "type": "command", "command": "echo 'Reminder: use Bun, not npm. Current sprint: auth refactor.'" } ] } ] } }
```
Kit idea: no matcher (all sources) and a command that prints `docs/progress.md` head and
`git log --oneline -5`. Official note: for static context on every start, prefer CLAUDE.md.

Refuse to finish until a check passes (official Stop hook):
```json
{ "hooks": { "Stop": [ { "hooks": [
  { "type": "command", "command": "pnpm tsc --noEmit 1>&2 || exit 2" } ] } ] } }
```
A Stop hook should check `stop_hook_active` in its input to avoid endless loops; Claude Code also
has a block limit.

Block edits to protected files: PreToolUse script reads `tool_input.file_path`, exits 2 with a
stderr message when it matches; pair with `permissions.deny` `Edit(/.env)` since Bash can still
write files.

### Windows specifics

- `"shell"` per hook: `"bash"` = Git Bash on Windows (default), `"powershell"` = PowerShell.
  Without Git Bash the default is PowerShell; a failed hook can block with "blocking because Git
  Bash wasn't found".
- Official PowerShell script hook:
```json
{ "type": "command", "command": "powershell.exe",
  "args": ["-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
           "${CLAUDE_PROJECT_DIR}/.claude/hooks/block-rm.ps1"] }
```
- Exec form on Windows needs a real `.exe`; `node_modules/.bin` `.cmd` shims cannot be spawned
  without a shell. `jq` is usually absent on Windows: parse stdin with PowerShell
  (`$in = [Console]::In.ReadToEnd() | ConvertFrom-Json`) or Node. (PowerShell snippet is ours.)
- The hooks guide also has an official Windows `Notification` hook (a PowerShell MessageBox).

## 5. Memory

- Auto memory: on by default locally. Claude writes notes typed `user`, `feedback`, `project`,
  `reference` to `~/.claude/projects/<project>/memory/` (one per git repo, shared across
  worktrees, machine-local, not cleaned up). `MEMORY.md` is the index: first 200 lines or 25KB
  load each session; topic files are read on demand. Claude skips what is derivable from code or
  already in CLAUDE.md.
- Toggle in `/memory` (saves `autoMemoryEnabled` in user settings); per project
  `{"autoMemoryEnabled": false}`; env `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`; relocate with
  `autoMemoryDirectory` (absolute or `~/` path).
- "Remember X" -> auto memory. "Add this to CLAUDE.md" -> CLAUDE.md. `/memory` lists and opens all
  memory files.
- Subagents do not see the main auto memory; give them `memory: project` for their own.
- Personal per-project notes: `CLAUDE.local.md` (gitignored; exists only in one worktree). To share
  across worktrees, import a home-dir file, e.g. `@~/.claude/my-project-instructions.md`.
- Kit recommendation for owner preferences (in-repo, survives machine changes):
  - `docs/owner-preferences.md` (short, bullets, dated, plain language), imported from CLAUDE.md.
  - CLAUDE.md line: "When the owner states a preference or corrects you, add it to
    docs/owner-preferences.md (one dated bullet, why included) and tell him in one line."
  - Optional `project`-scope memory for reviewer agents; a `docs/decisions.md` log; progress files
    for resuming. Anthropic's long-horizon guidance: freeform `progress.txt`-style notes,
    structured JSON for status, git as checkpoint log, and a fresh session that starts by reading
    them.

## 6. settings.json permissions

Files and precedence (high -> low): managed > `--settings` CLI > `.claude/settings.local.json` >
`.claude/settings.json` > `~/.claude/settings.json`. Lists such as `permissions.allow` merge.
Strict JSON (no comments, no trailing commas). Add `"$schema":
"https://json.schemastore.org/claude-code-settings.json"`. Check with `/status`, `claude doctor`.

- Syntax: `Bash` (all), `Bash(npm run build)` (exact), `Bash(npm run *)` (wildcard; put `*` after
  the subcommand), `Read(./.env)`, `Edit(/src/**)`, `WebFetch(domain:create.roblox.com)`,
  `PowerShell(Get-ChildItem *)` (aliases like `ls`/`dir` canonicalized), `Skill(name)`,
  `Agent(Explore)`, `mcp__server` (no parentheses for MCP in settings).
- Paths (gitignore syntax): `//abs/path` filesystem root, `~/` home, `/x` relative to the settings
  file's project root, `./x` or `x` relative. Windows paths normalized: `//c/**/.env`.
- Order: deny, then ask, then allow; first match wins regardless of specificity.
- Compound commands: every part (`&&`, `||`, `;`, `|`) must be allowed; deny/ask match any part.
  Bash rules are not a security boundary (`sh -c`, full paths bypass); use sandboxing or hooks for
  hard limits. Read deny rules also block Edit/Write to the same path. `.claudeignore` has no
  effect.
- Modes: `default` (Manual), `acceptEdits`, `plan`, `auto` (classifier reviews actions),
  `dontAsk` (auto-deny anything not pre-allowed), `bypassPermissions` (containers/VMs only).
  `permissions.defaultMode`; `auto` and `bypassPermissions` ignored in project/local settings.
  Interactive terminal and VS Code sessions start in auto mode by default (best-practices page).
- Trust: committed `permissions.allow`, `additionalDirectories` and most `env` wait until the user
  trusts the folder; `deny`/`ask` apply immediately. Untracked `settings.local.json` allow rules
  skip the trust step.
- `/fewer-permission-prompts` scans transcripts and adds read-only allow rules to
  `.claude/settings.json`.

Example for the kit (commands are placeholders until the Roblox toolchain is fixed):
```json
{
  "$schema": "https://json.schemastore.org/claude-code-settings.json",
  "permissions": {
    "allow": [
      "Bash(rojo build *)", "Bash(stylua *)", "Bash(selene *)",
      "Bash(git status *)", "Bash(git diff *)", "Bash(git log *)", "Bash(git add *)", "Bash(git commit *)",
      "WebFetch(domain:create.roblox.com)", "WebFetch(domain:devforum.roblox.com)"
    ],
    "ask": ["Bash(git push *)", "Bash(rm *)", "PowerShell(Remove-Item *)"],
    "deny": ["Read(./.env)", "Read(./.env.*)", "Read(./secrets/**)", "Bash(curl *)", "Bash(git push --force *)"]
  }
}
```

## 7. Writing instructions for current Claude models

From platform.claude.com "Prompting best practices" (covers Fable 5.x, Mythos 5.x, Opus 4.6-5.5,
Sonnet 4.6-5.5, Haiku 4.5/5.5) and the Claude Code best-practices page:

- Be clear and direct; treat Claude as "a brilliant but new employee who lacks context". Test:
  would a colleague with minimal context follow it?
- Explain why. Official example: instead of "NEVER use ellipses", say the output is read by a
  text-to-speech engine that cannot pronounce them. "Claude can generalize from the explanation."
- Avoid aggressive emphasis: replace "CRITICAL: You MUST use this tool when..." with "Use this tool
  when...". Over-prompting ("If in doubt, use X") causes overtriggering. Claude Code docs: adding
  IMPORTANT/ALL CAPS "mostly makes Claude over-apply the rule"; shorten the file or use a hook.
- Say what to do, not what not to do ("write flowing prose paragraphs" vs "no markdown"). Match the
  prompt's style to the desired output.
- Examples steer best: 3-5 relevant, diverse examples in `<example>` tags. XML tags separate
  instructions/context/input.
- Numbered steps when order or completeness matters.
- "be ambitious" helps when you want the fuller version; Claude otherwise builds the smallest thing
  that satisfies the request. Conversely, give an anti-overengineering line if it adds unrequested
  files/abstractions.
- Autonomy and safety sample: take local reversible actions freely; ask before hard-to-reverse,
  shared, or destructive actions (deleting, force-push, posting externally).
- "Interview me until you could write the spec, then write it to SPEC.md" for vague requests;
  then build in a fresh session from the spec.
- `/clear` between unrelated tasks; after two failed corrections, `/clear` and re-prompt.
- Model-specific pages exist (e.g. "Prompting Claude Opus 5.5", "Opus 5" has a subagent-damping
  prompt); default model in Claude Code is Opus 5.5 at medium effort on most plans.

## Sources

- https://code.claude.com/docs/en/memory (CLAUDE.md, imports, rules, auto memory)
- https://code.claude.com/docs/en/skills (skills frontmatter, lifecycle)
- https://code.claude.com/docs/en/sub-agents (subagent fields, forks, limits)
- https://code.claude.com/docs/en/hooks (hooks reference)
- https://code.claude.com/docs/en/hooks-guide (hook examples, Windows notification)
- https://code.claude.com/docs/en/permissions (rule syntax, modes)
- https://code.claude.com/docs/en/settings (files, precedence, trust)
- https://code.claude.com/docs/en/best-practices (CLAUDE.md content, Stop hook, emphasis)
- https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
- https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
- Not fetched, referenced only: https://code.claude.com/docs/en/settings-reference,
  https://code.claude.com/docs/en/permission-modes,
  https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5
