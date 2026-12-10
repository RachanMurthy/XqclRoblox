# The check loop

Run this after every code change, before you call anything done. It is the same on Windows
(PowerShell) and Mac (zsh/bash). Run from the project root, in this order, and stop at the first
step that fails: fix, then start again from step 1.

## Contents
1. Rojo route: the five commands
2. Reading the results
3. Behaviour check in Studio
4. Script Sync route
5. How tests run
6. Evidence before "done"

## 1. Rojo route: the five commands

```
stylua src
selene src
rojo sourcemap default.project.json --output sourcemap.json
luau-lsp analyze --platform=roblox --definitions=@roblox=globalTypes.d.luau --sourcemap=sourcemap.json --base-luaurc=.luaurc --ignore="Packages/**" src
rojo build default.project.json -o build.rbxl
```

What each does, in plain words:
1. **Format** (`stylua src`): rewrites spacing and layout the same way every time. In a CI check
   use `stylua --check src` instead, which fails when a file needs formatting.
2. **Lint** (`selene src`): finds likely mistakes and deprecated APIs.
3. **Sourcemap** (`rojo sourcemap ...`): tells the type checker which file becomes which object
   in the game, so `require` paths resolve.
4. **Type-check** (`luau-lsp analyze ...`): finds wrong types, misspelled members and made-up APIs.
5. **Build** (`rojo build ...`): proves the project tree is valid. `build.rbxl` is a throwaway
   output (git-ignored).

Check this first, once per project: the flag form. Run `luau-lsp analyze --help`. Some builds
want a space instead of `=` (for example `--definitions @roblox=globalTypes.d.luau`). Use the
form the help shows and write the working command as a one-line lesson in
`docs/notes/lessons.md` so later sessions do not rediscover it.

If third-party code was copied into `src/` (for example `src/server/Packages`), add one more
`--ignore` flag for that folder, for example `--ignore="src/server/Packages/**"`.

## 2. Reading the results

- **stylua** changes files silently. That is fine; it is not an error.
- **selene** prints warnings and errors with file and line. Fix errors. Fix warnings too, unless
  the warning is clearly wrong; then add a narrow allow comment on that one line with a reason.
  A `deprecated` warning is never ignored: replace the API (`roblox-code`, deprecated-apis.md).
- **luau-lsp** exit codes are not documented. Read the output: any line reporting an error means
  the step failed, whatever the exit code.
  - "Unknown global" for every Roblox name: the definitions file is missing or the flag form is
    wrong.
  - "Unknown property" or "unknown method" on a Roblox class: most likely a made-up or renamed
    API. Look it up (docs-lookup.md) and fix the code.
  - A clearly wrong error from the checker itself: a narrow `:: any` cast with a comment saying
    why, never turning strict mode off.
- **rojo sourcemap / build** errors usually mean a bad `default.project.json` or a path that does
  not exist.

## 3. Behaviour check in Studio

After the five commands pass, check behaviour through the MCP (details in studio-connection.md,
section 5):

```
get_studio_state -> start_stop_play (start) -> exercise the feature ->
get_console_output -> screen_capture (if visible) -> start_stop_play (stop)
```

On the Rojo route, Studio must be connected to `rojo serve` first, or the playtest runs old code.
For multiplayer behaviour (two players see the same thing, data survives leave and rejoin), use
the `subagent` playtest type or ask the owner to run a Start Server with 2 players test; the
`playtester` agent and `verify-and-show` describe the full playtest.

## 4. Script Sync route

There is no Rojo project, so no sourcemap and no build:

1. If stylua and selene installed: `stylua src` then `selene src`.
2. If luau-lsp installed: skip it. Without a sourcemap it cannot resolve `require` paths and
   reports false errors.
3. Confirm the files reached Studio: `get_console_output` after a playtest shows your
   `[Service] started` log lines, or check the folder with
   `game:GetService("InstanceFileSyncService"):GetStatus(instance)` via `execute_luau`.
4. The Studio behaviour check (section 3) carries more weight here: always run it, and read the
   console for errors on load.
5. Search your changed files for deprecated APIs yourself (the table in `roblox-code`,
   deprecated-apis.md), because selene may not be there to catch them.

## 5. How tests run

- **Pure logic** (formulas, prices, validation) lives in modules that touch no Roblox instances
  (see `roblox-code`, testing.md). These are the cheapest to test.
- **Default runner: a small test script inside Studio.** Test modules live in
  `src/server/Tests/`; a runner prints PASS or FAIL per case and only runs when
  `RunService:IsStudio()` is true. Run it through the MCP with `execute_luau`
  (`datamodel_type` Server) or during a playtest, then read `get_console_output`. Any FAIL is a
  failed check.
- **Jest-Lua** (`jsdotlua/jest-lua`, Roblox's port of Jest) runs only inside the Roblox engine,
  so it also runs through the MCP. Use it if the project already has it; follow its own docs for
  the `runCLI` call, which this kit has not confirmed.
- **Lune** runs Luau outside Roblox and can only test pure logic that never touches Roblox
  services. The exact command form for Lune 0.11 is not confirmed; check `lune --help` first.
- **Headless tests** (no Studio open) are possible with the Open Cloud Luau Execution API, but they
  need a published place and an API key the owner creates. That is a later CI step, not the
  inner loop; do not set it up unless the owner asks.

## 6. Evidence before "done"

You report a change as done only with:
- the five commands (or the Script Sync subset) passing, with the commands shown,
- a playtest console log with no red errors from the game's code, and
- a screenshot when the change is something you can see.

If any of these could not run (Studio closed, owner away), say exactly which one is missing
instead of saying done.
