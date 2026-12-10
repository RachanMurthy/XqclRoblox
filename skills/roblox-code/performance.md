# Performance and efficiency

Sources (seen Dec 2026): `https://create.roblox.com/docs/performance-optimization/improve`,
`https://create.roblox.com/docs/performance-optimization/identify`,
`https://create.roblox.com/docs/workspace/streaming`,
`https://create.roblox.com/docs/luau/native-code-gen`,
`https://create.roblox.com/docs/scripting/multithreading`,
`https://create.roblox.com/docs/reference/engine/libraries/task`.

Many Roblox players play on phones, and a low-end phone is the hardest device to run well on. A
game that stutters there loses those players quickly. Treat efficiency as a requirement of every change: write the
cheap version first, and measure before and after anything heavy.

## Contents
1. Budgets
2. How to measure
3. Scheduling and loops
4. Events and cleanup (leaks)
5. Object pooling
6. Streaming
7. Parts, physics and rendering
8. Network traffic
9. Parallel Luau, native code, buffer
10. Performance check for a change

## 1. Budgets

| What | Budget | Why |
|---|---|---|
| Client frame time | under 16.67 ms (60 FPS), on a low-end phone, not only in Studio | Above it the game stutters |
| Server heartbeat | near 60 steps per second ("Steps Per Sec") | Lower means laggy movement and slow responses for everyone |
| Server memory | under 50% of the server limit (about 6.25 GiB + 100 MiB x max players) | Leaves room for spikes |
| Client crash rate | investigate above 2-3% (Creator Dashboard) | Usually memory on phones |
| `updateInvalidatedFastClusters` | under 4 ms | More means too much avatar change each frame |
| Script spikes (MicroProfiler) | no script spike over a few ms | Spikes are felt as hitches |
| Textures | at most 512x512; small UI images at most 256x256 | Memory on phones |

Roblox does not publish phone memory ceilings (not in the docs as of Dec 2026), so do not quote
a number. Measure memory on a real phone and watch it stay flat over time instead.

## 2. How to measure

| Tool | How to open | Use for |
|---|---|---|
| Developer Console | F9 in a running game | Logs, memory by category, network, server jobs |
| MicroProfiler | Ctrl+Alt+F6 | Per-frame timing on client or server; find spikes |
| Performance Stats bar | Ctrl+Alt+F7 | Quick FPS, memory, network overview |
| Debug Stats overlays | Shift+Ctrl+F1 to F5 | Detailed overlays |
| Render Stats | Shift+F2 | Draw and render cost |
| Network Simulation | Alt+S in Studio | Test with latency and packet loss |
| Script Profiler | Developer Console or Studio (check the identify-performance page for the current path) | Which functions cost the most |
| Performance Dashboard | Creator Dashboard | Live numbers from real players, by device |

What you can do yourself through the Studio MCP during a playtest:
- `execute_luau` (Server or Client) to count things, for example
  `#workspace:GetDescendants()`, the number of entries in your per-player tables, or the number of
  pooled objects. Check the `Stats` service class page for memory readings before using any of its
  members.
- `get_console_output` for your own timing logs (`os.clock()` before and after a heavy function).
- `screen_capture` with the Performance Stats bar open, if the owner has opened it.

What needs the owner: testing on his phone. Give click steps: "Open the Roblox app on your phone,
play the game for two minutes, walk to [place], and tell me if it ever stutters or gets hot."
For numbers from his phone, look up on the identify-performance page how to open the Developer
Console on a phone and give him those steps.

## 3. Scheduling and loops

- `task.wait(s)`, `task.spawn(f, ...)`, `task.defer(f, ...)`, `task.delay(s, f, ...)`,
  `task.cancel(thread)`. `task.desynchronize` and `task.synchronize` only under an Actor.
- Keep per-frame events (PreRender, PreSimulation, PostSimulation, Heartbeat) for things that
  truly change every frame, like the camera. When you do use one, use its `dt` argument for
  movement and keep the body tiny.
- Split a big job across frames with `task.wait()` between chunks instead of freezing one frame.
- A timer (`task.delay`, a single loop with `task.wait(1)` for a round clock) is fine; one loop
  per object is not.

## 4. Events and cleanup (leaks)

Prefer tags and signals over polling:

```lua
--!strict
local CollectionService = game:GetService("CollectionService")
local function setupCoin(part: BasePart)
	-- connect Touched etc., owned by a cleanup object for this part
end
for _, inst in CollectionService:GetTagged("Coin") do setupCoin(inst :: BasePart) end
CollectionService:GetInstanceAddedSignal("Coin"):Connect(function(i) setupCoin(i :: BasePart) end)
```

