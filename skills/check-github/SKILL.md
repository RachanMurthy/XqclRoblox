---
name: check-github
description: Updates the Roblox Kit from GitHub. Use when the owner says "check github", "check GitHub for updates", "check the repo", "update the kit", "is there a new version of the kit" or similar. Updates the kit plugin (or re-downloads the zip copy), updates the optional savvy-flow and savvy-progress companions when present, then syncs the project's CLAUDE.md block and rules with the new version using the manifest and hash checks, so files changed in the project are merged rather than overwritten. Never changes the owner's notes or game code. Ends with a plain one-line report and how to load the new version.
---

# Check GitHub for kit updates

You bring the kit up to date: the kit itself, its companions, and the files the kit placed in the
project. The owner should hear one short result, not the steps.

- This skill's folder: `${CLAUDE_SKILL_DIR}`. The kit folder is two levels up.
- Sync rules (templates source, hashes, manifest, merging local changes): the setup-kit skill's
  `template-sync.md`, at `${CLAUDE_SKILL_DIR}/../setup-kit/template-sync.md`. Read sections 1, 3, 4
  and 6 before step 4.
- Notes read: `.claude/roblox-kit/manifest.json`. Notes written: the manifest, the CLAUDE.md block,
  `.claude/rules/roblox-kit/*.md`, missing notes only. The owner's existing notes and the game code
  are never changed by an update.
- Tell the owner in one line what you are doing ("Checking for kit updates...") and then work
  quietly. Run each command exactly as shown; if Claude Code asks the owner to approve a command,
  that is normal, and he decides.

Checklist:
```
- [ ] 1. Read the manifest
- [ ] 2. Update the kit (plugin route or zip route)
- [ ] 3. Update the companions
- [ ] 4. Sync templates
- [ ] 5. Report
```

## 1. Read the manifest
Read `.claude/roblox-kit/manifest.json`. If it is missing, the kit was never fully set up here: tell
the owner in one line and use the skill `roblox-kit:setup-kit` instead. Note `route` and `kitCommit`.

## 2. Update the kit

Plugin route (`"route": "plugin"`):
1. Note the current version: run `claude plugin list` and find `roblox-kit@roblox-kit`.
2. Run:
   ```
   claude plugin marketplace update roblox-kit
   claude plugin update roblox-kit@roblox-kit
   ```
   If the second command says the plugin is not installed, run it again with `--scope project` at
   the end (the kit is installed for this project only).
3. Read the new commit:
   PowerShell `git -C "$env:USERPROFILE/.claude/plugins/marketplaces/roblox-kit" rev-parse --short=12 HEAD`,
   Mac or Git Bash `git -C ~/.claude/plugins/marketplaces/roblox-kit rev-parse --short=12 HEAD`.
   If that fails, run `claude plugin list` again and take the new version.
4. If the commit equals the manifest's `kitCommit`, the plugin was already current. Still run step 4
   (Sync): automatic plugin updates refresh the kit's skills but not the files in the project, so
   the project copy can be behind.
5. If the `claude` command is not found or the update commands fail, do not switch to the zip
   route (two copies of the kit would clash). Automatic updates, turned on at install, still bring
   the new version within a session or two. Run step 4 with whatever TEMPLATES exists, and tell the
   owner in one line that the kit updates itself and you could not check by hand this time.

Zip route (`"route": "zip"`):
1. Read the latest commit from GitHub.
   PowerShell:
   ```powershell
   (Invoke-RestMethod -Uri "https://api.github.com/repos/RachanMurthy/XqclRoblox/commits/main").sha.Substring(0, 12)
   ```
   Mac or Git Bash:
   ```bash
   curl -fsSL https://api.github.com/repos/RachanMurthy/XqclRoblox/commits/main | grep -m1 '"sha"' | cut -d '"' -f 4 | cut -c 1-12
   ```
   GitHub allows about 60 of these requests per hour per network; one per update is fine.
2. If it equals `kitCommit`, the kit is current: go to step 4 with TEMPLATES at
   `.claude/skills/roblox-kit/templates`.
3. Otherwise download and unpack the new version exactly as in the kit's `INSTALL.md`
   "Install: zip route" steps 1-2, then replace the kit's own folder. The folder
   `.claude/skills/roblox-kit/` belongs to the kit, so it is replaced as a whole.
   PowerShell:
   ```powershell
   $src = "$env:TEMP/roblox-kit/XqclRoblox-main"
   $dst = ".claude/skills/roblox-kit"
   Remove-Item -LiteralPath $dst -Recurse
   New-Item -ItemType Directory -Force "$dst/.claude-plugin" | Out-Null
   Copy-Item -LiteralPath "$src/.claude-plugin/plugin.json" -Destination "$dst/.claude-plugin/"
   Copy-Item -Path "$src/skills", "$src/agents", "$src/templates" -Destination $dst -Recurse -Force
   ```
   Mac or Git Bash:
   ```bash
   src=/tmp/roblox-kit/XqclRoblox-main
   dst=.claude/skills/roblox-kit
   rm -r "$dst"
   mkdir -p "$dst/.claude-plugin"
   cp "$src/.claude-plugin/plugin.json" "$dst/.claude-plugin/"
   cp -R "$src/skills" "$src/agents" "$src/templates" "$dst/"
   ```
   Keep the download until step 4 has read anything it needs, then delete it as in `INSTALL.md`
   "Install: zip route" step 5.

## 3. Update the companions
Only if the manifest's `companions` shows `savvy-flow` or `savvy-progress` as `installed-by-kit` or
`already-there`, and the `claude` command works:
```
claude plugin marketplace update claude-kit
claude plugin update savvy-flow@claude-kit
claude plugin update savvy-progress@claude-kit
```
Run the plugin lines only for companions that are installed. A failure here does not stop the
update; the kit works without them. Do not offer companions the owner declined earlier.

## 4. Sync templates
Set TEMPLATES as in template-sync.md section 1 (plugin route: the fresh marketplace copy first,
because the running kit still points at the old version until it is reloaded). Then follow
template-sync.md section 6 (Update). Ask the owner only when a local change and a kit change clash
on the same instruction, with the plain question format shown there. Finally set `kitCommit` and
`updatedAt` in the manifest and confirm it parses.

## 5. Report
One short message in the owner-communication shape:
- Updated: "The kit is updated. To start using the new version, type /reload-plugins and press
  Enter, or open a new chat." Add 1-3 plain bullets on what is new if the new kit copy has a
  `CHANGELOG.md` entry for it (in player or owner terms, no file names).
- Already current: "The kit is already up to date." (Add the reload line only if step 4 changed
  project files.)
- Anything kept because it was changed in the project, or anything that failed: one plain line
  each, with what it means for him.

Next: continue with what the owner was doing; for his next request use the skill
`roblox-kit:new-request`.
