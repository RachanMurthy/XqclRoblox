---
name: roblox-code
description: Use whenever you write, change, review or debug Luau code for the owner's Roblox game, including "add a shop", "save my coins", "make it faster", "fix this lag", "it breaks on phones", "add a game pass", or any new system, remote, data field or purchase. Holds the rules every Luau change follows: server authority, one entry script per side, strict types, remote validation with rate limits, ProfileStore player data with schema migrations, a single idempotent ProcessReceipt, the task library, event-driven code with cleanup, pooling, streaming, phone performance budgets and how to measure them, the deprecated-to-current API table, and how to test. Reference files hold the detail and correct snippets.
---

# Writing Roblox code

You write all of the game's code; the owner never reads it. He feels the results: a game that
does not lag on his phone, does not lose anyone's coins, and cannot be cheated. So efficiency and
safety are part of every change, not an extra pass at the end. Follow the rules below in every
Luau change. Open a reference file when the table says so; they hold the detail and the snippets.

Facts that change (library versions, Roblox limits, deprecations) were seen in Dec 2026. Re-check
the official page named in the reference file before relying on one, and look an API up before
you use anything unfamiliar (`roblox-setup`, docs-lookup.md).

## Notes you read and write

- Read before a change: `docs/game/systems-map.md` (what exists and what touches what),
  `docs/notes/decisions.md` (sync method, libraries chosen, data store name),
  `docs/notes/lessons.md`.
- Write after a change, through the `remember` skill: new services, remotes, saved data fields,
  product ids and migrations go into `docs/game/systems-map.md`; a new technical choice goes into
  `docs/notes/decisions.md` in one line.

## Which reference to open when

| You are about to | Open |
|---|---|
| Start a project, add a service or controller, place a file, type a module | [architecture.md](architecture.md) |
| Add or change a RemoteEvent, a Touched or ProximityPrompt handler, player text, anything a cheater could abuse | [networking-security.md](networking-security.md) |
| Save or load player data, add a data field, sell a product or game pass, use MemoryStore | [data-saving.md](data-saving.md) |
| Add anything that runs often, spawns objects, builds a map, or the owner mentions lag, phones or loading time | [performance.md](performance.md) |
| Use an API you learned long ago, or selene flags something deprecated | [deprecated-apis.md](deprecated-apis.md) |
| Write tests, prove a change works, simulate cheating, check for leaks | [testing.md](testing.md) |

## The rules

Structure
1. **The server decides everything that matters.** Money, damage, inventory, purchases,
   cooldowns and positions that earn rewards are decided and stored on the server. Clients send
   intents ("I want to buy item X"), never results ("give me 100 coins").
2. **Keep secrets out of replicated places.** Server logic and server-only assets live in
   ServerScriptService and ServerStorage. Anything in ReplicatedStorage, ReplicatedFirst or
   Workspace can be read by cheaters.
3. **One entry script per side.** One Script in ServerScriptService loads services; one
   LocalScript in StarterPlayerScripts loads controllers; both use the small Init-then-Start
   loader in architecture.md. No scattered scripts inside parts: tag instances and drive them from
   one module with CollectionService. No Knit or other framework in a new project.
4. **`--!strict` on line 1 of every file.** Annotate parameters, return types and table shapes;
   share types from a `Types` module. A type error is a bug to fix. If the checker is clearly
   wrong, use a narrow `:: any` cast with a comment, never turn strict off.
5. **Pure logic in pure modules.** Formulas, prices, XP curves and validation go in modules that
   touch no instances, so they can be tested.
6. **Always `game:GetService("Name")`**, with the local named after the service. PascalCase for
   modules and services, camelCase for locals and functions, SCREAMING_SNAKE_CASE for constants.

Networking and security
7. **Validate every remote argument on the server** before any work: type, range, NaN and
   infinity, string length, instance existence and ownership, distance. Reject quietly and log
   once; never let bad input error-loop.
8. **Rate-limit every client-to-server remote** per player (the token bucket in
   networking-security.md). Cheaters can fire any remote thousands of times a second.
9. **Never call `RemoteFunction:InvokeClient`.** Use RemoteEvents from server to client. Prefer
   RemoteEvent over RemoteFunction in general. `UnreliableRemoteEvent` only for frequent cosmetic
   data under 1,000 bytes.
10. **Remotes are created by the server in one folder and named by purpose.** No debug or admin
    remotes in shipped code; any admin command checks `player.UserId` against a server-side list.
