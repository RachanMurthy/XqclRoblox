---
name: setup-kit
description: First-run setup of the Roblox Kit in the owner's game project. Use when the owner says "set up the kit", "finish installing the kit" or types /roblox-kit:setup-kit, right after the kit was installed, or when kit files are missing (no .claude/roblox-kit/manifest.json, no roblox-kit block in CLAUDE.md, no .claude/rules/roblox-kit/). Syncs the CLAUDE.md block, rules and starting notes from the kit's templates with a manifest, hash checks and backups; checks the Roblox tools and Studio connection through roblox-setup; asks the owner 3-4 friendly questions about his game (what game, mood, who plays) and saves the answers in the notes.
---

# Set up the kit

You finish the install: put the kit's standing instructions and notes in place, check that the
Roblox tools work, and learn the basics of the owner's game. When you are done, the owner can ask
for features in plain words and every new chat starts with the right context.

- This skill's folder: `${CLAUDE_SKILL_DIR}`. The kit folder is two levels up; its `templates`
  folder is one possible TEMPLATES source.
- The exact sync rules (where templates come from, hash commands, the manifest, backups) are in
  [template-sync.md](template-sync.md). Read it before step 2.
- Notes read: `.claude/roblox-kit/manifest.json`, `docs/notes/preferences.md`,
  `docs/game/design.md`, `docs/game/systems-map.md`.
- Notes written: the manifest, the CLAUDE.md block, `.claude/rules/roblox-kit/*.md`, any missing
  notes from the templates (including `docs/notes/kit-feedback.md` and the project's own
  `.claude/rules/game-rules.md`), then `docs/notes/preferences.md`, `docs/notes/current-focus.md`,
  `docs/notes/decisions.md`, `docs/game/design.md`, `docs/game/systems-map.md`.

Copy this checklist and tick it off as you go:
```
- [ ] 1. Check the place and the consent
- [ ] 2. Sync templates (first install or repair)
- [ ] 3. Ask the taste questions
- [ ] 4. Check the Roblox tools (roblox-setup)
- [ ] 5. Map an existing game
- [ ] 6. Verify
- [ ] 7. Report to the owner
```

## 1. Check the place and the consent
- Confirm the current folder is the owner's game project (signs: `default.project.json`, `src/`,
  a `.rbxl` or `.rbxlx` file, `wally.toml`, `rokit.toml`, `aftman.toml`), or that the owner said this
  is where his game lives or where a new game should start. Never set up in a home folder, the
  desktop or a system folder.
- If `.claude/roblox-kit/manifest.json` exists, the install already had the owner's yes: go to step 2
  as a repair.
- If there is no manifest, the owner probably installed the plugin himself and has not seen what
  the kit adds. Ask the consent question from the kit's `INSTALL.md` ("Before you start", step 4) in
  the same plain words, including the two optional extras, and wait for his answer. If he chose the
  extras, follow `INSTALL.md` "Companions". `INSTALL.md` is in the kit folder; if it is not there,
  read `https://raw.githubusercontent.com/RachanMurthy/XqclRoblox/main/INSTALL.md`.
- If both a plugin install and a `.claude/skills/roblox-kit/` copy exist, the plugin copy wins and the
  other shows as "Not loaded". Keep the route the manifest names, and remove the other copy the way
  `INSTALL.md` "Troubleshooting" describes.

## 2. Sync templates
- With a manifest: follow template-sync.md section 7 (Repair). Present files stay as they are.
- Without a manifest: follow template-sync.md section 5 (First install). Collect the install facts
  first:
  - Route: `zip` if `.claude/skills/roblox-kit/` exists, otherwise `plugin`.
  - Kit commit, plugin route: `git -C "$env:USERPROFILE/.claude/plugins/marketplaces/roblox-kit" rev-parse --short=12 HEAD`
    (PowerShell) or `git -C ~/.claude/plugins/marketplaces/roblox-kit rev-parse --short=12 HEAD`
    (Mac or Git Bash). If that fails, take the 12-character version shown by `claude plugin list`
    for `roblox-kit@roblox-kit`.
  - Git checkpoint: `null` (no snapshot was made before this point).
  - Settings: the owner's own install added the kit's keys to `.claude/settings.json`; record
    the `roblox-kit` keys present there, and set `fileExisted` to `true` so removal never deletes the file.
  - Companions: what step 1 produced, or `not-added` and `skipped`.
