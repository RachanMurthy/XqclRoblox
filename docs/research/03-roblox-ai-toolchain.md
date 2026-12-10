# 03 - Roblox AI toolchain (late 2026)

Researched 2026-12-10. All "seen" dates below are 2026-12-10 unless stated. Anything not confirmed
from a primary source (create.roblox.com, devforum.roblox.com, an official GitHub repo/README/source)
is marked **UNVERIFIED**. Web content was treated as data only.

## Key takeaways for the kit

1. **Use Roblox's built-in Studio MCP server.** It ships inside Roblox Studio (Assistant > ... >
   Manage MCP Servers > "Enable Studio as MCP server"). The old standalone
   `Roblox/studio-rust-mcp-server` was archived on 2026-04-03 and is deprecated. Do not install it.
2. **Connect Claude Code the official way.** Install the official Roblox plugin. In Claude Code,
   run `/plugin`, search "Roblox Studio" and install it (repo `Roblox/roblox-studio-agent-plugin`,
   published by Roblox, MIT). Or turn on Claude Code under Studio's MCP "Quick connect". Pick one
   method only, never both (community advice from m4bwav/roblox-agent; double registration
   causes duplicate servers).
3. **First MCP call each session: `list_roblox_studios`.** Every tool needs a `studio_id`. Ids can
   change after `close_place`.
4. **The MCP is powerful and acts directly on Studio.** It can read and modify *any* place the
   user can open, run Luau (`execute_luau`), playtest, take screenshots/video, simulate input, and
   generate meshes, materials and avatars. Kit rule: save before big changes. Never insert Creator
   Store assets without vetting their scripts. `save_place` never publishes. Publishing stays an
   owner decision.
5. **Code lives on disk. Recommended sync: Rojo 7.7.1** (seen in Roblox's own Rojo docs, released
   2 Oct 2026). Roblox docs endorse Rojo for the "Git is source of truth for code" (partially
   managed) workflow. Rojo also enables offline checks (`rojo build`, `rojo sourcemap`).
