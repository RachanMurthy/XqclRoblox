# Networking and security

Sources (seen Dec 2026): `https://create.roblox.com/docs/scripting/events/remote`,
`https://create.roblox.com/docs/scripting/security/security-tactics`,
`https://create.roblox.com/docs/projects/server-authority`.

## Contents
1. What a cheater can do
2. Which remote type
3. What survives the trip
4. The Guard module (validation and rate limit)
5. Using it in a service
6. Creating remotes
7. Exploit-resistance checklist
8. Networking libraries
9. Server authority mode

## 1. What a cheater can do

A cheater can fire any RemoteEvent or RemoteFunction at any rate with any arguments. Only the
first `player` argument on the server is trustworthy (the server fills it in). They can take
physics ownership of their character and of unanchored parts they own, trigger `Touched` and
`ProximityPrompt` from any distance, and change anything in their own copy of the game.

For every feature, ask:
- What is the worst outcome if any value is sent for any parameter?
- What happens at 1,000 or more calls per second?
- Can it ruin another player's game?
- What is the worst-case server cost?

## 2. Which remote type

| Type | Use for | Notes |
|---|---|---|
| `RemoteEvent` | Almost everything | One-way, reliable, ordered |
| `UnreliableRemoteEvent` | Frequent cosmetic, replaceable data (look direction, effects) | May drop or reorder; payloads over 1,000 bytes may be dropped; dropped if nothing is connected; add a sequence number and ignore older ones |
| `RemoteFunction` | The client asks the server for a value (`InvokeServer`) | Only the last callback assigned runs. Never `InvokeClient`: if the client errors, leaves or never answers, the server errors or waits forever |

## 3. What survives the trip

Arguments are copied. Functions arrive as nil. Metatables are lost. Do not mix number and string
keys or leave nil holes in arrays. Non-string keys become strings. Instances the other side cannot
see (in ServerStorage, or created by a LocalScript) arrive as nil. Design payloads as plain data:
ids, numbers, short strings.

## 4. The Guard module (validation and rate limit)

Roblox's page gives principles, not code; this is the kit's standard pattern. It lives on the
server only.

```lua
--!strict
-- src/server/Util/Guard.luau
local Players = game:GetService("Players")

local Guard = {}

function Guard.isFiniteNumber(v: unknown, min: number, max: number): boolean
	return typeof(v) == "number" and v == v -- v == v is false only for NaN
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

Players.PlayerRemoving:Connect(function(p) buckets[p] = nil end)

return Guard
```

Note: one bucket per player is shared by all remotes that call `Guard.allow`. If one remote is
fired much more often than others (for example aiming), give it its own bucket table so it cannot
starve the shop.

Instance arguments need more than a type check:

```lua
local function isUsablePart(player: Player, v: unknown, maxDistance: number): boolean
	if typeof(v) ~= "Instance" or not v:IsA("BasePart") then return false end
	if not v:IsDescendantOf(workspace) then return false end
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then return false end
	return (root.Position - v.Position).Magnitude <= maxDistance
end
```

Also check that this player is allowed to use that instance (it is theirs, or public).

## 5. Using it in a service

```lua
-- In ShopService:Start()
BuyItem.OnServerEvent:Connect(function(player: Player, itemId: unknown)
	if not Guard.allow(player, 2, 5) then return end
	if not Guard.isShortString(itemId, 40) then return end
	local item = ItemConfig[itemId :: string]
	if not item then return end
	-- the price comes from server config, never from the client
	-- check distance to the shop if the design requires it
	ShopService:TryBuy(player, item)
end)
```

Rejections log once per player per reason (or rate-limit the log), so a cheater cannot flood the
output: `[ShopService] reject buy: player=123 reason=bad_item`.

## 6. Creating remotes

- The server creates every remote at startup, in one folder (for example
  `ReplicatedStorage.Remotes`), named by purpose (`BuyItem`, `EquipPet`), using names from
  `src/shared/Net/`.
- The client waits for them with `WaitForChild`.
- One remote per purpose. Do not build a single "DoAnything" remote that takes an action name and
  arbitrary arguments.
- No debug, test or admin remotes in shipped code. An admin command checks `player.UserId`
  against a list kept on the server.

## 7. Exploit-resistance checklist

Run through this for every change that adds or touches a remote or a trigger:

- [ ] Every `OnServerEvent` and `OnServerInvoke` checks type, range and rate before any work.
- [ ] Prices, damage, rewards and cooldowns come from server config, never from arguments.
- [ ] Instance arguments: `typeof`, `IsA`, `IsDescendantOf(workspace)`, permission, distance.
- [ ] Hits and damage are decided or re-checked on the server (raycast or distance check).
- [ ] `Touched` and `ProximityPrompt.Triggered` handlers re-check distance on the server.
- [ ] Player-typed text shown to others goes through `TextService:FilterStringAsync` on the
      server (in `pcall`), or TextChatService's built-in filtering for chat.
- [ ] If the game rewards position, the server sanity-checks speed and teleports.
- [ ] Remotes live in one known folder, created by the server, named by purpose.
- [ ] No admin or debug remotes shipped.
- [ ] Do not use `SetNetworkOwner` as anti-cheat (Roblox best practices, Dec 2026).

## 8. Networking libraries

Default: plain RemoteEvents plus the Guard module. Easiest to read and debug.

Only if the Developer Console network tab shows bandwidth is a real, measured problem, switch to
a typed IDL compiler that generates validated, packed remotes: **Blink** (DevForum thread shows
v0.18.5) or **Zap** (red-blox; its README says it is being rewritten, 0.6.x maintained on a
branch). Status seen Dec 2026; check both before choosing, and record the choice in
`docs/notes/decisions.md`. ByteNet, Packet, Warp and others are community options with
author-reported benchmarks; not the default. Never hand-write `buffer` serialization for remotes.

## 9. Server authority mode

`Workspace.AuthorityMode = Enum.AuthorityMode.Server` gives server authority with client
prediction and rollback. It requires several other settings (next-generation replication, the
Input Action System, deferred signals, fixed simulation, StreamingEnabled), moves gameplay code
into `RunService:BindToSimulation()` with restricted APIs, and does not fully support Tools. It
suits competitive shooters, racing, sports and combat games. Leave it off for casual, simulator,
tycoon or obby games, and propose it to the orchestrator only for a competitive physics game.
Read `https://create.roblox.com/docs/projects/server-authority` before any work on it.
