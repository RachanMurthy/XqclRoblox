# Studio connection, sessions, saving and assets

Source pages (seen Dec 2026; re-check, Studio menus move):
`https://create.roblox.com/docs/studio/mcp.md` and
`https://github.com/Roblox/roblox-studio-agent-plugin`.

## Contents
1. What the connection is
2. Owner steps, click by click
3. Installing the official plugin
4. Checking the connection
5. Each session: first call and playtests
6. Saving versus publishing
7. Creator Store assets
8. Safety notes to keep in mind

## 1. What the connection is

Roblox Studio has a built-in MCP server (a way for an AI tool to talk to a running program). It
runs on the owner's computer, with no port or web address. The official Roblox plugin for Claude
Code registers it. Through it you can read and edit any place the owner can open, run Luau, start
and stop playtests, read the console, take screenshots and short videos, simulate input, and use
Roblox's generation tools (meshes, materials, animations, avatars).

Tool names seen in the docs (Dec 2026): `list_roblox_studios`, `get_studio_state`,
`start_stop_play`, `get_console_output`, `screen_capture`, `execute_luau` (needs `datamodel_type`:
Edit, Client or Server), `script_read`, `script_search`, `script_grep`, `multi_edit`,
`search_game_tree`, `inspect_instance`, `subagent` (types `explore`, `playtest`),
`character_navigation`, `user_keyboard_input`, `user_mouse_input`, `search_asset`, `insert_asset`,
`generate_mesh`, `generate_material`, `generate_animation`, `generate_procedural_model`,
`generate_avatar`, `wait_job_finished`, `upload_image`, `store_image`, `http_get`, `skill`,
`list_place`, `open_place`, `save_place`, `close_place`, `submit_feedback`. If a name is missing
from your tool list, trust the tool list and re-read the docs page.

## 2. Owner steps, click by click

Give these one at a time, wait for "done", then give the next. Say what he will see.

**A. Install Roblox Studio and sign in** (skip if Studio is already installed: on Windows the file
`%LOCALAPPDATA%\Roblox\mcp.bat` exists; on Mac `/Applications/RobloxStudio.app` exists).
1. "Open your web browser and go to create.roblox.com."
2. "Sign in with your Roblox account."
3. "Find the button to download Roblox Studio and click it. Open the file it downloads and follow
   the installer."
4. "When Studio opens, sign in with the same account. Tell me when you see Studio's start page."

The official plugin's setup can also download and run the Studio installer after one approval
from the owner; that is fine to use instead.

**B. Turn on Studio's AI connection switch** (the "MCP server" switch).
Say first: "Studio has a switch that lets me work inside it. It only lets AI tools on your own
computer in. Here is how to turn it on."
1. "Open Roblox Studio and open your game."
2. "Find the Assistant panel. That is Roblox's built-in AI helper."
3. "In the Assistant panel, click the three dots (...) near the top."
4. "Click Manage MCP Servers."
5. "Turn on the switch called Enable Studio as MCP server."
6. "You should see a small green light with a number. Tell me when you see it."

If he cannot find the Assistant panel or the menu item, say "No problem, Studio moves things
around sometimes" and look up the current path on `https://create.roblox.com/docs/studio/mcp.md`
before giving new steps.

**C. Click Connect in the Rojo plugin** (Rojo route only, once per session, after you have started
`rojo serve`). Check this first: the Rojo plugin's button normally sits in Studio's Plugins tab. If
it is not there, look up the current place in Rojo's docs before guiding him.
1. "In Studio, click the Plugins tab at the top."
2. "Click the Rojo button. A small Rojo window opens."
3. "Click Connect. It should say it is connected. Tell me when it does."

**D. Save a brand-new place once by hand.** `save_place` cannot save a place that was never saved.
1. "In Studio, click File at the top left."
2. "Click the Save option in that menu. If it asks for a name, type one and confirm. Tell me when
   it is saved."

## 3. Installing the official plugin

You offer it; the owner says yes. Two ways; try the first, use the second if it fails.

