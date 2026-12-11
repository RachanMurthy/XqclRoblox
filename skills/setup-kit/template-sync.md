# Template sync and the manifest

Plugins cannot ship a project's `CLAUDE.md`, its `.claude/rules/` or its notes, so the kit copies
them from its `templates/` folder into the project and records every write in a manifest. The
manifest is what makes updates safe and removal exact. This file is shared by `setup-kit`,
`check-github`, `remove-kit` and INSTALL.md, so all of them follow the same rules.

Contents
1. Where the templates come from
2. What gets written where
3. Commands: hash, compare, copy, back up
4. The manifest
5. First install
6. Update
7. Repair

Paths are relative to the project folder (the owner's game project). Use forward slashes, also on
Windows. Run PowerShell commands one line at a time or as one script; Windows PowerShell 5.1 has no
`&&`.

## 1. Where the templates come from

Call the templates folder TEMPLATES. Use the first of these that exists and contains
`CLAUDE.block.md`:

| Route | TEMPLATES |
|---|---|
| Zip route (`.claude/skills/roblox-kit/` exists) | `.claude/skills/roblox-kit/templates` |
| Plugin route, fresh marketplace copy (best for updates, refreshed by `claude plugin marketplace update roblox-kit`) | Windows: `$env:USERPROFILE/.claude/plugins/marketplaces/roblox-kit/templates`; Mac: `~/.claude/plugins/marketplaces/roblox-kit/templates` |
| Plugin route, the running copy of the kit | the `templates` folder two levels above the running skill's folder (each kit skill names its own folder) |
| Last resort | download the zip as in INSTALL.md "Install: zip route" steps 1-2 and use `XqclRoblox-main/templates` inside it; delete the download afterwards |

The marketplace path is documented by Claude Code but reading it from a skill is untested (Dec
2026), so check that the folder exists before relying on it. If the environment variable
`CLAUDE_CONFIG_DIR` is set, it replaces `~/.claude` in that path.

## 2. What gets written where

| From TEMPLATES | To the project | Owner of the result |
|---|---|---|
| `rules/*.md` (each file) | `.claude/rules/roblox-kit/<same name>` | kit |
| `CLAUDE.block.md` | one block in `CLAUDE.md` (project root) between `<!-- roblox-kit:start -->` and `<!-- roblox-kit:end -->` | kit |
| every file under `notes/` (`notes/docs/notes/*.md`, `notes/docs/game/*.md`, `notes/.claude/rules/game-rules.md`) | the same path below the project folder (`docs/notes/...`, `docs/game/...`, `.claude/rules/game-rules.md`), only when that file does not exist yet | owner |

`.claude/rules/game-rules.md` holds the project's own learned rules. It sits beside the kit's rules
folder but belongs to the owner: updates never change it and removal keeps it with the notes.
Other kit skills later create more owner notes: `docs/notes/plans/` (working plans, deleted once
accepted), `docs/game/features/` (feature briefs), `docs/game/visual-review.md` and
`docs/assets/LICENSES.md`. They are owner data too.

Kit bookkeeping lives in `.claude/roblox-kit/`:
- `manifest.json`: the record of every write (section 4).
- `originals/`: an exact copy of each kit-owned file as the kit last wrote it
  (`originals/rules/<name>.md`, `originals/CLAUDE.block.md`). It lets an update merge the kit's new
  version with any local change, and lets removal know what the kit left.
- `backup/`: the state of a file from before the kit first touched it, at the same relative path
  (`backup/CLAUDE.md`, `backup/.claude/settings.json`). Made once, never overwritten by an update.

Never touched: game code and assets (`src/`, `*.rbxl`, `*.rbxlx`, `default.project.json`, models,
images, sounds) and anything not listed above.

## 3. Commands

Hashes are SHA-256 of the file with carriage returns removed, so git or an editor switching line
endings does not look like an edit. Store hashes in lowercase.

Hash a file, Windows PowerShell:
```powershell
$p = ".claude/rules/roblox-kit/luau.md"
$text = [IO.File]::ReadAllText((Resolve-Path -LiteralPath $p).Path) -replace "`r", ""
$bytes = [Text.Encoding]::UTF8.GetBytes($text)
(Get-FileHash -Algorithm SHA256 -InputStream ([IO.MemoryStream]::new($bytes))).Hash.ToLower()
```

Hash a file, Mac or Git Bash:
```bash
tr -d '\r' < ".claude/rules/roblox-kit/luau.md" | shasum -a 256 | cut -d ' ' -f 1
```
(If Git Bash has no `shasum`, use `sha256sum` in its place; the output is the same.)

Check whether the CLAUDE.md block still equals what the kit wrote, Windows PowerShell (prints
`same` or `different`):
```powershell
$all = [IO.File]::ReadAllText((Resolve-Path -LiteralPath "CLAUDE.md").Path) -replace "`r", ""
$ref = [IO.File]::ReadAllText((Resolve-Path -LiteralPath ".claude/roblox-kit/originals/CLAUDE.block.md").Path) -replace "`r", ""
$m = [regex]::Match($all, "(?s)<!-- roblox-kit:start -->\n(.*?)<!-- roblox-kit:end -->")
if ($m.Success -and $m.Groups[1].Value -eq $ref) { "same" } else { "different" }
```

The same check, Mac or Git Bash:
```bash
diff <(tr -d '\r' < CLAUDE.md | sed -n '/<!-- roblox-kit:start -->/,/<!-- roblox-kit:end -->/p' | sed '1d;$d') <(tr -d '\r' < .claude/roblox-kit/originals/CLAUDE.block.md) > /dev/null && echo same || echo different
```

Copy a file byte for byte (use this for rules and notes, not your file-writing tool, so the hash
matches the template), Windows PowerShell:
```powershell
New-Item -ItemType Directory -Force ".claude/rules/roblox-kit" | Out-Null
Copy-Item -LiteralPath "<TEMPLATES>/rules/luau.md" -Destination ".claude/rules/roblox-kit/luau.md" -Force
```
Mac or Git Bash:
```bash
mkdir -p .claude/rules/roblox-kit
cp "<TEMPLATES>/rules/luau.md" ".claude/rules/roblox-kit/luau.md"
```

Back up a file before the kit first changes it (skip if the backup already exists), Windows
PowerShell:
```powershell
New-Item -ItemType Directory -Force ".claude/roblox-kit/backup" | Out-Null
if (-not (Test-Path -LiteralPath ".claude/roblox-kit/backup/CLAUDE.md")) { Copy-Item -LiteralPath "CLAUDE.md" -Destination ".claude/roblox-kit/backup/CLAUDE.md" }
```
Mac or Git Bash:
```bash
mkdir -p .claude/roblox-kit/backup
[ -e .claude/roblox-kit/backup/CLAUDE.md ] || cp CLAUDE.md .claude/roblox-kit/backup/CLAUDE.md
```
For `.claude/settings.json` the backup path is `.claude/roblox-kit/backup/.claude/settings.json`
(create the folder first).

## 4. The manifest

`.claude/roblox-kit/manifest.json`, written at install and rewritten at every update. Write it with
your file-writing tool as strict JSON (no comments, no trailing commas). On Windows, confirm it
parses with `Get-Content -Raw -LiteralPath ".claude/roblox-kit/manifest.json" | ConvertFrom-Json | Out-Null`
(no output means it is valid). On Mac, read it back and check the brackets and commas.

```json
{
  "kit": "roblox-kit",
  "route": "plugin",
  "kitCommit": "a1b2c3d4e5f6",
  "installedAt": "2026-12-10T18:00:00Z",
  "updatedAt": "2026-12-10T18:00:00Z",
  "gitCheckpoint": "9f8e7d6",
  "companions": {
    "marketplace": "added-by-kit",
    "savvy-flow": "installed-by-kit",
    "savvy-progress": "installed-by-kit"
  },
  "files": [
    { "path": ".claude/rules/roblox-kit/luau.md", "action": "created",
      "sha256": "<hash of the kit's version>",
      "original": ".claude/roblox-kit/originals/rules/luau.md" },
    { "path": "CLAUDE.md", "action": "block-inserted",
      "markers": ["<!-- roblox-kit:start -->", "<!-- roblox-kit:end -->"],
      "blockSha256": "<hash of .claude/roblox-kit/originals/CLAUDE.block.md>",
      "fileExisted": true,
      "backup": ".claude/roblox-kit/backup/CLAUDE.md",
      "original": ".claude/roblox-kit/originals/CLAUDE.block.md" },
    { "path": ".claude/settings.json", "action": "keys-merged",
      "keys": ["extraKnownMarketplaces.roblox-kit", "enabledPlugins.roblox-kit@roblox-kit"],
      "fileExisted": false,
      "backup": null },
    { "path": ".claude/skills/roblox-kit/", "action": "folder-created" }
  ],
  "userData": ["docs/notes/preferences.md", "docs/notes/current-focus.md"]
}
```

Field rules:
- `route`: `plugin` or `zip`. `kitCommit`: the kit's commit, 12 characters. `gitCheckpoint`: the
  short commit id of the "Before Roblox Kit" snapshot, or `null` when none was made.
- `companions.marketplace`: `added-by-kit`, `already-there` or `not-added`. Each companion plugin:
  `installed-by-kit`, `already-there`, `declined`, `failed` or `skipped`. Removal uninstalls only
  what says `added-by-kit` or `installed-by-kit`.
- `files`: one entry per kit write. A rule file's `sha256` is always the hash of the kit's own
  version (the `originals` copy), even when the project copy holds local changes; a mismatch is how
  a local change is detected.
- The settings entry lists only keys that were not in `.claude/settings.json` before the install.
  `fileExisted` says whether that file existed before. The folder entry exists on the zip route
  only.
- `userData`: the owner's notes that did not exist before the kit: the notes copied from the
  templates, plus the later owner paths (`docs/notes/plans/`, `docs/game/features/`,
  `docs/game/visual-review.md`, `docs/assets/LICENSES.md`) when they were absent at install. They
  belong to the owner and are kept on removal unless he asks otherwise. Files that existed before
  the kit are not listed and never touched.

## 5. First install

Run this after the plugin or the zip copy is in place, with TEMPLATES found (section 1) and these
facts from the install recorded: route, kit commit, git checkpoint, companion results, whether
`.claude/settings.json` existed and which kit keys were new in it.

1. Rules. For each file in `TEMPLATES/rules/`: if a file with that name is already in
   `.claude/rules/roblox-kit/`, back it up first. Copy the template to `.claude/rules/roblox-kit/` and to
   `.claude/roblox-kit/originals/rules/` (byte-for-byte copy). Hash the project copy and record a
   `created` entry.
2. CLAUDE.md block.
   - Copy `TEMPLATES/CLAUDE.block.md` to `.claude/roblox-kit/originals/CLAUDE.block.md`.
   - If `CLAUDE.md` does not exist in the project root but `AGENTS.md` does, add the line
     `@AGENTS.md` and an empty line at the top of the originals copy. Without it, creating
     CLAUDE.md would stop Claude Code from reading the project's existing AGENTS.md.
   - If `CLAUDE.md` exists, back it up (`fileExisted: true`). If it already contains a kit marker,
     go to section 6 instead, because this is not a first install.
   - With your file-editing tool, add at the end of `CLAUDE.md` (create the file if missing): one
     empty line if the file is not empty, the line `<!-- roblox-kit:start -->`, the exact text of the
     originals copy, then the line `<!-- roblox-kit:end -->`. Always use the root `CLAUDE.md`, even if
     the project also has `.claude/CLAUDE.md`, so the block's `@docs/...` imports resolve from the
     project root.
   - Run the block check (section 3). It must print `same`; if not, fix the block until it does.
   - Hash the originals copy and record a `block-inserted` entry.
3. Notes. For each file under `TEMPLATES/notes/` (keep its relative path below `notes/`): if the
   project already has that file, leave it alone. Otherwise create the folder, copy the file
   byte-for-byte, and add its path to `userData`. Then add each later owner path from section 2
   (`docs/notes/plans/`, `docs/game/features/`, `docs/game/visual-review.md`,
   `docs/assets/LICENSES.md`) to `userData` if it does not exist yet; do not create them.
4. Settings and folder entries. Plugin route: record the `keys-merged` entry from the install
   facts (skip it if no key was new). Zip route: record the `folder-created` entry for
   `.claude/skills/roblox-kit/`.
5. Write the manifest (section 4) and confirm it parses.

## 6. Update

Run this after the kit itself was updated, with TEMPLATES pointing at the new version.

1. Rules, for each file in `TEMPLATES/rules/`:
   - Listed in the manifest and the project copy's hash equals the manifest `sha256`: nobody changed
     it. Copy the new template over it and over its originals copy; record the new hash.
   - Listed, but the hashes differ: it was changed locally. Compare the originals copy with the
     project copy to see the local change, and the originals copy with the new template to see the
     kit's change. Write the new template with the local change applied again. If both changed the
     same instruction in different ways, keep the local version of that instruction and ask the
     owner one plain question about the behaviour (not the file), for example: "Earlier you asked me
     to always show a demo video. The kit's new version says screenshots are enough. **A)** Keep
     yours (my pick) **B)** Use the new one **C)** You decide for me". Then copy the new template
     to its originals copy and record its hash.
   - Listed but missing from the project: copy it back and mention it in the report.
   - Not listed (new in this version): handle as in section 5 step 1.
   - Listed in the manifest but no longer in TEMPLATES (the kit dropped it): delete it if its hash
     still matches; otherwise keep it, remove its entry, and mention it in the report. Delete its
     originals copy either way.
2. CLAUDE.md block. Run the block check.
   - `same`: replace the text between the markers with the new template (keep the `@AGENTS.md`
     line if the old block had it). Update the originals copy and `blockSha256`, then run the block
     check again; it must print `same`.
   - `different` with both markers present: merge as in step 1, using the originals copy.
   - A marker is missing or doubled, or `CLAUDE.md` is gone: remove any stray kit marker line, add a
     fresh block as in section 5 step 2 (back up first only if no backup exists), and mention it in
     the report.
3. Notes: create any note file from TEMPLATES that the project does not have yet and add it to
   `userData`. Never change an existing note, `.claude/rules/game-rules.md`, or anything under the
   later owner paths during an update; they belong to the owner.
4. Update `kitCommit`, `updatedAt` and `files` in the manifest and confirm it parses.

## 7. Repair

When the manifest exists but kit files are missing (for example `setup-kit` runs again): for each
`files` entry whose file or block is missing, restore it from TEMPLATES as in section 6 step 1
("Listed but missing") or step 2 (marker missing). Create missing notes as in section 5 step 3.
Leave every file that is present alone. Update the manifest only if something changed.
