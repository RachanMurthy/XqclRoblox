---
paths:
  - "**/*.luau"
  - "**/*.lua"
---
# Luau code rules

Short rules for every Luau file. The reasons and the patterns are in the skill
`roblox-kit:roblox-code`; read it before writing networking, saving, purchases or performance code.

1. The server is the only source of truth. Money, damage, inventory, purchases, cooldowns and
   positions that matter are decided and stored on the server. Clients send intents ("buy item
   X"), never results ("give me 100 coins").
2. Server logic and data live in `ServerScriptService` and `ServerStorage`. Nothing secret goes in
   `ReplicatedStorage`, `ReplicatedFirst` or `Workspace`, because exploiters can read everything
   replicated to them.
3. One entry point per side: one `Script` in `ServerScriptService` and one `LocalScript` in
   `StarterPlayerScripts`, each requiring ModuleScripts (services on the server, controllers on the
   client) in a fixed order with Init then Start. No scattered scripts, and no Knit for new projects
   (it is archived). If the project already uses a framework or layout, follow it.
4. Every file starts with `--!strict`. Annotate parameters and return types and share types from a
   `Types` module. Treat type errors as bugs.
5. Validate every remote argument on the server: type, range, NaN and infinity, string length,
   instance existence and ownership, distance, cooldown. Reject bad input quietly and log it.
6. Rate-limit every client-to-server remote per player.
7. Never call `RemoteFunction:InvokeClient`; a client that errors or leaves makes the server hang.
   Use RemoteEvents for server-to-client messages.
8. Player data uses ProfileStore. Never write your own session lock. If a session cannot start,
   kick the player with a friendly message. Keep a `DataVersion` and run ordered migrations on load.
9. Purchases: exactly one `MarketplaceService.ProcessReceipt` callback, on the server. Grant, save,
   then return `PurchaseGranted`; on any failure return `NotProcessedYet`. Record the `PurchaseId`
   so a purchase is never granted twice.
10. Use the `task` library (`task.wait`, `task.spawn`, `task.defer`, `task.delay`), never the old
    `wait`, `spawn` or `delay` globals.
11. Event-driven, not polling: no game logic in `Heartbeat`, `RenderStepped` or `while true` loops.
    Use signals, attributes and `CollectionService` tags.
12. Every connection has an owner that cleans it up, and per-player tables are cleared on
    `PlayerRemoving`.
13. Assume streaming is on: parts may not exist yet or may disappear on the client. Use
    `WaitForChild`, tags and nil checks.
14. Anchor everything static; turn off `CanCollide`, `CanTouch` and `CanQuery` on decoration; pool
    objects that are created often (projectiles, effects) instead of cloning and destroying them.
15. Visual effects and tweens run on the client; the server only replicates state changes.
16. Put formulas (prices, damage, XP curves, validation) in pure ModuleScripts that do not touch
    Instances, so they can be tested.
17. Never use deprecated APIs: `Animator:LoadAnimation` not `Humanoid:LoadAnimation`, `PivotTo` not
    `SetPrimaryPartCFrame`, `workspace:Raycast` not `FindPartOnRay`, `LinearVelocity` not
    `BodyVelocity`.
18. Log with a prefix and context (`[ShopService] reject buy: player=123 reason=not_enough_coins`);
    never log every frame and never log secrets.
19. Parallel Luau and `--!native` are only for hot spots the profiler has shown.