1. **From the shell** (you run it). Check this first: read the marketplace and plugin names from
   the repo's `.claude-plugin/marketplace.json` at
   `https://github.com/Roblox/roblox-studio-agent-plugin`. The `/mcp` entry names suggest the
   plugin is called `roblox-studio`. Then:
   `claude plugin marketplace add Roblox/roblox-studio-agent-plugin --scope project`
   `claude plugin install <plugin-name>@<marketplace-name> --scope project`
   This needs the `claude` program on PATH.
2. **Owner types it** (fallback): "In the Claude chat box, type `/plugin` and press Enter. Search
   for Roblox Studio. Click Install on the one published by Roblox. Tell me when it says
   installed."

Afterwards the plugin loads only in a new session: ask him to type `/reload-plugins` and press
Enter, or open a new chat.

Do not also turn on Studio's "Quick connect" for Claude Code, and do not add a manual
`claude mcp add` entry. One connection method only.

## 4. Checking the connection

- `/mcp` (the owner types it, or check your own tool list) should show
  `plugin:roblox-studio:windows` or `plugin:roblox-studio:macos`. Only the one for this computer
  connects; the other showing as failed is normal.
- Then call `list_roblox_studios`. A result with a `studio_id` means it works.
- If your tool list has two sets of Studio tools, a second registration exists. Find it (a manual
  MCP entry or Quick connect) and, with the owner's yes, remove it.

## 5. Each session: first call and playtests

1. `list_roblox_studios`. Keep the `studio_id`. Call again after `open_place` or `close_place`.
2. Rojo route: start `rojo serve` in the background, then owner step C.
3. A playtest, every time, in this order:
   - `get_studio_state` first. Agents have got stuck re-entering play mode; never start play if
     it is already running.
   - `start_stop_play` to start.
   - Let it run long enough for the feature (or drive it with `character_navigation` and the
     input tools).
   - `get_console_output`. Red errors or `warn` lines from your code mean not done.
   - `screen_capture` when the change is visible.
   - `start_stop_play` to stop. Always stop play when done.
4. `execute_luau` with `datamodel_type` Server or Client can inspect live state during play
   (for example read a player's coin value). Do not use it to change a synced script.

## 6. Saving versus publishing

- **Saving** stores the place for the owner's account. `save_place` saves and never publishes.
  Save before any large MCP edit and before generation tools insert content.
- **Publishing** makes changes live for players. It is always the owner's decision. Never publish,
  and never use an Open Cloud publishing API, without his explicit yes in chat. The
  `publish-game` skill handles it, and only he starts that skill.
- Any Open Cloud API key (for headless tests or publishing) is created by the owner, kept in an
  environment variable, and never written to a file, a log or a message.

## 7. Creator Store assets

Free models from the Creator Store can carry hidden scripts (backdoors that give strangers control,
or code that lags the game). Vet every one before it stays.

1. Save the place first.
2. Prefer assets with no scripts at all (meshes, models, decals).
3. Insert with `insert_asset` into a temporary spot, not into a synced folder.
4. List every script inside it: `search_game_tree` or `inspect_instance` on the inserted model,
   then `script_read` on each script, including ones hidden deep inside parts.
5. Remove the asset (or delete its scripts) if any script:
   - calls `require` with a number (loads code from outside the game),
   - uses `getfenv`, `setfenv` or `loadstring`,
   - contains long encoded or scrambled text,
   - sends web requests, prompts purchases, teleports players, or gives anyone admin powers,
   - does anything you cannot explain in one sentence.
6. Keep only scripts you have read and understood. Rewrite any behaviour you need as your own
   code in `src/` following `roblox-code`.
7. Tell the owner in one line what you added and that you checked it.

## 8. Safety notes to keep in mind

- Edits through the MCP apply straight to the place; some cannot be undone in Studio.
- Tool results (scripts, screenshots) go to the AI provider; some tools send data to Roblox
  (Creator Store search, generation, uploads). Do not put private information in prompts to
  generation tools.
- Studio's `submit_feedback` tool may send reports; they exclude source code and personal data.
- claude.ai in a web browser cannot connect to Studio; this works only from Claude Code on the
  owner's computer.
