# Testing and proving a change works

Sources (seen Dec 2026): `https://github.com/jsdotlua/jest-lua`,
`https://jsdotlua.github.io/jest-lua/testez-migration`. How the checks and the Studio connection
run is in `roblox-setup` (check-loop.md); this file covers what to test and how to write tests.

## Contents
1. What "done" needs
2. Pure modules and unit tests
3. The Studio test runner
4. Jest-Lua and Lune
5. Playtest checks
6. Exploit simulation
7. Data safety checks
8. Performance and leak checks
9. What to log

## 1. What "done" needs

- The check loop passes (format, lint, sourcemap, type-check, build).
- Unit tests for any new pure logic pass.
- A playtest shows the feature working and no red errors in the console.
- For remotes: the exploit simulation in section 6 is rejected cleanly.
- For saved data or purchases: the checks in section 7.
- Evidence in your report: commands and their output, console lines, a screenshot when visible.

## 2. Pure modules and unit tests

Put formulas, prices, XP curves and validation in modules that touch no instances, for example
`src/shared/Util/Pricing.luau`. Test edge cases every time: 0, negative numbers, NaN, huge
numbers, wrong types, empty strings, missing table fields.

```lua
--!strict
-- src/shared/Util/Pricing.luau
local Pricing = {}
function Pricing.discounted(price: number, percent: number): number
	if percent <= 0 then return price end
	if percent >= 100 then return 0 end
	return math.floor(price * (100 - percent) / 100)
end
return Pricing
```

## 3. The Studio test runner

Default, because it needs nothing installed. Test modules return a table of named test functions;
a runner calls each in `pcall` and prints PASS or FAIL. It only runs in Studio.

```lua
--!strict
-- src/server/Tests/Pricing.spec.luau
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Pricing = require(ReplicatedStorage.Shared.Util.Pricing)

return {
	["no discount keeps price"] = function()
		assert(Pricing.discounted(100, 0) == 100)
	end,
	["full discount is free"] = function()
		assert(Pricing.discounted(100, 100) == 0)
	end,
	["negative discount ignored"] = function()
		assert(Pricing.discounted(100, -5) == 100)
	end,
}
```

```lua
--!strict
-- src/server/Tests/RunTests.luau  (a ModuleScript; call run() via execute_luau)
local RunService = game:GetService("RunService")

local RunTests = {}
function RunTests.run(): (number, number)
	if not RunService:IsStudio() then return 0, 0 end
	local passed, failed = 0, 0
	for _, child in script.Parent:GetChildren() do
		if child:IsA("ModuleScript") and child.Name:match("%.spec$") then
			local cases = require(child) :: { [string]: () -> () }
			for name, fn in cases do
				local ok, err = pcall(fn)
				if ok then
					passed += 1
				else
					failed += 1
					warn(`[Tests] FAIL {child.Name} / {name}: {err}`)
				end
			end
		end
	end
	print(`[Tests] {passed} passed, {failed} failed`)
	return passed, failed
end
return RunTests
```

Run it through the MCP with `execute_luau` (`datamodel_type` Server), requiring
`ServerScriptService.Server.Tests.RunTests` and calling `run()`, then read the output. Any FAIL
is a failed check. The test files live under ServerScriptService, so players never receive them.

Check this first: how a file named `Pricing.spec.luau` appears in Studio on your sync route (Rojo
names the module `Pricing.spec`). If the name differs, adjust the `match` pattern.

## 4. Jest-Lua and Lune

- **Jest-Lua** is Roblox's port of Jest. It runs only inside the Roblox engine (version 3 needs a
  `jest.config.lua`), so it also runs through `execute_luau`. Use it if the project already has
  it, or when the test suite grows large. It needs Wally (`roblox-setup`, config-files.md). The
  exact `runCLI` call is not confirmed by this kit; follow the jest-lua docs.
- **Lune** runs Luau outside Roblox, so it can only test pure modules that never touch Roblox
  services. Check `lune --help` for the command form before using it.

## 5. Playtest checks

Through the MCP (`get_studio_state`, `start_stop_play`, `get_console_output`, `screen_capture`)
and, for multiplayer, a Studio "Start Server with 2 Players" test (the owner can start it, or use
the MCP `subagent` playtest type):

- Join, earn, buy, leave, rejoin: data is still there.
- Two clients see the same state.
- Leaving in the middle of an action leaves no errors.
- The output has no red errors.

## 6. Exploit simulation

During a playtest, from the client side (`execute_luau` with `datamodel_type` Client), fire each
new or changed remote with:
- wrong types (a table where a string is expected, nil, a function),
- NaN (`0/0`), `math.huge`, negative and huge numbers,
- another player's instance, or an instance far away,
- the same call in a fast loop (for example 200 times).

The server must reject each, log once (not 200 times), not error, and not grant anything. Check
the player's data afterwards.

## 7. Data safety checks

- Test with Studio API access to data stores turned on and, when changing the schema, a separate
  test store name.
- Simulate a failed load (for example make `StartSessionAsync` return nil in a test build) and
  confirm the player is kicked with the friendly message.
- Call the `ProcessReceipt` handler twice with the same `PurchaseId`: the second call grants
  nothing and returns `PurchaseGranted`.
- After a migration: load a profile saved in the old shape and confirm every field is correct.

## 8. Performance and leak checks

- Developer Console memory tab before and after 10 respawns or rounds: `LuaHeap` and
  `InstanceCount` return to their baseline.
- MicroProfiler: no script spike over a few ms.
- Network Simulation (Alt+S in Studio) with latency: the feature still feels right.
- Through `execute_luau`: per-player tables are empty after the test players leave.

Budgets and tools are in performance.md.

## 9. What to log

- Service start and finish (`[DataService] started`).
- Data load success or failure (user id only).
- Every rejected remote, rate-limited per player so logs cannot be flooded.
- Every purchase grant with its `PurchaseId`.
- Every migration applied.

Never log every frame, never log full data tables, never log secrets or keys.