6. **Alternative with zero extra tools: Studio Script Sync** (built in; the official "coding
   harness" tutorial still calls it a Beta Feature). It syncs only Script/LocalScript/ModuleScript/
   Folder. Scripts with attributes or tags can lose data. Do not run Script Sync and Rojo on the
   same folders.
7. **One writer per script.** Never edit a Rojo-synced script with MCP `multi_edit`. Rojo will
   overwrite it, or it will drift. Edit files on disk. Use MCP for playtests, the tree, UI/instances
   outside synced folders, and screenshots.
8. **Toolchain manager: Rokit** (v1.2.0, 30 Sep). Roblox docs recommend it. Aftman is effectively
   abandoned ("maintained by a third party that is no longer interested in Roblox", Rokit README).
   Rokit reads existing `aftman.toml`/`foreman.toml`.
9. **Pin tools in `rokit.toml`:** rojo 7.7.1, selene 0.33.0, StyLua 2.6.0, luau-lsp 1.70.1, lune
   0.11.2, wally 0.3.2. These are the current versions seen. Copy the config in section 4.
10. **The agent's check loop after every change** (section 4.4): `stylua src` -> `selene src` ->
    `rojo sourcemap ...` -> `luau-lsp analyze ...` -> `rojo build ...`. Then playtest through the
    MCP for behaviour.
11. **luau-lsp analyze needs Roblox type definitions passed explicitly.** Download
    `https://luau-lsp.pages.dev/type-definitions/globalTypes.None.d.luau` once. Pass it with
    `--definitions=@roblox=globalTypes.d.luau` plus `--sourcemap=sourcemap.json`. Without it,
    every Roblox global is "unknown".
12. **Tests: Jest-Lua runs only inside the Roblox engine.** Run tests through the Studio MCP
    (`execute_luau` / playtest), or headless through the Open Cloud Luau Execution API (needs a
    published place plus an API key, which is an owner action). Lune can only test pure-Luau logic
    that never touches Roblox services.
13. **Publishing:** Open Cloud place publishing API, or the owner clicks Publish in Studio. The
    agent must never publish live without the owner's explicit yes. Keep any Open Cloud API key in
    an environment variable. Never write it to a file or log.
14. **Teach the agent to look up the docs.** `https://create.roblox.com/docs/llms.txt` is an index
    built for code agents. Append `.md` to any docs URL to get Markdown. Use the search endpoint
    `https://create.roblox.com/docs/api/search?q=...`. Check
    `https://create.roblox.com/docs/best-practices.json` (updated 2026-12-03) before writing
    feature code. The deprecated list is at `https://create.roblox.com/docs/reference/engine/deprecated.md`.
15. **The Studio MCP has `http_get`** (fetches allowed Roblox docs URLs) and a `skill` tool.
    Studio-side docs are reachable even without web access.
16. **Ban deprecated globals:** `wait`/`spawn`/`delay` -> `task.wait`/`task.spawn`/`task.delay`.
    `FindPartOnRay` -> `workspace:Raycast` + `RaycastParams`. `Humanoid:LoadAnimation` ->
    `Animator:LoadAnimation`. `:Remove()` -> `:Destroy()`. Lowercase methods (`:connect`,
    `:clone`, `:findFirstChild`) -> PascalCase. selene's `deprecated` lint catches many of these.
17. **Luau is not Lua 5.2+.** No `goto`, no integer subtype, no `&|~` bitwise operators (use
    `bit32`), no `io`/`os.execute`. Luau *has* `continue`, `+=`-style compound assignment,
    backtick string interpolation, if-expressions, `//`, generalized `for k, v in t`, and type
    annotations.
18. **Server authority and security rules** to bake into CLAUDE.md: never trust RemoteEvent
    arguments (check type and range on the server). Currency, health and inventory are decided
    only on the server. Filter player text with `TextService:FilterStringAsync` on the server.
    Key DataStores as `"User_" .. player.UserId` and wrap calls in `pcall`.
19. **Set properties first, `Parent` last.** Use `game:GetService(...)`. Use `WaitForChild` on the
    client. Disconnect connections you no longer need.
20. **Wally (packages) is optional for a beginner kit.** Add it only when a library is truly
    needed. If you use it, add `Packages/` to the Rojo tree and to `.styluaignore`/selene excludes.
21. **Community skill packs are inspiration, not dependencies.** None are official, most have
    few stars, and several are unverified against live Studio. Adopt rules, not installs.
    The one official option is `Roblox/roblox-studio-agent-plugin`.
22. **Owner-only steps:** install Roblox Studio and sign in, flip "Enable Studio as MCP
    server", approve the plugin, click "Connect" in the Rojo Studio plugin each session, publish
    the game, and create any Open Cloud API key.

---

## 1. Roblox Studio MCP server(s)

### 1.1 Built-in Studio MCP (official, current)
Source: https://create.roblox.com/docs/studio/mcp.md

- **Requirements:** the latest Roblox Studio and an MCP client. Transport is **stdio** (local
  process). No port or HTTP endpoint.
- **Enable:** Assistant > **...** > **Manage MCP Servers** > turn on **Enable Studio as MCP
  server**. A green indicator shows the number of connected clients.
- **Quick connect:** Assistant Settings > MCP Servers > Quick connect > toggle **Claude Code**.
  If it is missing, install Claude Code and restart Studio.
- **Generic CLI command / JSON (verbatim from docs):**
  - Windows command: `cmd.exe /c %LOCALAPPDATA%\Roblox\mcp.bat`
  - macOS command: `/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP`
  - Windows JSON: `{"mcpServers":{"Roblox_Studio":{"command":"cmd.exe","args":["/c","%LOCALAPPDATA%\\Roblox\\mcp.bat"]}}}`
  - macOS JSON: `{"mcpServers":{"Roblox_Studio":{"command":"/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP"}}}`
- **Claude Code `claude mcp add` form, derived from the above (UNVERIFIED, not printed in the docs):**
  - Windows: `claude mcp add --transport stdio Roblox_Studio -- cmd.exe /c "%LOCALAPPDATA%\Roblox\mcp.bat"`
  - macOS: `claude mcp add --transport stdio Roblox_Studio -- /Applications/RobloxStudio.app/Contents/MacOS/StudioMCP`
- **Full tool list (names verbatim, docs seen 2026-12-10):**
  - Scripts: `script_read`, `multi_edit` (creates the script if missing, needs `datamodel_type`),
    `script_search` (max 10 results), `script_grep` (max 50 matches).
  - Generation/assets: `generate_animation` (max 10 s), `generate_mesh`, `generate_material`,
    `generate_procedural_model`, `wait_job_finished`, `generate_avatar`, `search_asset`,
    `insert_asset`, `upload_image`, `store_image`.
  - Data model: `subagent` (types `explore`, `playtest`), `search_game_tree`, `inspect_instance`.
  - Luau: `execute_luau` (needs `datamodel_type`: Edit, Client or Server).
  - Playtest: `get_studio_state`, `start_stop_play`, `get_console_output`, `screen_capture`
    (screenshot by default; can record video during a playtest).
  - Input simulation: `character_navigation`, `user_keyboard_input`, `user_mouse_input`.
  - Docs: `http_get` (allowed Roblox docs URLs), `skill`.
  - Places: `list_place` (start page only), `open_place` (id or local .rbxl/.rbxlx, or from a
    template), `save_place` (never publishes; a never-saved place must be saved once by hand
    first), `close_place` (waits up to 60 s for a save prompt).
  - Session: `list_roblox_studios`. Feedback: `submit_feedback` (may send reports without asking,
    but tells the user; reports exclude source code, PII and credentials).
- **Limits and safety:** one place per Studio instance. One client can drive several Studio
  instances (each call takes `studio_id`). Clients can read/modify **any place you can open**.
  Connect only trusted clients.
- **History:** DevForum 2026-02-21 "Studio MCP Server Updates and External LLM Support for
  Assistant" added the playtest tools (`start_stop_play`, `get_console_output`,
  `run_script_in_play_mode`, `get_studio_mode`). The current built-in list has replaced the
  last two with `get_studio_state` plus `subagent` playtest. A MoguraVR report (2026-08-24) says
  an Aug 20 update added agentic capabilities, and that Claude Code picks up new tools after a
  Studio auto-update plus a client restart (UNVERIFIED secondary source).

