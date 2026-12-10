# Saving data and selling things

Sources (seen Dec 2026): `https://madstudioroblox.github.io/ProfileStore/api`,
`https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits`,
`https://create.roblox.com/docs/cloud-services/memory-stores`,
`https://create.roblox.com/docs/production/monetization/developer-products`.

Losing a player's progress or a paid purchase is the worst bug this game can have. Follow these
patterns exactly.

## Contents
1. ProfileStore: getting it
2. The template
3. Loading and releasing profiles
4. Migrations
5. Developer products: ProcessReceipt
6. Game passes
7. Data store limits and rules
8. MemoryStoreService
9. Testing data safely

## 1. ProfileStore: getting it

ProfileStore (MAD Studio) is the successor to ProfileService. It autosaves and handles session
locking (one server owns a player's data at a time). Use it for all player data in a new game.

Check this first: how ProfileStore is distributed today. Get it from its official docs at
`https://madstudioroblox.github.io/ProfileStore/` (not from a Creator Store copy, which could be
tampered with). Put the module at `src/server/Packages/ProfileStore.luau` (or the folder form the
docs give), so it maps to `ServerScriptService.Server.Packages.ProfileStore`, and exclude that
folder from stylua, selene and luau-lsp (`roblox-setup`, config-files.md). Record the version in
`docs/notes/decisions.md`.

API seen Dec 2026: `ProfileStore.New(storeName, template)`, `store:StartSessionAsync(key,
{ Cancel = fn })` returning a profile or nil, `profile.Data`, `profile:IsActive()`,
`profile:Reconcile()` (fills missing fields from the template), `profile:EndSession()`,
`profile:AddUserId(userId)` (for data-deletion requests), `profile.OnSessionEnd`,
`profile:Save()` (one immediate save; use after purchases), `profile.LastSavedData`,
`profile.OnAfterSave`, `profile:MessageHandler`. Re-check the API page before using a member not
shown in the snippets below.

## 2. The template

```lua
--!strict
-- src/server/Services/DataTemplate.luau
return {
	DataVersion = 1,
	Coins = 0,
	Inventory = {},
	ProcessedPurchases = {},
}
```

The template is copied only for brand-new players. Existing players get new fields through
`Reconcile` and changed fields through migrations.

## 3. Loading and releasing profiles

Key format: `User_<UserId>`, following Roblox's best-practices file. If the owner's game is already
live with another key format, keep the existing one forever.

```lua
--!strict
-- src/server/Services/DataService.luau
local Players = game:GetService("Players")
local ServerScriptService = game:GetService("ServerScriptService")
local ProfileStore = require(ServerScriptService.Server.Packages.ProfileStore)
local Template = require(script.Parent.DataTemplate)
local Migrations = require(script.Parent.DataMigrations)

local DataService = {}
local store = ProfileStore.New("PlayerData_v1", Template)
local profiles: { [Player]: any } = {}

local function onPlayerAdded(player: Player)
	local profile = store:StartSessionAsync(`User_{player.UserId}`, {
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
	print(`[DataService] loaded user={player.UserId}`)
end

function DataService:GetProfile(player: Player): any?
	return profiles[player]
end

function DataService:Start()
	for _, p in Players:GetPlayers() do task.spawn(onPlayerAdded, p) end
	Players.PlayerAdded:Connect(onPlayerAdded)
	Players.PlayerRemoving:Connect(function(player)
		local profile = profiles[player]
		if profile then profile:EndSession() end
	end)
end

return DataService
```

Rules:
- Never use `Steal = true` for normal loading (the library says "DO NOT USE"; debug only).
- Never write your own session lock or save loop; ProfileStore does both.
- Other services read and change data only through DataService (for example
  `DataService:AddCoins(player, amount)`), so every change goes through one place that validates
  it.
- Tell the client about data changes through a RemoteEvent when values change, not every frame.

## 4. Migrations

```lua
--!strict
-- src/server/Services/DataMigrations.luau
local Migrations = {}
local STEPS: { [number]: (data: any) -> () } = {
	[1] = function(d) d.Gems = d.Gems or 0 end, -- v1 -> v2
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

When you add a step, also raise `DataVersion` in the template to `LATEST`, so new players do not
run old steps. Careful with a live game whose saved data never had `DataVersion`: `Reconcile`
would copy the template's latest number into old profiles and skip their migrations. In that case
read the version before `Reconcile` (treat missing as 1), then reconcile, then migrate from the
number you read. Log every migration applied (`[DataService] migrated user=123 to v3`).

Never rename or remove a field without a step. Never reuse a field name for a different meaning.
Never change the store name casually: it orphans all existing data. Use a separate store name for
Studio testing if you need a clean slate.

## 5. Developer products: ProcessReceipt

Only one server script may set `MarketplaceService.ProcessReceipt`. Return `PurchaseGranted` only
after granting; otherwise `NotProcessedYet`, and Roblox retries when the player next joins.
`PromptProductPurchaseFinished` does not mean the purchase succeeded. Roblox keeps no per-player
product history, so record each `PurchaseId` yourself.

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
	print(`[Purchases] granted product={receipt.ProductId} purchase={id}`)
	return Enum.ProductPurchaseDecision.PurchaseGranted
end
```

- Put this in one service (for example `PurchaseService`) that starts after DataService.
- If `ProcessedPurchases` grows large, prune the oldest entries (keeping the last 100 is a
  reasonable starting point; this number is not from Roblox, choose by data size).
- Product ids and prices are created by the owner on the Creator Dashboard. Ask him for the ids;
  never invent them. Cross-game developer product sales were disabled from 2026-05-30.

## 6. Game passes

Check ownership on the server with `MarketplaceService:UserOwnsGamePassAsync` inside `pcall`
(on join, and cache the result). Handle `PromptGamePassPurchaseFinished` on the server for the
grant during the same session. Never trust the client's word that it owns a pass.

## 7. Data store limits and rules

Per server, per minute (`n` = players in the server), seen Dec 2026:

| Request | Standard | Ordered |
|---|---|---|
| Read | 60 + n x 40 | 60 + n x 40 |
| Write | 60 + n x 40 | 30 + n x 5 |
| List | 5 + n x 2 | 5 + n x 2 |
| Remove | 60 + n x 40 | 30 + n x 5 |

Also: experience-wide budgets shared by all servers; `UpdateAsync` uses both read and write
budget; values up to 4,194,304 characters per key; names up to 50 characters; each request queue
holds 30 requests. Studio has separate, possibly lower limits.

Rules (ProfileStore follows them for you): `UpdateAsync` not `SetAsync` for player data; `pcall`
every call; retry with backoff; save on leave and on shutdown; never save on every change. If you
use a data store directly (for a global setting), follow the same rules.

## 8. MemoryStoreService

Short-lived data shared across servers: sorted maps (leaderboards, auctions), queues
(matchmaking), hash maps. Quotas seen Dec 2026: memory 64 KB + 1.2 KB per user; 1,000 + 120 per
concurrent user requests per minute; values up to 32 KB; expiry at most 45 days. Always set short
expirations, remove processed items, retry with backoff. Never use it for permanent player data.

## 9. Testing data safely

- Studio needs API access to data stores turned on in the game settings (the exact setting name
  was not confirmed; look it up on the data stores docs page and give the owner click steps).
- Use a separate store name for Studio tests if you are changing the schema.
- Test the kick path (session cannot start) and run `ProcessReceipt` twice with the same
  `PurchaseId`: the second call must grant nothing. Details in testing.md.
