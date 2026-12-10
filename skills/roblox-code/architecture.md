# Architecture

Sources (seen Dec 2026): `https://create.roblox.com/docs/scripting/locations`,
`https://github.com/Sleitnick/Knit/blob/main/README.md`, the Luau type solver announcement on the
DevForum (2025-11-20) and 2026 release notes.

## Contents
1. Folder layout
2. Script types and RunContext
3. The entry loader
4. A service module
5. Client controllers
6. Types
7. Naming
8. Where things go (quick table)

## 1. Folder layout

```
src/
  server/            -> ServerScriptService/Server
    Main.server.luau        the only server Script: loads services
    Services/
      DataService.luau
      ShopService.luau
    Util/
      Guard.luau            remote validation and rate limits (server only)
    Tests/                  Studio-only test runner and test modules
  client/            -> StarterPlayer/StarterPlayerScripts/Client
    Main.client.luau        the only LocalScript (Main.local.luau on the Script Sync route)
    Controllers/
      UIController.luau
  shared/            -> ReplicatedStorage/Shared
    Types.luau
    Config/                 item prices, tuning numbers: data both sides may know
    Util/                   pure helpers
    Net/                    remote names
ServerStorage (in the place) server-only assets: tools, NPC templates, maps not yet loaded
```

- ReplicatedStorage holds modules both sides use. Keep it lean: it all loads when a player
  joins, so heavy assets there slow joining. Put server-only assets in ServerStorage.
- ReplicatedFirst holds only the loading screen.
- Config in `shared/Config` is visible to cheaters. That is fine for prices and stats they can see
  in the game anyway; anything secret stays under `server/`.

## 2. Script types and RunContext

- `Script.RunContext` can be `Legacy` (default), `Server`, `Client` or `Plugin`. A Legacy Script
  runs only in server containers (Workspace, ServerScriptService). LocalScripts cannot set
  RunContext. Roblox staff said Legacy stays supported and LocalScripts are not being deprecated.
- Kit default: a normal Script in ServerScriptService and a LocalScript in StarterPlayerScripts.
  Do not add `RunContext = Client` scripts without a specific reason; they run wherever they are
  parented, which surprises people.
- `Players.LocalPlayer` exists only on the client. Server code never touches it.

## 3. The entry loader

Explicit order, no yielding in `Init`, `Start` may yield.

```lua
--!strict
-- src/server/Main.server.luau
local ServerScriptService = game:GetService("ServerScriptService")
local servicesFolder = ServerScriptService.Server.Services

local ORDER = { "DataService", "ShopService", "CombatService" } -- explicit, deterministic

local services = {}
for _, name in ORDER do
	services[name] = require(servicesFolder:FindFirstChild(name) :: ModuleScript) :: any
end
for _, name in ORDER do
	local s = services[name]
	if s.Init then s:Init(services) end -- no yielding in Init
end
for _, name in ORDER do
	local s = services[name]
	if s.Start then task.spawn(s.Start, s) end -- may yield
end
print("[Main] server started")
```

Add a new service by creating its module and adding its name to `ORDER` after the services it
needs. A service that is missing from `ORDER` never runs, which is a common reason a feature
"does nothing".

## 4. A service module

```lua
--!strict
local ShopService = {}

function ShopService:Init(services)
	self.Data = services.DataService -- keep references, do not yield here
end

function ShopService:Start()
	-- connect remotes and signals here
	print("[ShopService] started")
end

return ShopService
```

Why no framework: Knit's author archived it on 2024-07-31 because its design cannot fully use
Luau types. Other frameworks add concepts that are easy to misuse. The loader above is about 20
lines and fully typed. If the owner's existing project already uses a framework, keep it.

## 5. Client controllers

The client entry is the same loader over `Controllers/`, run from `Main.client.luau`. Controllers
own input, camera, UI and effects. They send intents to the server through remotes and react to
state the server sends. They never decide money, damage or inventory.

On the client, get replicated objects with `WaitForChild` (with a timeout where the object may
legitimately be absent), because they may not have arrived yet.

## 6. Types

- `--!strict` on line 1 of every file. Modes are `--!nocheck`, `--!nonstrict`, `--!strict`;
  `.luaurc` sets the project default to strict.
- Luau's new type solver was released for nonstrict and nocheck in Nov 2025; strict files stay on
  the old solver unless `Workspace.UseNewLuauTypeSolver` is Enabled. Leave that property at
  Default unless the project already chose. Write plain, explicit annotations that both solvers
  accept.
- Annotate parameters (especially `Vector3`, which also helps native code), returns and table
  shapes. Export shared shapes from `shared/Types.luau`:

```lua
--!strict
export type ItemId = string
export type PlayerData = {
	DataVersion: number,
	Coins: number,
	Inventory: { [ItemId]: number },
	ProcessedPurchases: { [string]: boolean },
}
return {}
```

## 7. Naming

From the Roblox Lua Style Guide (summarised from forum posts; the guide itself was not re-read):
- PascalCase: modules, services, classes, enums, Roblox APIs.
- camelCase: locals, functions, member values.
- SCREAMING_SNAKE_CASE: constants (`local MAX_COINS = 1e9`).
- `local Players = game:GetService("Players")`, never `game.Players`.
- `:Connect`, `:Destroy`, `:FindFirstChild`, never lowercase or `:Remove`.
- File names match the module name.

## 8. Where things go (quick table)

| Thing | Place |
|---|---|
| Money, damage, inventory logic | `src/server/Services/` |
| Remote validation helpers | `src/server/Util/Guard.luau` |
| Prices and tuning numbers players can see | `src/shared/Config/` |
| Pure formulas used by both sides | `src/shared/Util/` |
| Input, camera, UI behaviour, effects | `src/client/Controllers/` |
| Remote names | `src/shared/Net/` (the server creates the instances) |
| Server-only models and tools | ServerStorage in the place |
| Behaviour for many similar parts | one module plus a CollectionService tag |
| Tests | `src/server/Tests/` |