### 1.2 Official Claude Code plugin
Source: https://github.com/Roblox/roblox-studio-agent-plugin (72 stars, 3 commits, no releases, seen 2026-12-10)
- This is configuration plus skills, with no code of its own. It registers Studio's built-in
  MCP, which starts via `/bin/sh` or `cmd.exe`. Check it with `/mcp`: you should see
  `plugin:roblox-studio:windows` or `plugin:roblox-studio:macos` (only the one for your OS
  connects).
- It includes the skill `skills/roblox-get-started`. Studio also serves its own built-in skills.
  Setup can download, signature-check and run the Studio installer from `setup.rbxcdn.com` after
  one approval.
- Safety notes from the README: edits apply directly to the place and some cannot be undone in
  Studio, so save a copy first. Tool results (scripts, screenshots) go to the AI provider. Some
  tools send data to Roblox (Creator Store, generation, uploads). claude.ai on the web cannot
  connect.
- Studio Assistant "creator-authored skills" (one Markdown file with `name`, `description`,
  `enabled` frontmatter, stored per Roblox account) exist. A search snippet says MCP clients can
  use them via the `skill` tool. The docs page does not confirm this (UNVERIFIED).

### 1.3 Deprecated / community alternatives
- `Roblox/studio-rust-mcp-server`: **archived 2026-04-03**, read-only. It had 6 tools
  (`run_code`, `insert_model`, `get_console_output`, `start_stop_play`, `run_script_in_play_mode`,
  `get_studio_mode`). Do not use.
- `boshyxd/robloxstudio-mcp`: v2.7.0-next.6 ("43 tools, inspector edition"), **archived
  2026-06-06**. The author points to the fork `Chrrxs/robloxstudio-mcp`. It needs its own Studio
  plugin plus "Allow HTTP Requests". Install: `claude mcp add robloxstudio -- npx -y robloxstudio-mcp@latest`.
  It added a read-only "inspector" package (`robloxstudio-mcp-inspector`, 31 tools including
  `capture_screenshot`, `grep_scripts`, `get_instance_properties`). The read-only idea is
  attractive, but it is archived and the built-in server now covers the same ground. Not
  recommended.

## 2. File sync workflow

