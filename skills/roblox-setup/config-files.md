# Config files

Write these in the project root. If a file already exists, keep the owner's existing values and
add only what is missing; never delete settings you did not write. Versions seen Dec 2026; check
for newer before pinning.

## Contents
- rokit.toml
- default.project.json
- selene.toml
- stylua.toml and .styluaignore
- .luaurc
- .gitignore additions
- When packages are added later

## rokit.toml

Pins the exact tool versions so every machine runs the same checks. Format matches Roblox's docs
example. Add Wally only when packages are needed.

```toml
[tools]
rojo = "rojo-rbx/rojo@7.7.1"
selene = "Kampfkarren/selene@0.33.0"
stylua = "JohnnyMorganz/StyLua@2.6.0"
luau-lsp = "JohnnyMorganz/luau-lsp@1.70.1"
lune = "lune-org/lune@0.11.2"
```

The owner/repo names follow the GitHub repos. Whether Rokit treats them case-insensitively is
not confirmed, so keep the capitals exactly as above.

## default.project.json

The standard Rojo place layout. Code under `src/` maps into the game; everything else stays in
the place.

```json
{
  "name": "game",
  "tree": {
    "$className": "DataModel",
    "ReplicatedStorage": {
      "$className": "ReplicatedStorage",
      "Shared": { "$path": "src/shared" }
    },
    "ServerScriptService": {
      "$className": "ServerScriptService",
      "Server": { "$path": "src/server" }
    },
    "StarterPlayer": {
      "$className": "StarterPlayer",
      "StarterPlayerScripts": {
        "$className": "StarterPlayerScripts",
        "Client": { "$path": "src/client" }
      }
    }
  }
}
```

- Once the place id is known, add `"servePlaceIds": [<place id>]` at the top level, next to
  `"name"`. It stops Rojo from syncing into the wrong place. Leave the key out until then (whether
  an empty list means "any place" is not confirmed).
- On folders that are also edited by hand in Studio, add `"$ignoreUnknownInstances": true` so Rojo
  leaves Studio-made children alone.

## selene.toml

The linter. `std = "roblox"` builds the Roblox standard library automatically (needs internet the
first time). `pinned` writes `roblox.yml` so results are reproducible.

```toml
std = "roblox"
roblox-std-source = "pinned"
exclude = ["Packages/*"]
```

Refresh the pinned library with `selene update-roblox-std` when Roblox adds APIs and selene
reports a real API as unknown. selene's `deprecated` lint catches many old APIs; never turn it off.

## stylua.toml and .styluaignore

The formatter. Set `syntax = "Luau"` explicitly (the default is `All`).

```toml
syntax = "Luau"
column_width = 120
line_endings = "Unix"
indent_type = "Tabs"
indent_width = 4
quote_style = "AutoPreferDouble"
call_parentheses = "Always"
```

`.styluaignore` (gitignore syntax):

```
Packages/
```

## .luaurc

Strict mode catches more mistakes in AI-written code. The allowed values are `strict`,
`nonstrict`, `nocheck`. Every file also starts with `--!strict` (see `roblox-code`).

```json
{
  "languageMode": "strict"
}
```

## .gitignore additions

Add these lines if missing (they are build outputs or downloaded files):

```
*.rbxl
*.rbxlx
sourcemap.json
globalTypes.d.luau
Packages/
roblox.yml
```

`roblox.yml` is optional to ignore; keep it committed if you want selene results identical on
every machine.

## When packages are added later

Only when a library is truly needed (the default is none). Then:
- add `wally = "UpliftGames/wally@0.3.2"` to `rokit.toml` (version seen Dec 2026, pinned in
  Roblox's docs; check for newer),
- map `Packages/` into the Rojo tree,
- keep `Packages/` excluded in `selene.toml`, `.styluaignore` and the luau-lsp `--ignore` flag.

Third-party modules copied in by hand (for example ProfileStore, see `roblox-code`) get the same
three exclusions for their folder, because you do not reformat or lint other people's code.
