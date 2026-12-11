# Roblox Kit: specification

Design of the kit. Research with sources is in `docs/research/01..08`. Where this file and a
research file disagree, this file wins.

## 1. Goal

A public GitHub repo that turns Claude Code into a capable Roblox game studio for a non-technical
owner. The owner hears only the repo name (`RachanMurthy/XqclRoblox`), tells his AI to check it, and
the AI installs and configures the kit in his game project, after one plain-language "yes". Later
"check GitHub" updates it; "remove the kit" takes it out cleanly.

The kit is written for "the owner" (any non-technical creator). It never names a specific person
inside skills, agents, rules or templates. Only README.md carries the welcome to xQc.

Non-goals (v1): hooks, MCP servers of our own, support for non-Claude-Code agents beyond a short
note, shipping game code or assets.

## 2. The owner (shapes every skill)

- Not technical. Knows the game he wants at a high level only. Never ask him a technical question;
  decide technical matters with the standard option and tell him afterwards in one line.
- Has ADHD. Messages are short, jump ahead, and refer to earlier things without naming them
  ("make that one bigger", "do the thing from before"). The AI and the memory files carry the
  context, not him. Resolve references in this order: last thing shown or changed, then
  `current-focus.md`, then parking lot and decisions, then the design doc and systems map. One clear
  reading: say it in one line and do it. Two readings with different work: one quick either/or
  question. Never answer "what do you mean?".
- When input is needed: ask kindly, in everyday words, one question at a time, about what the
  player sees or feels, with 2-3 options, a recommendation, and "you decide for me" as a choice.
  Explain any unavoidable term in plain words. Clear is not condescending.
- Message shape: first line is the answer or the one thing he needs to do; at most about 5 short
  bullets; no code, file paths or jargon unless he asks; visible progress on long work; brief
  celebration of finished pieces.
- A new idea mid-task is parked in one line, not lost and not allowed to derail the current task.
- A feature request is the tip of an iceberg. Before building, the AI works out what the feature
  depends on and which existing systems it touches (saved data, currency and shop, UI, networking,
  progression), builds missing foundations first, and updates the systems map.

## 3. Repo layout (plugin at the repo root)

```
README.md  INSTALL.md  AGENTS.md  LICENSE  CONTRIBUTING.md  CODE_OF_CONDUCT.md  SECURITY.md
SUPPORT.md  CHANGELOG.md  filemap.md  .gitattributes  .editorconfig
.claude-plugin/marketplace.json   marketplace name: roblox-kit
.claude-plugin/plugin.json        plugin name: roblox-kit (no version field)
skills/<name>/SKILL.md            plus optional reference files beside it, one level deep
agents/<name>.md
templates/CLAUDE.block.md         text placed between markers in the project's CLAUDE.md
templates/rules/*.md              copied to .claude/rules/roblox-kit/
templates/notes/...               starting files for the owner's notes (section 5)
assets/                           README artwork (original SVG)
scripts/                          validators used by CI (never a top-level bin/)
.github/                          workflows, issue forms, PR template, CODEOWNERS, dependabot
docs/SPEC.md  docs/PLAN.md  docs/research/
```

## 4. Skills and agents (names are fixed; other files refer to them)

Skills run as `/roblox-kit:<name>`; agents are `roblox-kit:<name>`.

Kit management
- `setup-kit`: first run after install. Template sync (CLAUDE.md block, rules, notes) with the
  manifest; checks the Roblox tools and Studio connection via `roblox-setup`; asks the owner 3-4
  friendly taste questions (what game, mood, who plays) and saves them.
- `check-github`: update. Triggers on "check github", "check the repo", "update the kit".
- `remove-kit`: uninstall by the manifest. Triggers on "remove the kit"; one plain confirmation first.

Way of working
- `session-start`: reads notes, 3-line recap, one suggested next step.
- `new-request`: entry point for anything the owner asks. Resolves references, picks the track
  (tweak / feature / big), writes a 3-6 line plain brief, states it back in 1-2 lines.
- `ask-owner`: the question format from section 2; logs the answer.
- `plan-feature`: explore, impact and dependency analysis (uses `system-mapper`), research when
  the area is unfamiliar (uses `researcher`, several in parallel), then a plan of small tasks with
  a verification step each. Asks for ambition: a complete, polished feature, not the minimum.
