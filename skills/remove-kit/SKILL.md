---
name: remove-kit
description: Removes the Roblox Kit from the owner's game project, exactly by the install manifest. Use when the owner says "remove the kit", "uninstall the kit", "take the kit out" or types /roblox-kit:remove-kit. Asks him one plain question before deleting anything. Deletes only what the kit added and nobody changed since (rules, the CLAUDE.md block, the kit's settings keys, the zip copy, the plugin, and companions the kit installed), keeps anything that was changed and the owner's notes, restores backups where safe, and ends with a plain report of what was removed, kept and restored. Never touches game code.
---

# Remove the kit

The owner asked for this. Nothing is deleted before he answers the one question in step 2. Take out everything the kit added, leave the project as it was
before, and keep his notes and anything that was changed after the kit wrote it. Game code and
assets are never touched.

- This skill's folder: `${CLAUDE_SKILL_DIR}`. Hash and compare commands, the manifest format and
  the meaning of each entry are in `${CLAUDE_SKILL_DIR}/../setup-kit/template-sync.md`
  (sections 3 and 4). Read them before step 3.
- Notes read: `.claude/roblox-kit/manifest.json`. Notes written: none. The owner's notes are kept
  unless he asks for them to go: everything in `docs/notes/` and `docs/game/`,
  `docs/assets/LICENSES.md`, and the project's own rules in `.claude/rules/game-rules.md`.
- Work through the steps in order: project files first, the plugin last, because this skill is
  part of the plugin.
- Run each command exactly as shown. If Claude Code asks the owner to approve a command, that is
  normal, and he decides.

Checklist:
```
- [ ] 1. Read the manifest
- [ ] 2. One question to the owner
- [ ] 3. Remove the kit's project files
- [ ] 4. Remove the companions the kit installed
- [ ] 5. Remove the kit itself
- [ ] 6. Clean up the kit's folders
- [ ] 7. Report
```

## 1. Read the manifest
Read `.claude/roblox-kit/manifest.json`. If it is missing or does not parse, remove only items that
are certainly the kit's: the text between `<!-- roblox-kit:start -->` and `<!-- roblox-kit:end -->` in
`CLAUDE.md` (markers included), the folder `.claude/rules/roblox-kit/`, the folder
`.claude/skills/roblox-kit/`, and the keys `extraKnownMarketplaces.roblox-kit` and `enabledPlugins.roblox-kit@roblox-kit`
in `.claude/settings.json`. Treat companions as not installed by the kit and the notes as the
owner's. Ask the question in step 2, remove those items, skip step 4, then do steps 5-7 (plugin
route if `claude plugin list` shows `roblox-kit`, zip route if `.claude/skills/roblox-kit/` exists).

## 2. One question to the owner
Show what will happen in plain words and ask once. For example:

> Ready to remove the kit. It takes out my game-building skills and instructions; your game is not
> touched. Your notes (your preferences, the game plan, the list of ideas) stay unless you say so.
> **A)** Remove the kit, keep my notes (my pick) **B)** Remove the kit and my notes too
> **C)** Cancel

- C: stop and say "Nothing changed."
- B: deleting notes cannot be undone unless the project has a git snapshot, so confirm once more in
  one line ("This deletes your notes for good. Sure?") before step 3 deletes them.

## 3. Remove the kit's project files
Go through `files` in the manifest and keep a list for the report: removed, kept because changed,
restored, and anything that failed.

- `created` (rule files): hash the file. Equal to `sha256`: delete it
  (PowerShell `Remove-Item -LiteralPath "<path>"`, Mac or Git Bash `rm "<path>"`). Different: keep
  it and list it as "kept because it was changed". Already gone: nothing to do.