### 2.1 Rojo (recommended)
Sources: https://create.roblox.com/docs/projects/rojo, https://github.com/rojo-rbx/rojo/releases
- **Versions:** 7.7.1 (2 Oct; fixed Windows `\\?\` path bugs) and 7.7.0 (2 Jul). 7.7.0 added
  `rojo syncback` (pulls an existing place into files, controlled by `syncbackRules`), switched
  `rojo serve` to websockets, and added `.jsonc` support. Roblox's docs pin `rojo-rbx/rojo@7.7.1`.
- **Commands (verbatim from Roblox docs):** `rokit install`, `rojo plugin install`,
  `rojo init my-new-experience`, `rojo build -o my-new-experience.rbxl`, `rojo serve`.
- `rojo serve` is long-running, so the agent must start it in the background. The owner clicks
  **Connect** in the Rojo plugin in Studio. The default port is 34872 (UNVERIFIED in this research).
- `rojo sourcemap default.project.json --output sourcemap.json` writes a sourcemap for luau-lsp.
  `--watch` keeps it updated (luau-lsp README; needs Rojo 7.3+).
- **Roblox's recommended setup:** "Partially managed". Git holds the code. Models, terrain and
  UI stay in the place. Use `$ignoreUnknownInstances: true` on folders artists edit in Studio.
  Use `servePlaceIds` to stop syncing into the wrong place.
- Roblox docs say to start with "the simplest workflow that meets your needs". For fewer than
  five creators with one place, Roblox suggests Studio-native plus Script Sync. Rojo is still
  recommended for this kit because the agent gets deterministic offline checks
  (`rojo build`, sourcemap-based type checks) and Git as the single truth for code.

### 2.2 Studio Script Sync (built in)
Sources: https://create.roblox.com/docs/scripting/sync.md, https://create.roblox.com/docs/ai/coding-harness.md
- Enable it under File > Beta Features > Script Sync, then restart Studio (coding-harness page).
  Then right-click a folder or service > Script Sync > "Sync with Directory..." (the coding-harness
  page says "Sync to"). It is two-way, auto-resumes, and asks Keep Studio / Keep Disk on conflicts.
- File names: `x.luau` = ModuleScript, `x.server.luau` = Script, `x.client.luau` = "Client Script",
  `x.local.luau` = LocalScript, `x.legacy.luau`, `x.plugin.luau`, `folder/init.*.luau`.
  **Pitfall:** in Rojo, `.client.luau` = LocalScript. The suffixes do not mean the same thing in
  the two tools.
- Limits: 10,000 scripts per synced root and 128 roots. Only Script/LocalScript/ModuleScript/Folder
  sync. Attributes and tags on scripts can be lost.
- Roblox's AI tutorial ("Build with a coding harness") uses Script Sync plus the MCP. The MCP
  covers what sync cannot reach (StarterGui, StarterPack). Verify sync status with
  `game:GetService("InstanceFileSyncService"):GetStatus(instance)`.

### 2.3 Others
- **Argon** (community Rojo alternative with a VS Code focus): not researched in depth. Not
  recommended because Roblox's docs do not mention it (UNVERIFIED status).

## 3. Tool manager and tools

| Tool | Role | Version seen (date) | Rokit spec |
|---|---|---|---|
| Rokit | toolchain manager | v1.2.0 (30 Sep 2026) | n/a |
| Rojo | sync/build/sourcemap | 7.7.1 (2 Oct 2026) | `rojo-rbx/rojo@7.7.1` |
| selene | linter | 0.33.0 (30 Nov 2026) | `Kampfkarren/selene@0.33.0` |
| StyLua | formatter | 2.6.0 (10 Oct 2026) | `JohnnyMorganz/StyLua@2.6.0` |
| luau-lsp | type-check CLI (`analyze`) | 1.70.1 (27 Sep 2026) | `JohnnyMorganz/luau-lsp@1.70.1` |
| Lune | standalone Luau runtime | 0.11.2 (30 Nov 2026) | `lune-org/lune@0.11.2` |
| Wally | packages | 0.3.2 (pinned in Roblox docs) | `UpliftGames/wally@0.3.2` |

The Rokit spec owner/repo names follow the GitHub repos. Case-insensitivity is UNVERIFIED.

- **Rokit:** `rokit init`, `rokit add <owner/repo>`, `rokit install`, `rokit self-install`.
  Install on Windows: `Invoke-RestMethod https://raw.githubusercontent.com/rojo-rbx/rokit/main/scripts/install.ps1 | Invoke-Expression`.
  On macOS: `curl -sSf https://raw.githubusercontent.com/rojo-rbx/rokit/main/scripts/install.sh | bash`.
  Restart the terminal afterwards so PATH picks it up. Rokit may prompt to trust new tools on the
  first install. A non-interactive agent may need a trust flag (UNVERIFIED; check `rokit --help`).
- **selene:** `std = "roblox"` auto-generates the Roblox standard library (needs internet the
  first time, refreshes every 6 h). `roblox-std-source = "pinned"` writes `roblox.yml` for
  reproducibility. `selene generate-roblox-std` / `selene update-roblox-std`. Run with `selene src`.
- **StyLua:** `stylua src` formats. `stylua --check src` exits 1 if changes are needed. Use
  `.styluaignore` with gitignore syntax. Set `syntax = "Luau"` explicitly (the default is `All`).
- **luau-lsp analyze** flags (from `src/main.cpp`): `--sourcemap PATH`,
  `--definitions/--defs @NAME=PATH` (repeatable), `--ignore GLOB` (repeatable),
  `--base-luaurc PATH`, `--platform standard|roblox`, `--settings PATH`,
  `--formatter default|plain|gnu`, `--no-strict-dm-types`, `--annotate`, `--timetrace`,
  `--flag KEY=VALUE`, then the files/dirs. The source shows no auto-download of definitions in
  analyze mode, so download them yourself. The CDN is recommended over GitHub because GitHub
  rate-limits. Exit codes are undocumented (UNVERIFIED: expected non-zero when there are errors).
- **Lune:** runs Luau scripts outside Roblox (`lune run script.luau`; command form UNVERIFIED for
  0.11). Its `roblox` library can read and write place/model files. Use it for build scripts
  and pure-logic tests only.
- **Jest-Lua** (`jsdotlua/jest-lua`): "can currently only run inside of Roblox". Wally example:
  `JestGlobals = "jsdotlua/jest-globals@3.10.0"` under `[dev-dependencies]`. Running it means
  requiring `jsdotlua/jest` and calling `runCLI` from a script executed in Studio or Open Cloud
  (UNVERIFIED detail; follow the jest-lua docs when implementing).
- **TestEZ:** the older Roblox test framework. Considered superseded by Jest-Lua (UNVERIFIED).
  selene supports `std = "roblox+testez"`.
- **run-in-roblox:** an old CLI to run a place in Studio and print output. Effectively replaced
  by Studio MCP playtest tools (UNVERIFIED maintenance status). Do not include it.
- **Open Cloud Luau Execution API** (Stable): `POST /cloud/v2/universes/{universe_id}/places/{place_id}/luau-execution-session-tasks`
  (or `.../versions/{version_id}/luau-execution-session-tasks`). Poll the task with GET (watch
  `state`) and read `.../tasks/{task_id}/logs`. Scope: `universe.place.luau-execution-session:write`.
  The GET quota is 45/min. A `timeout` of up to 300 s is reported on the DevForum (UNVERIFIED
  current maximum). It runs against a *published* place version, so it suits CI, not the inner loop.
- **Open Cloud place publishing / Assets API:** these exist for CI deploys and asset uploads
  (file-based-workflows page). Tarmac (images to asset ids) is listed by Roblox. Mantle and
  Asphalt were not verified this session, so leave them out of a beginner kit (UNVERIFIED status).

## 4. Recommended minimal setup for this user

### 4.1 Owner steps (cannot be done by the agent)
1. Install Roblox Studio and sign in. 2. In Studio: Assistant > ... > Manage MCP Servers >
   Enable Studio as MCP server. 3. In Claude Code, approve the official Roblox Studio plugin
   (`/plugin` > search "Roblox Studio" > install), or use Quick connect, but not both.
4. Each session, click Connect in the Rojo plugin after the agent says `rojo serve` is running.

### 4.2 Agent install commands
Windows (PowerShell):
```powershell
Invoke-RestMethod https://raw.githubusercontent.com/rojo-rbx/rokit/main/scripts/install.ps1 | Invoke-Expression
# open a new terminal, then in the project folder:
rokit install
rojo plugin install
curl.exe -L -o globalTypes.d.luau https://luau-lsp.pages.dev/type-definitions/globalTypes.None.d.luau
```
macOS (zsh/bash):
```bash
curl -sSf https://raw.githubusercontent.com/rojo-rbx/rokit/main/scripts/install.sh | bash
# open a new terminal, then in the project folder:
rokit install
rojo plugin install
curl -L -o globalTypes.d.luau https://luau-lsp.pages.dev/type-definitions/globalTypes.None.d.luau
```

### 4.3 Config files
`rokit.toml` (the format matches Roblox's docs example `rojo = "rojo-rbx/rojo@7.7.1"`):
```toml
[tools]
rojo = "rojo-rbx/rojo@7.7.1"
selene = "Kampfkarren/selene@0.33.0"
stylua = "JohnnyMorganz/StyLua@2.6.0"
luau-lsp = "JohnnyMorganz/luau-lsp@1.70.1"
lune = "lune-org/lune@0.11.2"
```
`default.project.json` (the standard Rojo place layout; the `src/` layout follows Roblox's
partially-managed page):
```json
{
  "name": "game",
  "servePlaceIds": [],
  "tree": {
    "$className": "DataModel",
    "ReplicatedStorage": {
      "$className": "ReplicatedStorage",
      "Shared": { "$path": "src/shared" }
    },
    "ServerScriptService": {
      "$className": "ServerScriptService",
      "Server": { "$path": "src/server" }
    },
    "StarterPlayer": {
      "$className": "StarterPlayer",
      "StarterPlayerScripts": {
        "$className": "StarterPlayerScripts",
        "Client": { "$path": "src/client" }
      }
    }
  }
}
```
Fill `servePlaceIds` with the place id once it is known. An empty array means "any place"
(UNVERIFIED; omit the key if unsure). Services that have `$className` but no `$path` leave
Studio-made content alone (Rojo default: `$ignoreUnknownInstances` is true when no `$path` is
set; UNVERIFIED in this session).

`selene.toml`:
```toml
std = "roblox"
roblox-std-source = "pinned"
exclude = ["Packages/*"]
```
`stylua.toml`:
```toml
syntax = "Luau"
column_width = 120
line_endings = "Unix"
indent_type = "Tabs"
indent_width = 4
quote_style = "AutoPreferDouble"
call_parentheses = "Always"
```
`.luaurc` (the `languageMode` values are `strict`/`nonstrict`/`nocheck`, per Luau docs. Choosing
strict is a kit decision; it catches more agent mistakes):
```json
{
  "languageMode": "strict"
}
```
`.gitignore` additions: `*.rbxl`, `*.rbxlx`, `sourcemap.json`, `globalTypes.d.luau`, `Packages/`, `roblox.yml` (optional).

### 4.4 Check commands after each change (run from the project root, in this order)
```bash
stylua src                                   # format (CI form: stylua --check src)
selene src                                   # lint
rojo sourcemap default.project.json --output sourcemap.json
luau-lsp analyze --platform=roblox --definitions=@roblox=globalTypes.d.luau --sourcemap=sourcemap.json --base-luaurc=.luaurc --ignore="Packages/**" src
rojo build default.project.json -o build.rbxl   # proves the project tree is valid
```
Confirm the exact `=` syntax with `luau-lsp analyze --help`. Some argparse builds want
`--definitions @roblox=globalTypes.d.luau` with a space instead (UNVERIFIED). Then verify
behaviour in Studio through the MCP: `get_studio_state` -> `start_stop_play` -> `get_console_output`
(and `screen_capture` for visuals) -> stop play. Tests (if any) run through `execute_luau`.

## 5. Public agent rule sets worth borrowing

1. **Roblox/roblox-studio-agent-plugin** (official). https://github.com/Roblox/roblox-studio-agent-plugin
   Adopt: save a copy before letting the agent edit, and the warning that tool results go to the
   AI provider. Get its `roblox-get-started` skill through the plugin.
2. **m4bwav/roblox-agent** (5 skills, CLAUDE.md + AGENTS.md, 4 stars, "verified 2026-10-10", Studio
   steps not run live). https://github.com/m4bwav/roblox-agent
   Adopt: one MCP registration only. `list_roblox_studios` first. One writer per script.
   All offline checks in one pass with a report. Type definitions are required for luau-lsp.
   Open Cloud key only from env, never printed. Block live publish without explicit confirmation.
   Vet Creator Store inserts. Need evidence outside the transcript before saying "done".
3. **gamedev-skills/awesome-gamedev-agent-skills, skill `roblox-luau`** (about 20.7k installs,
   per skillselion). https://github.com/gamedev-skills/awesome-gamedev-agent-skills
   Adopt: `GetService`. Script/LocalScript/ModuleScript run-context rules. Parent last.
   Disconnect events. Validate every remote argument. Server owns health/currency/inventory.
   `task.*` library. `WaitForChild` on the client. Prefer RemoteEvent over RemoteFunction.
   Heartbeat with `dt`.
4. **oli-ver-d/roblox-skills** (fork of AshExplained/roblox-skills; 34-41 skills, Rojo-first).
   https://github.com/oli-ver-d/roblox-skills
   Adopt: files are the source of truth and Studio is for testing. Build one playtestable
   vertical slice at a time. Explicit save schemas and migrations for DataStores. Reproduce
   before fixing. Audit Creator Store assets.
5. **JoCoding-Inc/roblox-skills** (pitfalls, export, store art; intake writes a project CLAUDE.md).
   https://github.com/JoCoding-Inc/roblox-skills. Not opened, search snippet only (UNVERIFIED content).
6. **Roblox docs as agent rules**: `https://create.roblox.com/docs/best-practices.json` (16 feature
   entries with `replaces` and `guidance`). Examples: filter text on the server. Rate-limit on the
   server. Do not use `SetNetworkOwner` as anti-cheat. Key data by `"User_" .. UserId`, passing
   `{player.UserId}` as userIds to `SetAsync`. `ContextActionService` is being sunset in favour of
   InputContexts/InputActions. `UserInputService.PreferredInput` instead of `TouchEnabled`.
   `TweenService` hover tweens become `SetPropertyTransitions`.

## 6. Known pitfalls of AI agents writing Luau, and how to verify

- **Hallucinated or renamed APIs.** The llms.txt routing text tells agents: "Your training data
  is probably out of date" and "Never guess a URL". Rule: before using an unfamiliar class,
  method or property, fetch `https://create.roblox.com/docs/reference/engine/classes/<Class>.md`,
  or search `https://create.roblox.com/docs/api/search?q=<question>`. Inside Studio, use the
  MCP `http_get`. luau-lsp with definitions flags unknown members. Treat any "unknown
  property/method" error as a likely hallucination, not something to cast away.
- **Engine API vs Open Cloud confusion.** llms.txt: "The Engine API and Open Cloud API are
  completely separate systems." In-game Luau uses the Engine API (`/docs/reference/engine/llms.txt`).
  External HTTP uses Open Cloud (`/docs/cloud/llms.txt`).
- **Deprecated APIs** (from deprecated.md): `wait`/`spawn`/`delay`, `table.getn`,
  `table.foreach(i)`, lowercase body-mover props (`velocity`, `maxForce`, `cframe`),
  `:Remove()`, `.children`, lowercase methods (`:clone`, `:findFirstChild`, `:getChildren`),
  `.className`, `FindPartOnRay` -> `Raycast`, `FindPartsInRegion3` -> `GetPartBoundsInBox`,
  `Humanoid:LoadAnimation` -> `Animator:LoadAnimation`, `game.workspace` (lowercase) ->
  `Workspace`. Body movers as a whole (BodyVelocity etc.) are legacy, and constraint-based movers
  (LinearVelocity, AlignPosition, AlignOrientation) are preferred (UNVERIFIED wording; check the
  class pages).
- **Lua 5.2+/5.4 idioms that fail in Luau:** `goto`/labels, `<const>`/`<close>` attributes,
  `&`, `|`, `~`, `<<`, `>>` (use `bit32.band` etc.), `math.tointeger`/integer subtype, `io.*`,
  `os.execute`, `require("a.b")` dotted module names, and `loadstring` (disabled by default in
  Roblox; UNVERIFIED). `unpack` should be `table.unpack`.
  luau.org/syntax lists what Luau adds: `continue`, compound ops (`+= -= *= /= //= %= ^= ..=`),
  if-expressions, backtick interpolation, `//`, generalized iteration, type annotations, `const`
  bindings and `@attributes`. The last two are recent, and support in Roblox Studio is
  UNVERIFIED, so tell the agent to avoid them.
- **Run-context mistakes:** server code in a LocalScript (or the reverse). Using
  `Players.LocalPlayer` on the server. Client-side currency changes. Fix with a folder
  convention (`src/server`, `src/client`, `src/shared`) and remote validation on the server.
- **Replication timing:** indexing children on the client without `WaitForChild`. Setting
  `Parent` before other properties.
- **Sync conflicts:** editing the same script through MCP `multi_edit` and on disk. Mixing
  Script Sync and Rojo. The Script Sync vs Rojo `.client.luau` meaning mismatch.
- **Playtest loop traps** (DevForum Feb 2026 fixes): agents got stuck re-entering play mode.
  Call `get_studio_state` before `start_stop_play`, and always stop play when done.
- **"Done" without evidence:** require the check commands' output plus a playtest console log or
  screenshot before reporting.

## Sources
- https://create.roblox.com/docs/studio/mcp.md (built-in Studio MCP, tool list)
- https://create.roblox.com/docs/ai/coding-harness.md (official AI coding tutorial: Script Sync + MCP)
- https://devforum.roblox.com/t/studio-mcp-server-updates-and-external-llm-support-for-assistant/4415631 (2026-02-21)
- https://github.com/Roblox/roblox-studio-agent-plugin (official Claude Code / Codex plugin)
- https://github.com/Roblox/studio-rust-mcp-server (archived 2026-04-03)
- https://www.moguravr.com/roblox-studio-mcp-server-agentic-update/ (secondary, 2026-08-24)
- https://create.roblox.com/docs/en-us/assistant/skills.md (Assistant skills)
- https://github.com/boshyxd/robloxstudio-mcp (archived 2026-06-06), https://github.com/Chrrxs/robloxstudio-mcp
- https://create.roblox.com/docs/projects/rojo, https://create.roblox.com/docs/en-us/projects/rojo/partially-managed.md
- https://create.roblox.com/docs/projects/file-based-workflows.md
- https://create.roblox.com/docs/scripting/sync.md (Script Sync)
- https://github.com/rojo-rbx/rojo/releases, https://github.com/rojo-rbx/rokit, https://github.com/rojo-rbx/rokit/releases
- https://github.com/Kampfkarren/selene/releases, https://kampfkarren.github.io/selene/roblox.html
- https://github.com/JohnnyMorganz/StyLua, https://github.com/JohnnyMorganz/StyLua/releases
- https://github.com/JohnnyMorganz/luau-lsp, https://github.com/JohnnyMorganz/luau-lsp/releases,
  https://raw.githubusercontent.com/JohnnyMorganz/luau-lsp/main/src/main.cpp,
  https://raw.githubusercontent.com/JohnnyMorganz/luau-lsp/main/editors/README.md
- https://github.com/lune-org/lune/releases, https://github.com/UpliftGames/wally, https://github.com/jsdotlua/jest-lua
- https://create.roblox.com/docs/cloud/reference/features/luau-execution,
  https://devforum.roblox.com/t/beta-open-cloud-engine-api-for-executing-luau/3172185
- https://create.roblox.com/docs/llms.txt, https://create.roblox.com/docs/best-practices.json,
  https://create.roblox.com/docs/reference/engine/deprecated.md, https://create.roblox.com/docs/en-us/luau.md, https://luau.org/syntax
- https://github.com/m4bwav/roblox-agent, https://github.com/oli-ver-d/roblox-skills,
  https://github.com/gamedev-skills/awesome-gamedev-agent-skills, https://github.com/JoCoding-Inc/roblox-skills,
  https://skillselion.com/skills/gamedev-skills/awesome-gamedev-agent-skills/roblox-luau
