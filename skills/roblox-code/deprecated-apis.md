# Deprecated and commonly made-up APIs

Seen Dec 2026. Roblox deprecates more every few months: check
`https://create.roblox.com/docs/reference/engine/deprecated.md` whenever you reach for an API you
learned long ago. selene's `deprecated` lint catches many of these; never silence it.

"Docs" means the deprecation was confirmed on the official docs. "Known" means it is widely
documented but was not re-checked this time; still treat it as a rule.

## Old to new

| Old (do not use) | Use instead | Status |
|---|---|---|
| `wait()`, `spawn()`, `delay()` | `task.wait`, `task.spawn`, `task.delay` | Docs |
| `elapsedTime()`, `ypcall`, `version()`, `stats()` | `os.clock()` or `time()`, `pcall`, (none), `game:GetService("Stats")` | Docs (replacements Known) |
| `Humanoid:LoadAnimation`, `AnimationController:LoadAnimation` | `Animator:LoadAnimation` (the Animator under the Humanoid or AnimationController) | Docs |
| `Model:SetPrimaryPartCFrame`, `GetPrimaryPartCFrame` | `Model:PivotTo`, `Model:GetPivot` | Docs; replacement Known |
| `Model:GetModelCFrame`, `GetModelSize` | `Model:GetBoundingBox`, `Model:GetExtentsSize` | Docs; replacement Known |
| `Model:MakeJoints`, `BreakJoints`, `move`, `moveTo` | `WeldConstraint`s; `PivotTo` or `MoveTo` | Docs |
| `workspace:FindPartOnRay` and variants | `workspace:Raycast(origin, direction, RaycastParams)` | Docs; replacement Known |
| `FindPartsInRegion3` and variants, `IsRegion3Empty` | `workspace:GetPartBoundsInBox`, `GetPartBoundsInRadius`, `GetPartsInPart` | Docs |
| `Enum.RaycastFilterType.Blacklist` / `Whitelist` | `Enum.RaycastFilterType.Exclude` / `Include` | Known |
| `BodyVelocity`, `BodyPosition`, `BodyGyro`, `BodyForce`, `BodyAngularVelocity` | `LinearVelocity`, `AlignPosition`, `AlignOrientation`, `VectorForce`, `AngularVelocity` | BodyVelocity Docs; others Known |
| `Instance:Remove()` | `Instance:Destroy()` | Known |
| lowercase `:connect`, `:wait`, `:clone`, `:findFirstChild`, `:getChildren`, `.className`, `.children` | `:Connect`, `:Wait`, `:Clone`, `:FindFirstChild`, `:GetChildren`, `.ClassName`, `:GetChildren()` | Known |
| lowercase body-mover properties (`velocity`, `maxForce`, `cframe`) | the PascalCase properties on the current constraint classes | Docs |
| `table.getn`, `table.foreach`, `table.foreachi`, `unpack` | `#t`, a `for k, v in t` loop, `table.unpack` | Docs |
| `game.workspace`, `game.Workspace` mixed styles | `workspace` or `game:GetService("Workspace")` | Style |
| `Players.LocalPlayer:GetMouse()` for input | `UserInputService` or the Input Action System (`ContextActionService` is being replaced too) | Known (Mouse is legacy, not removed) |
| `UserInputService.TouchEnabled` to detect phones | `UserInputService.PreferredInput` | Roblox best practices |
| Legacy `Chat` service and `Chatted` customisation | `TextChatService` | Known |
| `RemoteFunction:InvokeClient` | `RemoteEvent:FireClient` | Docs warn against it |
| Granting in `PromptProductPurchaseFinished` | `MarketplaceService.ProcessReceipt` | Docs |
| `DataStore:SetAsync` for player data | `UpdateAsync`, through ProfileStore | Best practice |
| ProfileService (new projects) | ProfileStore | Library docs |
| Knit (new projects) | Plain ModuleScripts and the loader in architecture.md | Archived 2024-07-31 |
| TestEZ | Jest-Lua (`jsdotlua/jest-lua`) | Community view, not confirmed |
| `tick()` for durations | `os.clock()` for durations, `os.time()` for dates, `time()` in server-authority simulation | `tick` is not marked deprecated; guidance Known |
| `getfenv`, `setfenv`, `loadstring` | ModuleScripts; never load code from strings | `getfenv` turns off native code (Docs) |
| `SetNetworkOwner` as anti-cheat | Server-side checks (networking-security.md) | Roblox best practices |

## Made-up names to reject

These do not exist. If you see yourself writing one, stop and look up the real API.

| Made up | Real |
|---|---|
| `game:GetService("DataStore")` | `game:GetService("DataStoreService")` |
| `Player:SaveData` | ProfileStore (data-saving.md) |
| `workspace:FindPartOnRayAsync` | `workspace:Raycast` |
| `task.sleep` | `task.wait` |
| `RemoteEvent:InvokeServer` | `RemoteFunction:InvokeServer` (or `RemoteEvent:FireServer`) |

## Lua habits that fail in Luau

- No `goto` or labels, no `<const>` or `<close>` attributes.
- No `&`, `|`, `~`, `<<`, `>>`: use `bit32.band`, `bit32.bor`, `bit32.bxor`, `bit32.lshift`,
  `bit32.rshift`.
- No integer subtype, no `math.tointeger`.
- No `io.*`, no `os.execute`.
- No dotted module names: `require` takes a ModuleScript instance (`require(script.Parent.Foo)`).
- `loadstring` is off by default in Roblox (not re-confirmed); never rely on it.
- Avoid Luau's newest `const` bindings and `@attributes` until Studio support is confirmed in the
  docs.

What Luau does have, and you should use: `continue`, compound assignment (`+=`, `-=`, `*=`, `/=`,
`//=`, `%=`, `^=`, `..=`), if-expressions (`local x = if a then b else c`), backtick string
interpolation (`` `coins={coins}` ``), floor division `//`, generalized iteration
(`for k, v in t do`), and type annotations.