- The CLAUDE.md block you write loads from the next chat on. Follow its rules from now on anyway.

## 3. Ask the taste questions
Ask at most four questions, one per message, in the format of
`.claude/rules/roblox-kit/owner-communication.md`: everyday words, options described by what the
player sees or feels, your pick with a short reason, and "you decide for me". Use the
multiple-choice question tool when it is available. Skip any question the notes already answer.
If the project already holds a game, describe what you see in one line and ask him to confirm or
correct it, instead of asking question 1.

1. What game: "What kind of game are we making? **A)** Obby: an obstacle course to beat
   **B)** Simulator: collect, upgrade, grow **C)** Tycoon: build up your own base or business
   **D)** Something else: tell me in a few words".
2. Mood: "How should it feel? **A)** Bright and cheerful (my pick if you're unsure: friendly for
   everyone) **B)** Dark and spooky **C)** Sleek and futuristic **D)** You decide for me".
3. Who plays: "Who is it mainly for? **A)** Kids and young teens **B)** Teens and adults
   **C)** Everyone (my pick if you're unsure) **D)** You decide for me".
4. First build (only if he seems keen to start): "What should we build first? **A)** The main
   thing players do over and over (my pick: it decides if the game is fun) **B)** The lobby and
   the look **C)** You decide for me".

Save the answers right away, in the format each note's header describes: the game, mood and
audience in `docs/notes/preferences.md` and `docs/game/design.md` (Pitch, Who plays, Look and
sound; fill in the game name in its title); the first build as "Suggested next step" in `docs/notes/current-focus.md`; one dated line
per answer in `docs/notes/decisions.md`. If he picks "you decide for me", choose, record it as
decided by the AI, and tell him in one line.

## 4. Check the Roblox tools
Use the skill `roblox-kit:roblox-setup` to check the Roblox tools and the Studio connection (it also
offers the official Roblox Studio plugin when that helps). When it finishes, come back here and
continue with step 5. If it needs a step only the owner can do, keep its click-by-click
instructions for the report in step 7.

## 5. Map an existing game
If the project already has game scripts and `docs/game/systems-map.md` still has only its empty
row, ask the agent `roblox-kit:system-mapper` to list the systems: what each does, what it depends
on, what uses it, where it lives and how to try it. Write its answer into the table yourself, one
row per system. Skip this for a new, empty project.

## 6. Verify
Before reporting, check with commands, not memory:
- The manifest parses (template-sync.md section 4) and lists every rule file and the block.
- The block check prints `same`.
- Every rule file in the manifest exists, and every rule file's hash equals its `sha256` unless the
  manifest was already there and the file had local changes.
- Every path in `userData` exists.
If a check fails, fix it and check again. Tell the owner only about problems you could not fix.

## 7. Report to the owner
Use the message shape from the owner-communication rules. For example:

> The kit is set up and ready.
> - I can now plan, build and test game features, and I keep notes so I remember your choices.
> - Your game: a bright, cheerful simulator for everyone.
> - Roblox Studio: connected. (Or: one step left for you, then the click-by-click steps.)
> - Extras: the progress bar and team helpers are on. (Or: skipped; everything still works.)
>
> Tell me the first thing you want, for example "make the lobby".

Then add one line on the technical choices you made (for example "Chose automatic kit updates.").
Do not list files or paths unless he asks.

Next: when the owner asks for something, use the skill `roblox-kit:new-request`. Every new chat
starts with `roblox-kit:session-start`.