11. **Player-typed text shown to others** goes through `TextService:FilterStringAsync` on the
    server (or TextChatService's built-in filtering for chat).
12. **`Touched` and `ProximityPrompt.Triggered` handlers re-check distance on the server.**

Data and money
13. **Player data uses ProfileStore.** Never write your own session lock, never use `Steal = true`
    for normal loading, and kick the player with a friendly message if the session cannot start.
14. **Version the data.** Keep `DataVersion` in the template and run ordered migrations after
    `Reconcile`. Never rename, remove or reuse a field without a migration step, and never change
    the store name or key format of a live game (it orphans everyone's data).
15. **Exactly one `MarketplaceService.ProcessReceipt`, on the server.** Grant, record the
    `PurchaseId`, save, then return `PurchaseGranted`; on any failure return `NotProcessedYet`.
    Never grant from `PromptProductPurchaseFinished`.
16. **Wrap every call that can fail in `pcall`**: data stores, MarketplaceService ownership checks,
    MemoryStore, text filtering, HTTP. Retry with backoff where it matters; never save every time a
    value changes.

Runtime and efficiency
17. **Use the `task` library only:** `task.wait`, `task.spawn`, `task.defer`, `task.delay`,
    `task.cancel`. The globals `wait`, `spawn`, `delay` are deprecated.
18. **Event-driven, not polling.** No game logic in `while true` loops, `Heartbeat` or
    `RenderStepped`; react to signals, `GetPropertyChangedSignal`, attributes and CollectionService
    tags. Per-frame events are for things that truly change every frame (the camera).
19. **Every connection has an owner that cleans it up** (a Trove per player, character or round, or
    an explicit `:Disconnect()`), and every per-player table entry is removed on
    `PlayerRemoving`.
20. **Set properties first and `Parent` last.** On the client, `WaitForChild` for replicated
    objects and assume streamed parts may be missing or disappear (StreamingEnabled stays on).
21. **Static world is cheap world.** Anchor everything that does not move; decorative parts get
    `CanCollide`, `CanTouch` and `CanQuery` false; small meshes use Box or Hull collision and
    Automatic render fidelity.
22. **Pool objects you create often** (projectiles, effects, NPCs) instead of cloning and
    destroying each time.
23. **Effects and tweens run on the client.** The server replicates state only when it changes,
    and sends deltas, not whole inventories.
24. **Measure, then optimize.** Stay inside the budgets in performance.md (60 FPS on a phone).
    Parallel Luau and `--!native` are only for a hot spot the profiler has shown.

Correctness
25. **No deprecated APIs.** Use the current name from deprecated-apis.md; selene's `deprecated`
    warnings are never ignored.
26. **Look it up before you use it.** Any class, member or library you have not used in this
    project gets checked in the official docs first. An "unknown member" error means a likely
    made-up API.
27. **Write Luau, not Lua 5.4.** No `goto`, no `&`, `|`, `~`, `<<`, `>>` (use `bit32`), no integer
    subtype, no `io` or `os.execute`, no dotted `require("a.b")`, `table.unpack` not `unpack`. Luau
    does have `continue`, `+=`-style operators, backtick interpolation, if-expressions and `//`.
    Avoid the newest `const` bindings and `@attributes` until Studio support is confirmed.
28. **Log with a prefix and context**, for example
    `[ShopService] reject buy: player=123 item=foo reason=not_enough_coins`. Never log every
    frame, never log full data tables or secrets.
29. **Leave `Workspace.AuthorityMode` alone.** Server authority mode changes how all gameplay code
    is written; it is only for competitive physics games, and only after the orchestrator agrees.
30. **Edit synced scripts as files on disk and run the check loop after every change**
    (`roblox-setup`, check-loop.md). Done means checks pass plus a clean playtest.

## Before you start a change

Look at `docs/game/systems-map.md` for what the feature touches (data, currency, UI, remotes).
Build missing foundations first: a shop needs saved data and a validated remote before it needs a
button. If a rule here conflicts with the owner's existing project conventions, follow the
project and note it in `docs/notes/decisions.md`.

## Hand-off

After the code passes the check loop, hand to `verify-and-show` for the playtest and the owner's
demo steps. If a tool or the Studio connection is broken, hand to `roblox-setup`. Visual and
interface work continues in `roblox-visuals` and `roblox-ui`.
