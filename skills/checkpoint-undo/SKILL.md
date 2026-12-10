---
name: checkpoint-undo
description: "After the owner accepts a change (save a checkpoint), and when he says 'undo', 'undo that', 'put it back', 'I liked it before', 'go back to how it was', 'redo it'. Saves a git commit with a plain message after each accepted change, setting up git quietly if the project has none. On undo, says in plain words what will be reverted and reverts it with a new commit, so history is never rewritten and every undo can itself be undone."
---

# Checkpoint and undo

Undo must always be one easy step for the owner, and nothing he made may ever be lost. Git is the
safety net: a commit after every accepted change, and undo by adding a new commit that reverses
an old one. Claude Code's rewind only covers files edited with its own tools in this
conversation, so git is the real backup.

## Reads

- `git status` and `git log --oneline -n 20`.
- `docs/game/changelog.md`: the plain description of each accepted change, to explain an undo.

## Writes

- Git commits.
- `docs/game/changelog.md`: a line for an undo ("2026-12-10: Took the neon sign back out.").
- `docs/notes/current-focus.md`: what was undone, under "Recently discussed".

## Saving a checkpoint

Run after `remember` has updated the notes and `lessons` has updated any project rules, for an
accepted change, a bug fix or a big decision. The order is always `remember`, `lessons`,
`checkpoint-undo`, so one commit holds the change, the notes and the rules.

1. If the project is not a git repository, run `git init` quietly. If there is no `.gitignore`,
   add one that leaves out secret files (`.env`, `*.key`, `*.pem`) and Studio lock files
   (`*.rbxl.lock`, `*.rbxlx.lock`); `roblox-setup` adds tool-specific entries. Make a first
   commit of the project as it is ("Starting point before changes"). Tell the owner in one line
   afterwards: "I turned on automatic save points so every change can be undone."
2. Look at what changed with `git status`. Never commit secrets: anything that looks like a key,
   token, password or cookie stays out; add it to `.gitignore` and tell him in one line.
3. Stage the files of this change, its notes and any changed project rule files by name rather than everything at once, so stray
   files do not sneak in.
4. Commit with the plain changelog line as the message, for example
   `Players can buy speed boosts at the lobby shop`. No jargon, no prefixes.
5. If the commit fails because git has no name and email set, set them for this project only
   (`git config user.name "Game owner"` and `git config user.email "owner@localhost"`) and
   commit again.
6. Never push. Pushing to GitHub is a separate step the owner asks for.

Keep commits out of messages to the owner unless he asks; the celebration line in
`verify-and-show` is enough.

## Undo

1. **Find what he means.** "Undo that" right after showing something means the last change. If
   it is unclear which change, use the reference order in `new-request` and, if two candidates
   remain, one either/or question ("The **shop sound** or the **bigger sign**?").
2. **Say what will change, in plain words, before doing it:** "Undoing the **neon shop sign**.
   The shop goes back to the wooden sign from this morning." If more than one change is
   reverted, list them in at most three bullets.
3. **Unaccepted work in progress:** if the thing to undo was never committed (he says "I liked it
   before" right after a demo), first commit it as `Try: <what it was> (not kept)` so it is not
   lost, then revert that commit.
4. **Reverse the change without committing yet:**
   - One change: `git revert --no-commit <commit>`.
   - Several recent changes ("go back to how it was yesterday"):
     `git revert --no-commit <oldest>^..HEAD`.
5. **If the revert conflicts** (a later change built on the one being undone): run
   `git revert --abort`, which leaves everything as it was, and explain in plain words: "The pet
   shop uses the coins I'd be removing. I can undo **both**, or keep coins and remove only the
   shop sign." Ask through `ask-owner`.
6. **Run the checks and a quick playtest** through `verify-and-show` steps 1 and 2, because an
   undo is a change too.
7. **Commit the undo** with the changelog's undo line added in the same commit, message
   `Undo: <plain line>` (for example `Undo: took the neon shop sign back out`).
8. **Tell him:** "Done, it's back to the wooden sign." If he disliked the change, record that
   with `remember` and then `lessons`, so the next attempt avoids it.

"Put it back" after an undo is a revert of the undo commit, the same way.

Studio picks up file changes through sync. If his game is a single place file rather than
synced files, ask him to close and reopen the place after an undo.

## Never without his clear yes

These destroy history or work, so they need his explicit yes after you have explained in plain
words what would be lost:

- `git reset --hard` and `git push --force` (named here only as things to avoid; kit-scan: allow)
- `git clean`, and `git checkout -- <files>` or `git restore` on uncommitted work
- deleting branches, or rewriting or squashing commits
- deleting files that hold his game content

There is almost always a safe way (a revert, or committing first); use it instead.

## Next

After a checkpoint: back to `verify-and-show` to offer the next step. After an undo: `remember`
and `lessons` for the dislike, then `new-request` if he wants a different version.