- `block-inserted` (`CLAUDE.md`):
  - Both markers present exactly once: with your file-editing tool, cut from the start marker line
    to the end marker line, both included, plus the one empty line the kit added before the block.
    Do this even if the block text was changed, because the whole block is the kit's. Leave every
    other line exactly as it is.
  - If the file is now empty or only whitespace and `fileExisted` is `false`, delete it.
  - If the file existed before and a backup exists: compare the result with the backup. If they are
    the same apart from line endings, the removal is exact. If they differ, keep the result (the
    differences are later changes by the owner or other tools) and do not restore the backup.
  - A marker is missing or doubled: do not guess. Leave `CLAUDE.md` as it is, keep the backup in
    `.claude/roblox-kit/backup/CLAUDE.md`, and list it in the report as "could not remove safely".
- `keys-merged` (`.claude/settings.json`): do this after step 4 and step 5, because the
  `claude plugin` commands also edit this file. Then remove only the listed keys that are still
  there, plus any object left empty by that (for example an empty `enabledPlugins`). Keep every
  other key. If the file is now `{}` and `fileExisted` is `false`, delete it. Confirm the file still
  parses (`Get-Content -Raw -LiteralPath ".claude/settings.json" | ConvertFrom-Json | Out-Null` on
  Windows).
- `folder-created` (`.claude/skills/roblox-kit/`): handled in step 5.
- Helper memory: if `.claude/agent-memory/` holds folders whose names start with `roblox-kit`, they
  are the kit helpers' own memory; delete them and list them as removed.
- Notes: only with answer B, delete each path in `userData` (folders such as `docs/notes/plans/`
  with their contents), then any of `docs/notes/`, `docs/game/` and `docs/assets/` left empty.
  Files not listed in `userData` existed before the kit; never delete them.

## 4. Remove the companions the kit installed
Only for entries in `companions` that say `installed-by-kit`:
```
claude plugin uninstall savvy-flow@claude-kit --scope project
claude plugin uninstall savvy-progress@claude-kit --scope project
```
Then, only if `companions.marketplace` is `added-by-kit` and `claude plugin list` shows no other
plugin from `claude-kit` still installed anywhere:
```
claude plugin marketplace remove claude-kit
```
Companions marked `already-there` were the owner's before the kit; leave them. If a command fails,
list it in the report and continue.

## 5. Remove the kit itself
Plugin route (`"route": "plugin"`):
```
claude plugin uninstall roblox-kit@roblox-kit --scope project
```
Then run `claude plugin list`. If no other project or the user still has `roblox-kit` installed,
also run:
```
claude plugin marketplace remove roblox-kit
```
If `roblox-kit` is still installed elsewhere, skip that line, because removing the marketplace would
remove the kit there too.

Zip route (`"route": "zip"`): delete the kit's own folder.
PowerShell `Remove-Item -LiteralPath ".claude/skills/roblox-kit" -Recurse`, Mac or Git Bash
`rm -r ".claude/skills/roblox-kit"`.

Now finish the `keys-merged` entry from step 3.

## 6. Clean up the kit's folders
- Delete `.claude/roblox-kit/originals/` and the manifest.
- Delete `.claude/roblox-kit/backup/` unless step 3 kept a backup for "could not remove safely"; in
  that case keep the backup folder and say where it is in the report.
- Delete these folders if they are now empty: `.claude/roblox-kit/`, `.claude/rules/roblox-kit/`,
  `.claude/rules/`, `.claude/skills/`. Leave `.claude/` itself.
- If the manifest has a `gitCheckpoint`, leave the git history alone; it is the owner's.

## 7. Report
One short message in plain words, for example:

> The kit is removed. Your game was not touched.
> - Removed: the kit's skills, its instructions and its settings.
> - Kept, because they were changed after the kit added them: one instruction file.
> - Your notes are still in the docs folder (preferences, game plan, ideas). Say "delete my kit
>   notes too" if you want them gone.
>
> Type /reload-plugins and press Enter, or open a new chat, so the kit stops loading.

Name kept items by what they are, not by path, unless he asks. Include any "could not remove
safely" item with one plain line on what it means.

Next: there is no next kit skill; the kit is gone. If he later says "delete my kit notes too",
confirm once that it cannot be undone, then delete the `userData` paths you read in step 1 (in a
later chat: the kit's note files in `docs/notes/` and `docs/game/`, named as in the kit's
templates).
