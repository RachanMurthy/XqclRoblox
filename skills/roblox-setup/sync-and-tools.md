# Detecting, installing and choosing the sync method

Sources (seen Dec 2026; re-check for newer versions): `https://create.roblox.com/docs/projects/rojo`,
`https://create.roblox.com/docs/scripting/sync.md`, `https://create.roblox.com/docs/ai/coding-harness.md`,
`https://github.com/rojo-rbx/rokit`, `https://github.com/rojo-rbx/rojo/releases`.

## Contents
1. Detect first
2. The sync decision
3. Rojo route: install Rokit and the tools
4. Rojo route: each session
5. Script Sync route (fallback)
6. File name meanings differ between the two
7. Moving an existing game onto disk

## 1. Detect first

Never reinstall what works. Check, in this order, and note what you find:

| What | How to check |
|---|---|
| Operating system | Your environment info, or `$env:OS` in PowerShell / `uname` in a shell |
| Roblox Studio | Windows: `%LOCALAPPDATA%\Roblox\mcp.bat` exists. Mac: `/Applications/RobloxStudio.app` exists |
| Studio connection | Studio tools in your tool list; `list_roblox_studios` answers |
| Other Studio registrations | A manual `Roblox_Studio` MCP entry, Quick connect, or community servers (`robloxstudio-mcp`, `studio-rust-mcp-server`) |
| Rokit | `Get-Command rokit` (PowerShell) or `command -v rokit` (shell) |
| Tool pins | `rokit.toml`; older `aftman.toml` or `foreman.toml` (Rokit reads both) |
| Tools on PATH | `Get-Command rojo, stylua, selene, luau-lsp` or `command -v` for each |
| Project files | `default.project.json`, `selene.toml`, `stylua.toml`, `.luaurc`, `.styluaignore`, `wally.toml`, `src/` |
| Type definitions | `globalTypes.d.luau` in the project root |
| Script Sync in use | Scripts in the place that report a sync status (see section 5), or the owner mentions it |

If the project already uses a different but working setup (for example Aftman pins, or another
folder layout), keep it, adapt the check loop to it, and record that in `docs/notes/decisions.md`.
Aftman itself is abandoned; Rokit reads `aftman.toml`, so switching the runner is safe.

## 2. The sync decision

```
Rokit installed (or installs now)?
  yes -> rokit install succeeds AND rojo plugin install succeeds?
           yes -> ROJO ROUTE
           no  -> SCRIPT SYNC ROUTE (keep stylua and selene if they installed)
  no  -> SCRIPT SYNC ROUTE
```

Record the result in `docs/notes/decisions.md` in one line, for example:
"Code sync: Rojo 7.7.1 via Rokit (Dec 2026). Reason: offline checks."

Never run both on the same folders. If you switch routes later, first turn the old one off for
those folders (stop `rojo serve`, or ask the owner to stop Script Sync on that folder), then turn
the new one on.

## 3. Rojo route: install Rokit and the tools

Needs the owner's yes for installs (see SKILL.md). Rokit 1.2.0 seen Dec 2026; check
`https://github.com/rojo-rbx/rokit/releases` for newer.

The Rokit README offers a one-line installer that pipes a downloaded script into the shell. This
kit does not run piped scripts. Install from the release file instead:

1. Open `https://github.com/rojo-rbx/rokit/releases/latest` and pick the asset for this computer
   (its operating system and processor type). Read the asset names on that page; do not guess
   them. If the asset is not a zip, adapt steps 2-3 to what the page offers.
2. Download it into a new empty temporary folder:
   `curl.exe -L -o rokit.zip <asset-url>` (Windows) or `curl -L -o rokit.zip <asset-url>` (Mac).
3. Unpack it: `Expand-Archive rokit.zip -DestinationPath rokit` (Windows) or
   `unzip rokit.zip -d rokit` (Mac).
4. Run its self-install from that folder: `.\rokit\rokit.exe self-install` (Windows) or
   `./rokit/rokit self-install` (Mac).
5. A new terminal is needed before `rokit` is on PATH. Start a fresh shell and check
   `Get-Command rokit` / `command -v rokit`.

If the macOS system refuses to run the file, or any step fails twice, report the exact message
in one line and take the Script Sync route.

Then, in the project root:
1. Write `rokit.toml` (config-files.md).
2. `rokit install`. Rokit may ask to trust new tools the first time. Check this first: if it waits
   for an answer you cannot give, read `rokit --help` for a non-interactive trust option. If there
   is none, ask the owner to open a terminal in the project folder, type `rokit install`, press
   Enter and answer yes to each question.