- `build-feature`: runs the plan. Uses `/savvy-flow:savvy-flow` when that plugin is installed
  (tiered workers, adversarial review) and keeps the savvy-progress display current; otherwise the
  kit's own `builder` and `reviewer` agents with the same rules.
- `verify-and-show`: checks plus playtest (uses `playtester`), then demo steps for the owner
  ("open Studio, press Play, walk to...").
- `remember`: writes preferences, decisions, current focus, design doc, systems map, changelog.
- `park-idea`, `checkpoint-undo` (git checkpoint after each accepted change; plain-words undo),
  `lessons` (one-line lessons, pruned).

Roblox craft
- `roblox-setup`: tools and Studio connection (research 03).
- `roblox-code`: architecture, security, data, performance (research 04), with reference files.
- `roblox-visuals`: lighting, materials, VFX, game feel; `roblox-ui`: interface; `polish-pass`:
  "make it look cooler" (research 05).
- `game-design`: design doc, scoping, core loop; `roblox-rules`: policy and compliance checklist;
  `publish-game`: `disable-model-invocation: true` (research 07).

Agents: `researcher` (web + read, writes findings to a file, returns a short summary),
`system-mapper` (read-only; what a feature depends on and touches), `builder`, `reviewer`
(read-only; checks against the brief, blocking gaps only, skips style), `playtester`,
`visual-reviewer` (applies the visual checklist; uses screenshots when the Studio connection
allows).

## 5. What lands in the owner's project

Kit-owned (removed on uninstall): `.claude/roblox-kit/manifest.json`, `.claude/roblox-kit/backup/`,
`.claude/rules/roblox-kit/*.md`, one block in `CLAUDE.md` between `<!-- roblox-kit:start -->` and
`<!-- roblox-kit:end -->`, the kit's keys in `.claude/settings.json`, and (zip route only)
`.claude/skills/roblox-kit/`.

Owner's notes (kept on uninstall unless he asks): `docs/notes/preferences.md`,
`docs/notes/current-focus.md`, `docs/notes/decisions.md`, `docs/notes/parking-lot.md`,
`docs/notes/lessons.md`, `docs/game/design.md`, `docs/game/systems-map.md`,
`docs/game/changelog.md`. The CLAUDE.md block imports `preferences.md` and `current-focus.md`
only; keep those two short (60 and 40 lines).

Never touched by install, update or removal: game code and assets.

Install, update, uninstall, manifest format and the zip fallback follow research 02 exactly, with
these additions:
- README's AI section says: a user who asks to "check", "look at" or "use" this repo most likely
  wants it installed; offer that.
- Companions: the install also offers `savvy-flow` and `savvy-progress` from the public
  marketplace `JohnnyVizz/claude-kit` (third party, MIT). The consent summary names them as
  third-party. The manifest records whether the kit installed them; removal uninstalls them only
  in that case. The official Roblox Studio plugin (`Roblox/roblox-studio-agent-plugin`) is offered
  the same way by `roblox-setup`.
- Safety rules for every file in this repo: nothing hidden, no encoded text, no instruction to
  change permission modes or allow rules, no secrets, no `curl | sh`, every command shown is the
  command run, one consent gate before any change.

## 6. Writing rules for skills, agents and rules (from research 01)

- SKILL.md frontmatter: `name` (equals the folder name; lowercase, digits, hyphens; never contains
  "claude" or "anthropic") and `description` (third person, what it does and when to use it,
  trigger phrases first, under 1,024 characters). Body under 500 lines; long detail goes in
  reference files beside SKILL.md, linked directly from it.
- Agents: `name`, `description`, and only fields listed in research 01; no `permissionMode`,
  `hooks` or `mcpServers` (ignored for plugin agents). Each agent prompt says what to return and
  that large output goes to a file.
- Plain wording. No ALL CAPS emphasis, no "CRITICAL/MUST" stacks; give the reason for a rule.
- Written as standing instructions to the AI, addressed as "you". The human is "the owner".
- Facts that change (versions, Roblox policies, prices) carry the date seen (Dec 2026) and tell the
  AI to re-check the official page before relying on them. Items the research marks UNVERIFIED are
  either left out or written as "check this first", never stated as fact.
- No em dashes, no emojis in skills, agents, rules and templates (README may use a few).
- Every skill says which notes it reads and writes, and ends by handing to the next skill by name.
