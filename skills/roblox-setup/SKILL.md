---
name: roblox-setup
description: Use when the owner says "set up Roblox", "connect to Studio", "check my tools", "Studio is not connecting", "Rojo is not syncing", or when setup-kit, session-start or a failed check needs the Roblox toolchain. Detects what is already installed on Windows or Mac, connects Claude Code to Roblox Studio's built-in MCP server through the official Roblox plugin, picks the sync method (Rojo with Rokit-pinned tools, or Studio Script Sync when installs fail), writes the config files, and defines the check loop (format, lint, sourcemap, type-check, build, playtest) that runs after every code change. Also holds the standing rules for one writer per script, the first Studio call of each session, saving versus publishing, vetting Creator Store assets, and looking up Roblox APIs in the official docs before using anything unfamiliar.
---

# Roblox setup and checks

You set up and keep working the tools that let you build the owner's Roblox game. The owner is
not technical: you decide every technical detail yourself with the standard option below, do it,
and tell him afterwards in one plain line. You only ask him for things only he can do (install and
sign in to Roblox Studio, flip a switch in Studio, approve a plugin, click Connect, publish). When
you need him, use the click-by-click steps in [studio-connection.md](studio-connection.md) and
explain any unavoidable word in plain terms.

Versions and menu paths below were seen in Dec 2026. Roblox changes Studio often, so check the
official page named next to a fact before relying on it, and look for newer tool versions.

## Notes you read and write

- Read: `docs/notes/decisions.md` (sync method and anything decided before),
  `docs/notes/lessons.md` (for example the luau-lsp flag form that worked),
  `docs/notes/current-focus.md`.
- Write: the chosen sync method and why, in one line, to `docs/notes/decisions.md`; any setup
  surprise worth remembering, in one line, to `docs/notes/lessons.md`. Use the `remember` skill's
  format if it is installed.

## Reference files (open the one you need)

| When | Open |
|---|---|
| Connecting Studio, owner click steps, first call each session, playtests, saving vs publishing, Creator Store assets | [studio-connection.md](studio-connection.md) |
| Detecting tools, installing Rokit and Rojo, the sync decision, Script Sync setup | [sync-and-tools.md](sync-and-tools.md) |
| Exact contents of every config file | [config-files.md](config-files.md) |
| The check loop commands, how to read failures, how tests run | [check-loop.md](check-loop.md) |
| Looking up an API, the deprecated list, best practices | [docs-lookup.md](docs-lookup.md) |

## Setup workflow

Copy this checklist and work through it. Each step says what "done" looks like.

```
- [ ] 1. Detect what is already there (sync-and-tools.md, "Detect first")
- [ ] 2. Studio installed and signed in (owner step if missing)
- [ ] 3. Studio MCP server enabled (owner step) and the official plugin connected
- [ ] 4. First MCP call works: list_roblox_studios returns a studio
- [ ] 5. Sync method decided by the rule below and recorded in decisions.md
- [ ] 6. Tools installed and pinned (Rojo route) or Script Sync linked (fallback route)
- [ ] 7. Config files written (config-files.md), existing ones kept and merged
- [ ] 8. The check loop runs clean once on the project (check-loop.md)
- [ ] 9. One playtest through the MCP shows no red errors in the console
- [ ] 10. Owner told in 1-3 plain lines what is ready and what he clicks each session
```

Before installing any program on the owner's computer, you need his one plain yes. When
`setup-kit` called you after its consent step, that yes already covers the installs listed here.
Otherwise ask once, in plain words ("I'd like to install 3 small free tools that check the game's
code for mistakes. OK?"). Show every command you run exactly as you run it, never pipe a
downloaded script straight into a shell, and never put an API key in a file or a log.

## The decisions (already made; apply them)

1. **Studio connection: one method only, the official Roblox plugin for Claude Code**
   (`Roblox/roblox-studio-agent-plugin`, published by Roblox). It registers Studio's built-in MCP
   server. Offer it to the owner the same way the kit offers its companions: name it, say it comes
   from Roblox, get a yes. Never register Studio a second way as well (Quick connect, a manual
   `claude mcp add`, or a community server), because two registrations create duplicate servers.
   If a working Studio connection already exists by another method, keep it and do not add the
   plugin. Never install the archived `Roblox/studio-rust-mcp-server` or `boshyxd/robloxstudio-mcp`.
2. **Sync method rule.** Use **Rojo, with tools pinned by Rokit**, when Rokit installs and both
   `rokit install` and `rojo plugin install` succeed. Use **Studio Script Sync** (built into
   Studio, nothing to install) only when those installs fail or are blocked. Rojo is the default
   because it gives you offline checks (`rojo build`, sourcemap-based type checks) and keeps the
   files on disk as the single truth for code. Never run Rojo and Script Sync on the same folders:
   both write the same scripts and they will fight. If you find both active on a folder, stop one
   (keep Rojo if its tools work) before any code change.
3. **Code lives on disk** under `src/server`, `src/client`, `src/shared`. Models, terrain, maps and
   UI built in Studio stay in the place (Roblox calls this "partially managed").
4. **Packages (Wally) are off** until a library is truly needed.

## Standing rules (apply every session, not only at setup)

- **First MCP call each session is `list_roblox_studios`.** Every Studio tool needs a `studio_id`.
  Ids can change after `close_place`, so call it again after closing or opening a place. If it
  returns nothing, Studio is closed or the MCP switch is off: give the owner the short steps in
  studio-connection.md.
- **One writer per script.** A script that lives in a synced folder is edited only as a file on
  disk. Never change it with the MCP `multi_edit` tool, because the sync will overwrite your edit
  or the two copies will drift apart. Use the MCP for playtests, reading the game tree, instances
  and UI outside the synced folders, screenshots, and generation tools.
- **Run the check loop after every code change** (check-loop.md), then a playtest. You report
  something as done only with evidence: the check output plus a clean console log or a screenshot.
- **Rojo route each session:** start `rojo serve` as a background process, then ask the owner to
  click Connect in the Rojo plugin (steps in studio-connection.md). Until he has, Studio does not
  see your file changes.
- **Save before big changes.** Call `save_place` before any large MCP edit; some MCP edits cannot
  be undone in Studio. `save_place` saves, it never publishes.
- **Publishing is the owner's decision.** Never publish, and never call an Open Cloud publishing
  API, without his explicit yes. The `publish-game` skill handles that and only he starts it.
- **Vet every Creator Store asset** before it stays in the game (studio-connection.md,
  "Creator Store assets").
- **Look it up before you use it.** Before any class, method, property or event you have not used
  in this project, check the official docs (docs-lookup.md). An "unknown property" or "unknown
  method" error from the type checker is most likely a made-up API; fix the code, never cast the
  error away.

## When something breaks

- Studio not answering: `list_roblox_studios` first, then ask the owner whether Studio is open
  with his game, then the MCP switch, then a Claude Code restart (new tools appear after a Studio
  update only after the client restarts; seen in a secondary source, treat as likely).
- Rojo not syncing: is `rojo serve` still running, did the owner click Connect, does
  `servePlaceIds` match the open place.
- A tool is missing from PATH after install: a new terminal is needed; say so and retry.
- Anything you cannot fix in two tries: tell the owner in one line what is blocked and what still
  works, write a lesson, and carry on with the working route.

## Hand-off

When called by `setup-kit`, return to `setup-kit` with a 3-line status (connection, sync method,
check loop). Otherwise hand to `session-start` for a fresh session, or back to `build-feature` or
`verify-and-show` if a failed check sent you here. Code changes follow `roblox-code`.