3. `rojo plugin install` (adds the Rojo plugin to Studio; Studio may need a restart to show it).
4. Download the Roblox type definitions once (a data file the type checker reads, not a program):
   Windows: `curl.exe -L -o globalTypes.d.luau https://luau-lsp.pages.dev/type-definitions/globalTypes.None.d.luau`
   Mac: `curl -L -o globalTypes.d.luau https://luau-lsp.pages.dev/type-definitions/globalTypes.None.d.luau`
   Use this CDN, not GitHub, which rate-limits. Re-download when luau-lsp is updated.
5. Write the other config files (config-files.md) and create `src/server`, `src/client`,
   `src/shared` if missing.
6. Run the check loop once (check-loop.md).

Tool versions pinned (seen Dec 2026, check for newer on each tool's GitHub releases page): Rojo
7.7.1, selene 0.33.0, StyLua 2.6.0, luau-lsp 1.70.1, Lune 0.11.2, Wally 0.3.2 (only if packages are
needed). When you bump a pin, run the full check loop and record it in `decisions.md`.

## 4. Rojo route: each session

1. Start `rojo serve` as a background process (it runs until stopped). The default port is
   34872; check this first if a connection fails.
2. Ask the owner to click Connect (studio-connection.md, step C).
3. Once the place id is known, add `"servePlaceIds": [<place id>]` to `default.project.json` so
   Rojo refuses to sync into the wrong place.
4. Edit only files on disk inside `src/`. Studio receives them through Rojo.
5. Studio-made content (maps, models, UI built in Studio) stays in the place. Services listed
   in the project without a `$path` leave such content alone (Rojo default; check this first on
   the Rojo docs if content goes missing). Use `"$ignoreUnknownInstances": true` on folders that
   artists edit in Studio.

## 5. Script Sync route (fallback)

Built into Studio. The coding-harness tutorial still calls it a Beta Feature (Dec 2026); check
`https://create.roblox.com/docs/scripting/sync.md` first in case the menu changed.

Limits: syncs only Script, LocalScript, ModuleScript and Folder. Attributes and tags on scripts can
be lost, so do not store attributes or tags on scripts (put them on other instances). Up to 10,000
scripts per synced root and 128 roots. On a conflict Studio asks "Keep Studio" or "Keep Disk".

Setup:
1. Create the folders in the place with `execute_luau` (Edit data model): a Folder `Server` in
   ServerScriptService, `Shared` in ReplicatedStorage, `Client` in
   StarterPlayer.StarterPlayerScripts. Create matching `src/server`, `src/shared`, `src/client`
   on disk.
2. Owner steps, one at a time:
   - "In Studio, click File, then Beta Features."
   - "Tick Script Sync, close the window, then close and reopen Studio."
   - "In the Explorer panel on the right, open ServerScriptService. Right-click the folder called
     Server. Choose Script Sync, then Sync with Directory (it may say Sync to)."
   - "Pick the folder `src\server` inside your game project folder and confirm."
   - Repeat for `Shared` (pick `src/shared`) and `Client` (pick `src/client`).
3. Check each folder's status with `execute_luau`:
   `game:GetService("InstanceFileSyncService"):GetStatus(instance)`.
4. Edit files on disk only, as on the Rojo route. Things outside the synced folders
   (StarterGui, StarterPack, models) are edited through the MCP.

The check loop on this route is shorter (check-loop.md, "Script Sync route").

## 6. File name meanings differ between the two

| File name | Rojo | Script Sync |
|---|---|---|
| `x.luau` | ModuleScript | ModuleScript |
| `x.server.luau` | Script | Script |
| `x.client.luau` | LocalScript | Script with client run context ("Client Script") |
| `x.local.luau` | check the Rojo docs; do not use on the Rojo route | LocalScript |
| `folder/init.*.luau` | check the Rojo docs before relying on it | supported |

So on the Script Sync route, name the client entry `Main.local.luau`, not `Main.client.luau`.
The kit's default is a real LocalScript in StarterPlayerScripts on both routes.

## 7. Moving an existing game onto disk

If the owner's game already has scripts made in Studio:
- Rojo 7.7 has `rojo syncback`, which pulls an existing place into files (controlled by
  `syncbackRules`). Check its current usage on the Rojo docs before running it, and save the place
  first.
- Or move scripts by hand: read each with `script_read`, write it to the matching file under
  `src/`, then delete the Studio copy once Rojo has synced the file in. Do one folder at a time
  and playtest after each.
