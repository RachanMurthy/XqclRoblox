# 04 - Luau architecture, security, data and efficiency (late 2026)

Research date: 2026-12-10. Audience: writers turning this into Claude Code skills/rules for an AI agent
that writes all the code of a Roblox game for a non-technical owner.

Marking convention:
- No mark = confirmed from a primary source this pass (create.roblox.com docs, Roblox staff DevForum
  announcement, or the library's own docs/README). Sources at the bottom.
- **UNVERIFIED** = from community posts or prior knowledge, not re-confirmed from a primary source this pass.
  Treat as a strong default, not a fact. Re-check before turning it into a hard rule.

---

## Key takeaways for the kit

1. **Server is the only source of truth.** Every gameplay-relevant decision (money, damage, inventory,
   purchases, cooldowns, positions that matter) is made and stored on the server. Clients send *intents*
   ("I want to buy item X"), never *results* ("give me 100 coins").
2. **Keep secrets out of replicated places.** Server logic and data live in `ServerScriptService` /
   `ServerStorage`. Nothing secret goes in `ReplicatedStorage`, `ReplicatedFirst` or `Workspace` (exploiters
   can read everything replicated to them).
3. **One entry point per side.** One `Script` in `ServerScriptService` and one `LocalScript` in
   `StarterPlayerScripts` that `require` ModuleScripts ("services" on server, "controllers" on client) in a
   fixed order. No scattered scripts.
4. **No Knit for new projects.** Knit was archived by its author on 2024-07-31 (read-only). Use plain
   ModuleScripts with a tiny hand-written loader (Init then Start). Do not add a framework unless the owner's
   project already uses one.
5. **Every file starts with `--!strict`.** Annotate function parameters and return types, and export types
   from a shared `Types` module. Type errors are bugs to fix, not warnings to ignore.
6. **New type solver:** generally released Nov 2025 for nonstrict/nocheck; strict-mode projects stay on the
   old solver unless `Workspace.UseNewLuauTypeSolver = Enabled`. Old solver is kept "through 2026". Do not
   rely on behaviour specific to either solver; write plain, explicit annotations that both accept.
7. **Validate every remote argument on the server**: `typeof` check, range check, NaN/inf check, string
   length cap, instance ownership/existence check, distance check, cooldown/rate check. Reject silently and
   log; never error-loop on bad input.
8. **Rate-limit every client-to-server remote** per player (token bucket or simple cooldown). Exploiters can
   fire remotes at any rate with any arguments.
9. **Never call `RemoteFunction:InvokeClient`.** If the client errors, disconnects or never answers, the
   server errors or yields forever. Use RemoteEvents for server-to-client.
10. **Use `UnreliableRemoteEvent` only for cosmetic, frequent, replaceable data** (e.g. look direction,
    effects). Keep payloads under 1,000 bytes; messages may drop or reorder.
11. **Networking library:** for a small/medium game, plain RemoteEvents plus a hand-written validation
    module is enough and easiest to debug. If bandwidth becomes a measured problem, use a typed IDL
    compiler (Blink or Zap). ByteNet is no longer the safe default (**UNVERIFIED** maintenance state).
12. **Player data: ProfileStore** (MAD Studio, successor to ProfileService). It handles session locking and
    autosave. Never write your own session lock; never use `Steal = true` for normal loading.
13. **If `StartSessionAsync` returns nil, kick the player** with a friendly message. Kick again on
    `profile.OnSessionEnd`.
14. **Version your data schema**: keep a `DataVersion` number in the template and run ordered migration
    functions on load, after `profile:Reconcile()`.
15. **Purchases: exactly one `MarketplaceService.ProcessReceipt` callback, on the server.** Grant, then save,
    then return `PurchaseGranted`. On any failure return `NotProcessedYet`. Record `PurchaseId` in the
    player's profile to make granting idempotent. Never grant from `PromptProductPurchaseFinished`.
16. **Use the `task` library only**: `task.wait`, `task.spawn`, `task.defer`, `task.delay`, `task.cancel`.
    Globals `wait`, `spawn`, `delay` are deprecated.
17. **Event-driven, not polling.** Do not put game logic in `Heartbeat`/`RenderStepped`/`while true` loops.
    Use signals (`.Changed`, `GetPropertyChangedSignal`, `CollectionService` tags, attributes).
18. **Every connection has an owner that cleans it up** (a Trove/Janitor/Maid object, or explicit
    `:Disconnect()`), and per-player tables are cleared on `PlayerRemoving`.
19. **StreamingEnabled stays on** (default for new places). Client code must assume parts may not exist yet
    or may disappear: use `WaitForChild` on Atomic models, tags, and nil checks.
20. **Anchor everything static.** Set `CanCollide`, `CanTouch`, `CanQuery` to false on decorative parts.
    Use `CollisionFidelity = Box` or `Hull` for small/decorative meshes, `RenderFidelity = Automatic`.
21. **Pool frequently created objects** (projectiles, effects, NPCs) instead of `Clone`/`Destroy` each time.
22. **Visual effects and tweens run on the client**; the server only replicates state changes, and only when
    they change.
23. **Parallel Luau and `--!native` are opt-in optimisations**, used only after the Script Profiler /
    MicroProfiler shows a hot spot. `--!native` only runs natively on servers and Android clients.
24. **Budgets:** client frame < 16.67 ms (60 FPS); server heartbeat should stay near 60/s; server memory
    < 50% of the server's limit; investigate client crash rate > 2-3%.
25. **Never use deprecated APIs** (see the table in section 5): e.g. `Humanoid:LoadAnimation` ->
    `Animator:LoadAnimation`, `SetPrimaryPartCFrame` -> `PivotTo`, `FindPartOnRay` -> `workspace:Raycast`,
    `BodyVelocity` -> `LinearVelocity`.
26. **Pure logic in pure modules.** Put formulas (damage, prices, XP curves, validation) in ModuleScripts that
    do not touch Instances, so they can be unit-tested.
27. **Log with a prefix and context** (`[ShopService] reject buy: player=123 item=foo reason=not_enough_coins`)
    via `print`/`warn`; never log every frame; never log secrets.
28. **Server authority mode (`AuthorityMode = Server`) is for competitive physics games only.** It changes
    how all gameplay code must be written. Do not enable it for a casual/simulator/obby game.

---

## 1. Project architecture

### 1.1 Layout (Rojo-style folder mapping)

```
src/
  server/            -> ServerScriptService/Server
    Main.server.luau        (the ONLY server Script: loads services)
    Services/
      DataService.luau
      ShopService.luau
  client/            -> StarterPlayer/StarterPlayerScripts/Client
    Main.client.luau        (the ONLY LocalScript: loads controllers)
    Controllers/
      UIController.luau
  shared/            -> ReplicatedStorage/Shared
    Types.luau
    Config/ (item prices, tuning numbers: read-only data both sides may know)
    Util/   (pure helpers)
    Net/    (remote definitions)
ServerStorage/      (server-only assets: tools, NPC templates, maps not yet loaded)
```

Rules:
- `ReplicatedStorage` is the suggested home for client ModuleScripts and modules used by both sides.
- `ServerStorage` for server-only assets; keep `ReplicatedStorage` lean (it loads at join and slows join
  time). Keep `ReplicatedFirst` limited to the loading screen.
- The docs advise using LocalScripts sparingly: tag instances and drive them from one module with
  `CollectionService` instead of putting a script inside every part.

### 1.2 Script RunContext

`Script.RunContext` = `Legacy` (default, old container-based behaviour), `Server`, `Client` or `Plugin`.
A Legacy Script runs only in server containers (Workspace, ServerScriptService). LocalScripts cannot use
RunContext. Staff said Legacy stays supported and LocalScripts are not being deprecated. Kit default: use a
normal Script in ServerScriptService and a LocalScript in StarterPlayerScripts; do not mix in
`RunContext = Client` scripts unless there is a specific reason (they run wherever they are parented, which
confuses beginners and agents alike).

### 1.3 Single entry point with services/controllers

```lua
--!strict
-- ServerScriptService/Server/Main.server.luau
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
```

```lua
--!strict
-- A service module
local ShopService = {}

function ShopService:Init(services)
	self.Data = services.DataService
end

function ShopService:Start()
	-- connect remotes here
end

return ShopService
```

Why not a framework: Knit's author archived it (2024-07-31), citing that its design cannot fully use Luau
types and gives poor IntelliSense. Alternatives exist (e.g. community "Lifecycle"/"Prvd 'M Wrong"/Flamework
for roblox-ts) but each adds concepts an agent can misuse. **UNVERIFIED** which of those is most used in
2026. The hand-written loader above is ~20 lines and fully typed.

### 1.4 Typing

- Put `--!strict` on line 1 of every file. Modes: `--!nocheck`, `--!nonstrict`, `--!strict`.
  `Workspace.LuauTypeCheckMode` sets the project default; directives override it.
- New type solver: general release 2025-11-20 for nonstrict/nocheck. Strict mode stays on the old solver
  by default; opt in via `Workspace.UseNewLuauTypeSolver` (Default / Enabled / Disabled). Old engine
  available through 2026; property stays at least a year. Staff listed known strict-mode issues (error
  quality, Studio performance/memory, some over-strict checks). Weekly fixes continued through 2026
  release notes. **Kit rule:** leave the property at Default unless the owner's project already chose;
  if the type checker produces a clearly wrong error, prefer a narrow `:: any` cast with a comment over
  turning off strict.
- Annotate parameters (especially `Vector3`, which also speeds native code), returns, and table shapes:

```lua
--!strict
export type ItemId = string
export type PlayerData = {
	DataVersion: number,
	Coins: number,
	Inventory: { [ItemId]: number },
	ProcessedPurchases: { [string]: boolean },
}
```

### 1.5 Naming (Roblox Lua Style Guide; **UNVERIFIED** - guide itself not loaded, consistent across forum summaries)

- `PascalCase`: services, classes, modules, enums, Roblox APIs (`game:GetService("Players")`).
- `camelCase`: local variables, functions, member values.
- `SCREAMING_SNAKE_CASE`: constants (`local MAX_COINS = 1e9`).
- Name the local the same as the service: `local Players = game:GetService("Players")`.
- Always use `game:GetService("X")`, never `game.X` (some services are not children by name until created).
- Use `:Connect` (not deprecated lowercase `:connect`), `:Destroy` (not `:Remove`).

---

## 2. Networking and security

### 2.1 Threat model (from the Roblox security docs)

Exploiters can: fire any RemoteEvent/RemoteFunction at any frequency with arbitrary arguments (only the
first `player` argument is trustworthy, the server fills it in); take network ownership of their character
and unanchored parts they own; trigger `Touched` and `ProximityPrompt` from any range; change their local
DataModel. For each feature ask: worst outcome if any value is sent for any parameter? what at 1,000+ calls
per second? can it ruin another player's game? what is the worst-case server cost?

### 2.2 Remote types

| Type | Use for | Notes |
|---|---|---|
| `RemoteEvent` | Almost everything | One-way, reliable, ordered. |
| `UnreliableRemoteEvent` | Frequent cosmetic/replaceable data | May drop/reorder; > 1,000 bytes may be dropped; dropped if nothing connected; add a sequence number and ignore older. |
| `RemoteFunction` | Client asks server for a value (`InvokeServer`) | Only the last callback assigned runs. **Never `InvokeClient`.** |

Argument rules (avoid silent data loss): functions arrive as nil; metatables lost; do not mix numeric and
string keys or leave nil holes; non-string keys become strings; server-only instances (ServerStorage,
LocalScript-created parts) arrive as nil; tables are copied.

### 2.3 Server-side validation template

The Roblox page gives principles, not code; the following is the kit's standard pattern (code is ours).

```lua
--!strict
-- shared/Net/Guard.luau (server use)
local Guard = {}

function Guard.isFiniteNumber(v: unknown, min: number, max: number): boolean
	return typeof(v) == "number" and v == v -- NaN check
		and v > -math.huge and v < math.huge
		and v >= min and v <= max
end

function Guard.isShortString(v: unknown, maxLen: number): boolean
	return typeof(v) == "string" and #v > 0 and #v <= maxLen
end

-- simple per-player token bucket
local buckets: { [Player]: { tokens: number, last: number } } = {}
function Guard.allow(player: Player, ratePerSec: number, burst: number): boolean
	local now = os.clock()
	local b = buckets[player]
	if not b then
		b = { tokens = burst, last = now }
		buckets[player] = b
	end
	b.tokens = math.min(burst, b.tokens + (now - b.last) * ratePerSec)
	b.last = now
	if b.tokens < 1 then return false end
	b.tokens -= 1
	return true
end

game:GetService("Players").PlayerRemoving:Connect(function(p) buckets[p] = nil end)

return Guard
```

```lua
-- In ShopService:Start()
BuyItem.OnServerEvent:Connect(function(player: Player, itemId: unknown)
	if not Guard.allow(player, 2, 5) then return end
	if not Guard.isShortString(itemId, 40) then return end
	local item = ItemConfig[itemId :: string]
	if not item then return end
	-- price comes from server config, never from the client
	-- check distance to shop if the design requires it
	ShopService:TryBuy(player, item)
end)
```

Exploit-resistance checklist:
- [ ] Every `OnServerEvent`/`OnServerInvoke` has type + range + rate checks before any work.
- [ ] Prices, damage, rewards, cooldowns read from server config, never from arguments.
- [ ] Instance arguments: check `typeof(x) == "Instance"`, `x:IsA(...)`, `x:IsDescendantOf(workspace)`, that
      the player is allowed to use it, and distance from `player.Character`.
- [ ] Hit detection / damage decided or re-checked on the server (raycast or distance check).
- [ ] `Touched` and `ProximityPrompt.Triggered` handlers re-check distance on the server.
- [ ] Player-typed text shown to others goes through `TextService:FilterStringAsync` (or TextChatService
      built-in filtering for chat).
- [ ] Movement: server does sanity checks (speed/teleport) if the game rewards position.
- [ ] Remotes live in one known folder, created by the server, named by purpose.
- [ ] No admin/debug remotes shipped; any admin command checks `player.UserId` against a server list.

### 2.4 Typed networking libraries (status Dec 2026)

- **Zap** (red-blox): IDL -> generated Luau, buffer packing, validates received data. README says it is
  being rewritten; 0.6.x maintained on a separate branch.
- **Blink**: IDL compiler written in Luau with CLI and Studio plugin; validates client data before it reaches
  game code; DevForum thread title shows v0.18.5.
- **ByteNet**, **Packet**, **Warp**, **NetRay**, **BlinkBlox**: community alternatives; benchmarks are
  author-reported. A Packet thread claims some libraries can be crashed by huge buffers (**UNVERIFIED**).
- Kit default: plain RemoteEvents + `Guard` module. Switch to Blink/Zap only when the Developer Console
  network tab shows bandwidth is a real problem. Do not hand-roll `buffer` serialization for remotes.

### 2.5 Server authority model (new, 2025-2026)

`Workspace.AuthorityMode = Enum.AuthorityMode.Server` gives server authority with client prediction and
rollback. It requires NextGenerationReplication, Input Action System, Deferred signals, fixed simulation,
StreamingEnabled; gameplay code moves into `RunService:BindToSimulation()` with restricted APIs (no
`Destroy`/reparent inside, use `time()` not `tick()`/`os.clock()`, Input Actions not `UserInputService`).
Tools are not fully supported. Recommended for competitive FPS/racing/sports/combat. Kit rule: off by
default; propose it to the orchestrator only for competitive physics games.

---

## 3. Data persistence

### 3.1 DataStoreService limits (current docs)

Per server, per minute (`n` = players in server):

| Request | Standard | Ordered |
|---|---|---|
| Read | 60 + n x 40 | 60 + n x 40 |
| Write | 60 + n x 40 | 30 + n x 5 |
| List | 5 + n x 2 | 5 + n x 2 |
| Remove | 60 + n x 40 | 30 + n x 5 |

- There are also experience-wide budgets (e.g. standard write 300 + concurrentUsers x 20 per minute) shared
  by all servers and Open Cloud.
- `UpdateAsync` uses both read and write budget.
- Value max 4,194,304 characters (serialized JSON) per key; store/key/scope names 50 chars; metadata 300
  chars total.
- Per key: 25 MB/min read, 4 MB/min write.
- Storage: 500 MB + 1 MB x lifetime users (compressed). Docs advise not to pre-compress.
- Each request queue holds 30 requests; overflow errors 301-306.
- Studio has separate, possibly lower limits. Studio needs "Enable Studio Access to API Services" to test
  DataStores (**UNVERIFIED** exact setting name this pass).

Rules: use `UpdateAsync` (not `SetAsync`) for player data; wrap every call in `pcall`; retry with backoff;
save on `PlayerRemoving` and in `game:BindToClose`; never save every time a value changes. ProfileStore does
all of this for you.

### 3.2 ProfileStore (recommended)

ProfileStore (MAD Studio / loleris) is the current successor to ProfileService: autosave, session locking
(via `UpdateAsync`, plus MessagingService for faster conflict resolution). ProfileService is legacy
(**UNVERIFIED** formal deprecation wording; treat ProfileStore as the default for new games).

Key API:
- `ProfileStore.New(storeName, template)`; template is deep-copied only for brand-new profiles.
- `store:StartSessionAsync(key, { Cancel = fn })` -> `Profile?`. Returns nil if another server grabbed it.
  `Steal = true` bypasses session locks: "DO NOT USE" for normal loading (debug only).
- `profile.Data`, `profile:IsActive()`, `profile:Reconcile()` (fill missing fields from template),
  `profile:EndSession()`, `profile:AddUserId(userId)` (GDPR), `profile.OnSessionEnd`, `profile:Save()`
  (one UpdateAsync; use for critical moments like dev-product purchases), `profile.LastSavedData`,
  `profile.OnAfterSave`, `profile:MessageHandler`.

```lua
--!strict
local Players = game:GetService("Players")
local ProfileStore = require(game:GetService("ServerScriptService").Packages.ProfileStore)
local Template = require(script.Parent.DataTemplate) -- includes DataVersion
local Migrations = require(script.Parent.DataMigrations)

local store = ProfileStore.New("PlayerData_v1", Template)
local profiles: { [Player]: any } = {}

local function onPlayerAdded(player: Player)
	local profile = store:StartSessionAsync(`Player_{player.UserId}`, {
		Cancel = function() return player.Parent ~= Players end,
	})
	if profile == nil then
		player:Kick("Could not load your data. Please rejoin.")
		return
	end
	profile:AddUserId(player.UserId)
	profile:Reconcile()
	Migrations.run(profile.Data)
	profile.OnSessionEnd:Connect(function()
		profiles[player] = nil
		player:Kick("Your data was loaded on another server. Please rejoin.")
	end)
	if player.Parent ~= Players then
		profile:EndSession()
		return
	end
	profiles[player] = profile
end

for _, p in Players:GetPlayers() do task.spawn(onPlayerAdded, p) end
Players.PlayerAdded:Connect(onPlayerAdded)
Players.PlayerRemoving:Connect(function(player)
	local profile = profiles[player]
	if profile then profile:EndSession() end
end)
```

### 3.3 Schema versioning / migration (pattern; code is ours)

```lua
--!strict
local Migrations = {}
local STEPS: { [number]: (data: any) -> () } = {
	[1] = function(d) d.Gems = d.Gems or 0 end,                  -- v1 -> v2
	[2] = function(d) d.Inventory = d.Items or {}; d.Items = nil end, -- v2 -> v3
}
local LATEST = 3
function Migrations.run(data: any)
	data.DataVersion = data.DataVersion or 1
	while data.DataVersion < LATEST do
		STEPS[data.DataVersion](data)
		data.DataVersion += 1
	end
end
return Migrations
```

Rules: never rename/remove a field without a migration step; never reuse a field name for a different
meaning; never change the store name casually (it orphans all existing data); keep a separate store name
for Studio testing if needed.

### 3.4 MemoryStoreService

Short-lived cross-server data: sorted map (leaderboards, auctions), queue (matchmaking), hash map
(general key-value). Quotas: memory 64 KB + 1.2 KB x users; requests 1000 + 120 x concurrent users per minute;
value max 32 KB; max expiration 45 days (3,888,000 s). Always set short expirations, remove processed items,
retry with exponential backoff. Not for permanent player data.

### 3.5 Purchases (ProcessReceipt)

Docs: only one server script may set `MarketplaceService.ProcessReceipt`; return `PurchaseGranted` only
after granting, otherwise `NotProcessedYet` (Roblox retries on next join); `PromptProductPurchaseFinished`
does not mean a purchase succeeded; Roblox keeps no per-user dev-product history, so track it yourself.
ProfileStore docs: call `profile:Save()` for developer product purchases. Cross-game developer product
sales were disabled from 2026-05-30.

```lua
--!strict
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")

local HANDLERS: { [number]: (profile: any) -> () } = {
	[123456] = function(profile) profile.Data.Coins += 100 end, -- product id -> grant
}

MarketplaceService.ProcessReceipt = function(receipt)
	local player = Players:GetPlayerByUserId(receipt.PlayerId)
	local profile = player and DataService:GetProfile(player)
	if not profile or not profile:IsActive() then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	local id = tostring(receipt.PurchaseId)
	if profile.Data.ProcessedPurchases[id] then
		return Enum.ProductPurchaseDecision.PurchaseGranted -- already granted earlier
	end
	local handler = HANDLERS[receipt.ProductId]
	if not handler then
		warn(`[Purchases] unknown product {receipt.ProductId}`)
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	local ok, err = pcall(handler, profile)
	if not ok then
		warn(`[Purchases] grant failed {err}`)
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	profile.Data.ProcessedPurchases[id] = true
	profile:Save()
	return Enum.ProductPurchaseDecision.PurchaseGranted
end
```

Prune old `ProcessedPurchases` entries if the table grows large (keep e.g. the last 100; **UNVERIFIED**
threshold, pick by data size). Game passes: check with `MarketplaceService:UserOwnsGamePassAsync` on the
server (in `pcall`) and handle `PromptGamePassPurchaseFinished` for the in-session grant.

---

## 4. Performance and efficiency

### 4.1 Scheduling

- `task.wait(s)`, `task.spawn(f, ...)`, `task.defer(f, ...)`, `task.delay(s, f, ...)`, `task.cancel(thread)`.
  `task.desynchronize`/`task.synchronize` only under an Actor.
- Globals `wait`, `spawn`, `delay`, `elapsedTime`, `version`, `ypcall`, `stats` are marked deprecated.
- Limit work in per-frame events (PreRender, PreSimulation, PostSimulation, Heartbeat). Reserve them for
  things that truly need every frame (camera). Split big jobs across frames with `task.wait()`.

### 4.2 Event-driven design and cleanup

```lua
--!strict
-- Prefer tags + signals over polling
local CollectionService = game:GetService("CollectionService")
local function setupCoin(part: BasePart) --[[ connect Touched etc. ]] end
for _, inst in CollectionService:GetTagged("Coin") do setupCoin(inst :: BasePart) end
CollectionService:GetInstanceAddedSignal("Coin"):Connect(function(i) setupCoin(i :: BasePart) end)
```

- Every `:Connect` must be disconnected by `:Disconnect()`, by destroying the instance, or by destroying the
  script. Use a cleanup object: **Trove** (Sleitnick RbxUtil), **Janitor**, or **Maid** (**UNVERIFIED**
  current versions; Trove is a solid default). Pattern: one Trove per player/character/round, `trove:Destroy()`
  on removal.
- Player and character objects persist after leaving unless `Workspace.PlayerCharacterDestroyBehavior` is
  enabled or you destroy them on `PlayerRemoving`/`CharacterRemoving` (with `task.defer`). Enable the property.
- Remove player keys from every module-level table on `PlayerRemoving`.
- Memory leak signals: growing `LuaHeap`, growing `InstanceCount`, growing `PlaceScriptMemory`.

### 4.3 Object pooling

```lua
--!strict
local Pool = {}
Pool.__index = Pool
function Pool.new(template: Instance, size: number)
	local self = setmetatable({ free = {} :: { Instance }, template = template }, Pool)
	for _ = 1, size do
		local c = template:Clone(); c.Parent = nil; table.insert(self.free, c)
	end
	return self
end
function Pool:get(): Instance
	return table.remove(self.free) or self.template:Clone()
end
function Pool:release(obj: Instance)
	obj.Parent = nil; table.insert(self.free, obj)
end
return Pool
```
Docs specifically recommend pooling NPC models. (For parts, moving pooled parts far away instead of
reparenting can be cheaper; **UNVERIFIED**, measure.)

### 4.4 Streaming

- `StreamingEnabled` on by default for new places; cannot be set from scripts.
- `StreamingMinRadius` default 64, `StreamingTargetRadius` default 1024 (lower both on heavy maps).
- `StreamOutBehavior`: `LowMemory` (default) or `Opportunistic` (docs recommend for lower memory).
- `Model.ModelStreamingMode`: `Nonatomic` (default), `Atomic` (stream as a unit; `WaitForChild` the model,
  then descendants are present), `Persistent` (always present after `Workspace.PersistentLoaded`; use rarely),
  `PersistentPerPlayer`. Set `Workspace.ModelStreamingBehavior = Improved` (recommended).
- Streamed-out instances are parented to nil (not destroyed); local property changes can be lost; client
  physics only runs in streamed areas. ReplicatedStorage content is not streamed.
- `Player:RequestStreamAroundAsync(position)` before teleporting a player across the map (server side).

### 4.5 Parts, physics, rendering

- Anchor everything that does not need physics.
- Decorative parts: `CanCollide = false`, `CanTouch = false`, `CanQuery = false`.
- `CollisionFidelity`: Box for small/anchored/non-interactive, Box or Hull for small-medium, invisible simple
  parts for large complex collisions. Default/Precise cost much more memory.
- `MeshPart.RenderFidelity = Automatic` (or Performance), not Precise.
- `CastShadow = false` on small/distant/moving parts; fewer lights, smaller ranges.
- Avoid stacked transparent objects (overdraw). Decals/particles batch poorly.
- Reuse identical meshes/textures (same asset ID) so they batch; textures <= 512x512, small UI <= 256x256.
- Static NPCs: `AnimationController` instead of Humanoid; disable unused Humanoid states; animate NPCs on the
  client and only near the player.
- Tweens and VFX on the client; replicate data only when it changes; send deltas, not full inventories.
- Physics stepping: adaptive (default) rather than fixed 240 Hz.

### 4.6 Parallel Luau, native codegen, buffer

- **Actors:** scripts under one Actor run serially with each other; parallelism needs many Actors (docs
  suggest 64+ for raycast validation). `task.desynchronize()` / `ConnectParallel`; no `require` in parallel
  phase; no Instance writes in parallel; `SharedTable` for shared data. Worth it only for heavy independent
  computation (procedural generation, many NPC decisions, mass raycasts). Not for a typical small game.
- **`--!native`** (whole script) or `@native` (one function): helps numeric loops called often; runs natively
  only on servers and Android clients; costs memory and startup; there is a total native-code limit, so do not
  put it everywhere. Annotate `Vector3` parameters. Measure with the Script Profiler before/after.
- **`buffer`** type: compact binary data (good with native code). Use via networking libraries rather than
  hand-written serialization.

### 4.7 Measurement tools and budgets

| Tool | Open |
|---|---|
| Developer Console (logs, memory, network, server jobs) | F9 in game |
| MicroProfiler (per-frame timing, client or server) | Ctrl+Alt+F6 |
| Performance Stats bar | Ctrl+Alt+F7 |
| Debug Stats overlays | Shift+Ctrl+F1..F5 |
| Render Stats | Shift+F2 |
| Network Simulation (latency/loss) | Alt+S in Studio |
| Script Profiler | Developer Console / Studio (**UNVERIFIED** exact menu path) |
| Performance Dashboard (live aggregate) | Creator Dashboard |

Targets: frame < 16.67 ms; server heartbeat capped at 60, check "Steps Per Sec"; server memory < 50% where
server total is about 6.25 GiB + 100 MiB x max players; investigate client crash rate > 2-3%;
`updateInvalidatedFastClusters` > 4 ms = too much avatar invalidation. Measure on a real client and a
low-end phone, not just Studio. Concrete mobile memory ceilings are **UNVERIFIED** (not published in docs).

---

## 5. Deprecated / commonly hallucinated APIs

"Doc" = deprecation confirmed on docs this pass. "Known" = widely documented deprecation not re-fetched
this pass (**UNVERIFIED** this pass, high confidence).

| Old (do not use) | Use instead | Status |
|---|---|---|
| `wait()`, `spawn()`, `delay()` | `task.wait`, `task.spawn`, `task.delay` | Doc |
| `elapsedTime()`, `ypcall`, `version()`, `stats()` | `os.clock()`/`time()`, `pcall`, -, `game:GetService("Stats")` | Doc (replacements Known) |
| `Humanoid:LoadAnimation`, `AnimationController:LoadAnimation` | `Animator:LoadAnimation` (Animator under Humanoid/AnimationController) | Doc (staff post) |
| `Model:SetPrimaryPartCFrame`, `GetPrimaryPartCFrame` | `Model:PivotTo`, `Model:GetPivot` | Doc deprecated; replacement Known |
| `Model:GetModelCFrame`, `GetModelSize` | `Model:GetBoundingBox`, `Model:GetExtentsSize` | Doc deprecated; replacement Known |
| `Model:MakeJoints`, `BreakJoints`, `move`, `moveTo` | `WeldConstraint`s; `PivotTo` / `MoveTo` | Doc deprecated |
| `workspace:FindPartOnRay*` | `workspace:Raycast(origin, direction, RaycastParams)` | Doc deprecated; replacement Known |
| `FindPartsInRegion3*`, `IsRegion3Empty*` | `workspace:GetPartBoundsInBox`, `GetPartBoundsInRadius`, `GetPartsInPart` | Doc deprecated |
| `RaycastFilterType.Blacklist/Whitelist` | `Enum.RaycastFilterType.Exclude/Include` | Known |
| `BodyVelocity`, `BodyPosition`, `BodyGyro`, `BodyForce`, `BodyAngularVelocity` | `LinearVelocity`, `AlignPosition`, `AlignOrientation`, `VectorForce`, `AngularVelocity` | BodyVelocity Doc; others Known |
| `Instance:Remove()` | `Instance:Destroy()` | Known |
| lowercase `:connect`, `:wait`, `:findFirstChild` etc. | `:Connect`, `:Wait`, `:FindFirstChild` | Known |
| `game.Workspace` / `Workspace` global style mixed | `workspace` or `game:GetService("Workspace")` | Style |
| `Players.LocalPlayer:GetMouse()` for input | `UserInputService` / `ContextActionService` / Input Action System | Known (Mouse legacy, not removed) |
| Legacy `Chat` service / `Chatted` customisation | `TextChatService` | Known |
| `RemoteFunction:InvokeClient` | `RemoteEvent:FireClient` | Docs warn against |
| `PromptProductPurchaseFinished` as grant | `MarketplaceService.ProcessReceipt` | Doc |
| `ProfileService` (new projects) | `ProfileStore` | Library docs |
| Knit (new projects) | Plain ModuleScripts + loader | Archived 2024-07-31 |
| TestEZ | Jest Lua (jsdotlua/jest-lua) | TestEZ archived (**UNVERIFIED** community) |
| `tick()` for durations | `os.clock()` (durations), `time()` (server-authority sim), `os.time()` (dates) | `tick` not marked deprecated; Known guidance |
| `getfenv`/`setfenv`, `loadstring` | Don't; ModuleScripts | getfenv disables native codegen (Doc) |
| `DataStore:SetAsync` for player data | `UpdateAsync` via ProfileStore | Best practice |
| Hallucinations to reject: `game:GetService("DataStore")`, `Player:SaveData`, `workspace:FindPartOnRayAsync`, `task.sleep`, `RemoteEvent:InvokeServer` | Real names: `DataStoreService`, ProfileStore, `workspace:Raycast`, `task.wait`, `RemoteFunction:InvokeServer` | Kit rule |

---

## 6. Testing and verification an agent can do

1. **Pure modules + unit tests.** Keep formulas/validation in Instance-free ModuleScripts. Test with Jest Lua
   (Roblox's Jest port; v3 needs `jest.config.lua` and runs inside Roblox; Lune support not confirmed).
   Lighter option: a tiny assertion runner script in `ServerScriptService/Tests` that runs only in Studio
   (`RunService:IsStudio()`) and prints PASS/FAIL. Test edge cases: 0, negative, NaN, huge numbers, wrong
   types, empty strings, missing table fields.
2. **Static checks:** `--!strict` with zero type errors; run `luau-lsp analyze` / Selene / StyLua in the repo
   if the toolchain is set up (**UNVERIFIED** which tools the project will adopt; see tooling research).
3. **Play-test checks (Studio, Start Server + 2 Players):** join, earn, buy, leave, rejoin -> data persists;
   two clients see the same state; leaving mid-action leaves no errors; Output has zero red errors.
4. **Exploit simulation:** from the client command bar in a test, fire each remote with wrong types, NaN,
   huge numbers, other players' instances, and in a fast loop; the server must reject, log once, not crash,
   and not grant anything.
5. **Data safety checks:** test with Studio API access on and a separate test store name; simulate a failed
   load (kick path); check `ProcessReceipt` idempotency by calling the handler twice with the same
   `PurchaseId`.
6. **Performance checks:** open Developer Console memory tab before and after 10 respawns/rounds; LuaHeap
   and InstanceCount must return to baseline. MicroProfiler shows no script spikes over a few ms. Test with
   Network Simulation latency.
7. **What to log:** service start/finish (`[DataService] started`), data load success/failure (userId only),
   every rejected remote (rate-limited per player so logs cannot be flooded), every purchase grant with
   `PurchaseId`, every migration applied. Never log every frame, never log full data tables in production.

---

## Sources

- New type solver general release (staff, 2025-11-20): https://devforum.roblox.com/t/general-release-luau%E2%80%99s-new-type-solver/4084991
- Release notes 2026 (solver fixes): https://create.roblox.com/docs/updates/2026-09-07.md , https://create.roblox.com/docs/updates/2026-08-24.md
- Knit archival: https://github.com/Sleitnick/Knit/blob/main/README.md
- Script types and locations / RunContext: https://create.roblox.com/docs/scripting/locations , https://create.roblox.com/docs/reference/engine/enums/RunContext.md , https://devforum.roblox.com/t/live-script-runcontext/1938784
- Remote events and callbacks: https://create.roblox.com/docs/scripting/events/remote
- Security tactics: https://create.roblox.com/docs/scripting/security/security-tactics
- Server authority model: https://create.roblox.com/docs/projects/server-authority , https://create.roblox.com/docs/reference/engine/enums/AuthorityMode.md
- Zap: https://github.com/red-blox/zap
- Blink: https://devforum.roblox.com/t/blink-an-idl-compiler-written-in-luau-for-roblox-buffer-networking-0111/2959671
- Packet (community comparison claims): https://devforum.roblox.com/t/packet-networking-library/3573907
- DataStore limits: https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits
- ProfileStore API: https://madstudioroblox.github.io/ProfileStore/api
- MemoryStores: https://create.roblox.com/docs/cloud-services/memory-stores
- Developer products / ProcessReceipt: https://create.roblox.com/docs/production/monetization/developer-products
- Improve performance: https://create.roblox.com/docs/performance-optimization/improve
- Identify performance issues: https://create.roblox.com/docs/performance-optimization/identify
- Instance streaming: https://create.roblox.com/docs/workspace/streaming
- Native code generation: https://create.roblox.com/docs/luau/native-code-gen
- Parallel Luau: https://create.roblox.com/docs/scripting/multithreading
- task library: https://create.roblox.com/docs/reference/engine/libraries/task
- Deprecated globals: https://create.roblox.com/docs/reference/engine/globals/RobloxGlobals
- Model (deprecated methods): https://create.roblox.com/docs/reference/engine/classes/Model
- WorldRoot (deprecated ray/region methods): https://create.roblox.com/docs/reference/engine/classes/WorldRoot
- BodyVelocity (deprecated): https://create.roblox.com/docs/reference/engine/classes/BodyVelocity
- LoadAnimation deprecation (staff): https://devforum.roblox.com/t/deprecating-loadanimation-on-humanoid-and-animationcontroller/857129
- Style guide (forum summary): https://devforum.roblox.com/t/roblox-lua-style-guide-keep-code-clean-and-consistent/415376
- Jest Lua / TestEZ migration: https://github.com/jsdotlua/jest-lua , https://jsdotlua.github.io/jest-lua/testez-migration , https://devforum.roblox.com/t/you-yes-you-need-more-tests/3622442
