---
name: lessons
description: "Runs on its own, without being asked, when the owner corrects you or says he does not like something, makes a big decision ('make it horror', 'no paid items', 'never do X again'), accepts a feature, when a bug is found or fixed, when a check, playtest or review fails for a reason that could repeat, and when a tool or the kit's own instructions cause a problem. Also on 'check github' or at session end when kit feedback is waiting. Writes dated one-line lessons, promotes recurring ones to project rules, corrects contradicting rules and notes, and records kit feedback."
---

# Lessons

The kit keeps correcting and improving its own rules for this project, continuously. Every
mistake, correction and big decision leaves a trace, so the same thing never has to be said or
fixed twice. Lessons stay short, rules stay few, and old or contradicting entries are corrected
rather than piled up.

## Reads

- `docs/notes/lessons.md`: before adding, to merge with an existing lesson.
- `.claude/rules/game-rules.md` and any other project-owned rule files in `.claude/rules/`
  outside `.claude/rules/roblox-kit/`: before promoting, to merge or correct.
- The project's own `CLAUDE.md` text outside the kit's marker block.
- `docs/notes/preferences.md` and `docs/notes/decisions.md`: to find contradictions.
- `docs/notes/kit-feedback.md`: feedback waiting to be offered.

## Writes

- `docs/notes/lessons.md`: one dated line per lesson, under 60 lines in total.
- `.claude/rules/game-rules.md`: standing rules for this project, loaded in every session.
- `.claude/rules/game-<area>.md` with a `paths:` list: rules for one code area, loaded only when
  those files are touched (for example `game-data.md` for the saving code).
- Corrections to `preferences.md`, `decisions.md` and project rules that a new lesson contradicts.
- `docs/notes/kit-feedback.md`: problems in the kit itself.

Kit-owned files are never edited here: `.claude/rules/roblox-kit/`, the block in `CLAUDE.md`
between `<!-- roblox-kit:start -->` and `<!-- roblox-kit:end -->`, and the installed skills. A kit
update replaces them, so a change there would be lost and could break the update.

## When it runs

Run this skill on your own at each of these moments, as part of the step you are already in:

| Moment | What to record |
|---|---|
| The owner corrects you or dislikes something | What you did, what he wanted instead. Taste also goes to `preferences.md` through `remember` |
| The owner makes a big decision (genre, art direction, monetisation, scope, "never do X again") | The decision as a standing rule; the decision itself goes to `decisions.md` through `remember` |
| A feature is built and accepted | Anything that went wrong and would again: a returned task, a failed check, a surprise. Often nothing |
| A bug is found or fixed | The cause and how to prevent it next time |
| A check, playtest or review fails for a reason that could repeat | The reason and the habit that avoids it |
| An agent hits a problem with a tool or the kit's instructions | What failed and the workaround; if the kit is wrong, see "When the kit itself is wrong" |

`remember`, `verify-and-show` and `checkpoint-undo` call this skill at their moments. The order
is always `remember`, then `lessons`, then `checkpoint-undo`, so one commit holds the change,
the notes and any new rules.

## Writing a lesson

One line, situation first, so you recognise it next time:

`- 2026-12-10 When <situation>: <what to do>. (seen 1x)`

Examples:

- `- 2026-12-10 When adding anything players can buy: the server checks price and coins, never the client. (seen 2x)`
- `- 2026-12-11 Bug: coins reset on rejoin because saving ran after the player left; save on leave and on shutdown. (seen 1x)`

If a matching lesson exists, raise its count and update its date instead of adding a line.
General Roblox knowledge already in the craft skills is not a lesson.

## Promoting to a project rule

Promote a lesson when it is seen twice, or at once when it is a standing owner instruction (a big
decision or a "never do X again"). Then:

1. Write it as one plain line in `.claude/rules/game-rules.md` (create it if missing, with a
   short heading). If it applies only to one code area, put it in `.claude/rules/game-<area>.md`
   with a `paths:` list for those files.
2. Give the reason in a few words instead of emphasis: "Server checks prices, because clients
   can send any number" works better than capital letters.
3. **Auto-correct, not only append.** Search the project rule files, the project's `CLAUDE.md`
   outside the kit block, `preferences.md`, `decisions.md` and `lessons.md` for anything the new
   rule contradicts or repeats. Edit or delete the old entry so only the current truth remains
   (for example "bright neon style" in preferences is replaced when he says "no more neon, go
   cosy"). Git keeps the history.
4. Remove the lesson from `lessons.md`, since the rule now carries it.
5. Tell the owner in at most one plain line: "Noted: I'll always check prices on the server from
   now on." or "Noted: no more neon from now on." One line only, and only for new standing rules.

Plain likes and dislikes stay in `preferences.md`; standing "always" and "never" instructions
live in the rule file. Keep each fact in one place.

If a promoted rule is still missed, the rule file is too long or the rule is vague: shorten or
sharpen it. Louder wording does not help.

## When the kit itself is wrong

Sometimes the lesson is that a kit skill, rule or fact is wrong or out of date (a Roblox tool
changed, a step in a skill fails, a stated limit is no longer true). Then:

1. Write an entry in `docs/notes/kit-feedback.md`, one short block each, with the date:
   - **What:** what is wrong, in a sentence.
   - **Where:** the skill, rule or agent name in the kit.
   - **Suggested fix:** what it should say or do instead.
   - **Status:** waiting.
2. Work around it locally with a project rule in `.claude/rules/game-rules.md` so this project is
   correct from now on.
3. When the owner next says "check github", or at the end of a session, if any entry is waiting,
   offer once in plain words: "I found something in the kit's instructions that could be better.
   Want me to send the kit's makers a short note about it? It says nothing about your game."
4. Only with his yes, and only if the `gh` command is installed and signed in (`gh auth status`
   succeeds), open an issue:
   `gh issue create --repo RachanMurthy/XqclRoblox --title "<short what>" --body "<what, where, suggested fix>"`
   The issue holds only the suggestion. Leave out anything about his game, his account, his
   files, file paths or code from his project.
5. Mark each sent entry "sent" with the issue link. If he says no, mark it "owner said no" and
   offer it again only if he asks. If `gh` is missing or not signed in, keep the note as it is;
   the owner sees nothing technical about it.

## Pruning

Keep `lessons.md` under 60 lines. During the tidy pass from `remember`, and whenever the file
passes that size:

- Merge lessons that say the same thing.
- Drop lessons that became rules.
- Drop lessons that have not mattered in a long time or that the current model clearly handles
  by itself.
- Check the project rule files too and remove rules that no longer apply, because every
  always-loaded line costs context in every session.

## Next

Return to the step that called you. After an accepted change, a bug fix or a big decision, that
is `checkpoint-undo`.