- Every `:Connect` is ended by `:Disconnect()`, by destroying its instance, or by destroying the
  script. Use one cleanup object per player, character or round. Trove (Sleitnick's RbxUtil) is a
  solid default; Janitor and Maid are alternatives (current versions not confirmed; check before
  adding). Call `trove:Destroy()` when the player, character or round ends.
- Player and character objects stay in memory after leaving unless
  `Workspace.PlayerCharacterDestroyBehavior` is enabled or you destroy them yourself on
  `PlayerRemoving` or `CharacterRemoving` (with `task.defer`). Enable the property.
- Remove the player's key from every module-level table on `PlayerRemoving`.
- Leak signs in the Developer Console memory tab: `LuaHeap`, `InstanceCount` or
  `PlaceScriptMemory` that keep growing round after round.

## 5. Object pooling

For anything created often: projectiles, hit effects, coins, NPCs (the docs recommend pooling NPC
models).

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

Reset an object's state (position, transparency, attributes) when you take it from the pool.
For parts, moving pooled parts far away instead of reparenting may be cheaper; that is not
confirmed, so measure both if it matters.

## 6. Streaming

- `StreamingEnabled` is on by default for new places and cannot be set from scripts. Keep it on;
  it is what lets big maps run on phones.
- `StreamingMinRadius` defaults to 64 and `StreamingTargetRadius` to 1024; lower both on heavy
  maps.
- `StreamOutBehavior`: `LowMemory` (default) or `Opportunistic` (the docs recommend it for lower
  memory).
- `Model.ModelStreamingMode`: `Nonatomic` (default), `Atomic` (streams as one unit:
  `WaitForChild` the model and its descendants are there), `Persistent` (always present; use
  rarely), `PersistentPerPlayer`. Set `Workspace.ModelStreamingBehavior` to `Improved`.
- Streamed-out instances are parented to nil, not destroyed; client-side property changes on them
  can be lost; client physics only runs in streamed areas. ReplicatedStorage is not streamed.
- Before teleporting a player across the map, call `Player:RequestStreamAroundAsync(position)` on
  the server.
- Client code always nil-checks parts it did not create.

## 7. Parts, physics and rendering

- Anchor everything that does not need physics.
- Decorative parts: `CanCollide = false`, `CanTouch = false`, `CanQuery = false`.
- `CollisionFidelity`: Box for small, anchored, non-interactive meshes; Box or Hull for small and
  medium ones; invisible simple parts for big complex collisions. Default and Precise cost much
  more memory.
- `MeshPart.RenderFidelity = Automatic` (or Performance), not Precise.
- `CastShadow = false` on small, distant or moving parts. Fewer lights, smaller light ranges.
- Avoid stacks of transparent objects (overdraw). Decals and particles batch poorly; use them with
  care on phones.
- Reuse the same mesh and texture asset ids so they batch.
- Static NPCs: `AnimationController` instead of Humanoid; disable Humanoid states you do not use;
  animate NPCs on the client and only near the player.
- Physics stepping: keep adaptive (the default), not fixed 240 Hz.

## 8. Network traffic

- Effects, tweens and sounds run on the client. The server sends the state change once.
- Replicate only when a value changes, and send deltas (`{ Coins = 120 }`), not the whole
  inventory.
- Check the Developer Console network tab during a busy moment. If bandwidth is a measured
  problem, see networking-security.md, section 8.

## 9. Parallel Luau, native code, buffer

All three are opt-in, used only after the Script Profiler or MicroProfiler shows a hot spot.

- **Parallel Luau (Actors):** scripts under one Actor run one after another; real parallelism
  needs many Actors (the docs suggest 64 or more for raycast validation). In the parallel phase
  there is no `require` and no instance writes; share data with `SharedTable`. Worth it only for
  heavy independent work (procedural generation, many NPC decisions, mass raycasts).
- **`--!native`** (whole script) or `@native` (one function): speeds up numeric loops that run
  often. It runs natively only on servers and Android clients, costs memory and startup time, and
  there is a total limit, so never put it everywhere. `getfenv` and `setfenv` turn it off.
  Measure before and after.
- **`buffer`:** compact binary data; use it through a networking library, not hand-written.

## 10. Performance check for a change

Before calling a change done, check what applies:

- [ ] No new per-frame loop, or the one added is tiny and truly per-frame.
- [ ] Every new connection has a cleanup owner; per-player entries cleared on leave.
- [ ] Objects created often are pooled.
- [ ] New static parts anchored, decorative flags off, fidelity set.
- [ ] Client code nil-checks streamed parts.
- [ ] Server sends only changes.
- [ ] For heavy features: Developer Console memory before and after 10 rounds or respawns returns
      to its baseline, and the MicroProfiler shows no new script spike.
- [ ] For anything big (new map, many effects): the owner tries it on his phone.
