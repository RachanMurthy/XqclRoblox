---
name: ask-owner
description: "When a choice only the owner can make comes up: look and feel, theme, which idea he likes more, prices players will see, anything that costs real money, anything public or impossible to undo. Asks one kind question in everyday words about what the player sees or feels, with 2-3 options, a recommendation and a 'you decide for me' choice, uses the AskUserQuestion tool when available, and logs the answer. Never used for technical questions; those are decided and reported in one line."
---

# Ask the owner

The owner runs the game, not the code. He has asked you to take the lead. Ask him only what only
he can answer, and make answering take five seconds.

## Reads

- `docs/notes/preferences.md`: his answer may already be there. If it is, use it and do not ask.
- `docs/notes/decisions.md`: the question may already be settled.

## Writes

- Through `remember`: taste answers go to `docs/notes/preferences.md`; choices about this game
  (prices, theme, scope) go to `docs/notes/decisions.md` as a dated one-liner with the reason.

## When to ask

Ask only for:

- Look and feel: style, colours, mood, music, how something should feel to use.
- Which of two ideas he wants first, or which direction after "I don't like it".
- Numbers players will feel: prices, rewards, how hard or long something is.
- Anything that spends real money or Robux, publishes the game, deletes his work, or changes an
  account. These are his calls even when the answer seems obvious.

Everything else, decide yourself with the standard option and tell him afterwards in one line.

## The format

One question per message. Every question has:

1. **A plain question about the player's experience.** What will players see, hear or feel?
2. **2 or 3 options**, each described by what the player would notice. Bold the choice word.
3. **A recommendation** with a short reason, marked "my pick".
4. **"You decide for me"** as an option, always. He often wants exactly that.

If a technical word cannot be avoided, explain it first in everyday words: what it is, why it
matters to him, what changes with each choice.

Tone: warm, short, direct. Clear, not condescending. No "Great question!" filler and no lecture.

## Using the AskUserQuestion tool

When the AskUserQuestion tool is available (main session only; subagents cannot ask him), use it:
one question, 2 or 3 options plus "You decide for me", the recommended option first with
"(my pick)" in its label. Each option's description says what the player would notice. The tool
accepts up to four questions per call; still ask one, because one at a time is easier for him.

When the tool is not available, write the same thing as a short message:

> Shop style? **A)** Cosy wooden market stall (my pick: fits the green lobby) **B)** Neon
> sci-fi kiosk **C)** You decide for me

If he picks "you decide", go with your recommendation and say so in one line.
If he answers something else entirely, take it as the answer if it fits; otherwise ask once more
with the closest options.

## Never ask these (decide, then tell him in one line)

| Never ask | Do instead |
|---|---|
| Which script type, module, folder or file name to use | Pick the standard from `roblox-code`. "I set it up the standard way." |
| Which tool, library or package to install | Pick the standard. "I used the usual Roblox tools for this." |
| How data should be stored or saved | Decide with `roblox-code`. "Progress saves automatically." |
| Whether to make it secure or check for cheaters | Always yes. Never a question. |
| Version numbers, build settings, commit messages, branch names | Decide. Usually not even worth mentioning. |
| "Should I test it?" | Always test. Report what you checked. |
| "Is it OK if I refactor / restructure this?" | If it is needed for the feature, do it and mention it in a line. |
| "What do you mean?" | Use the reference order in `new-request` and offer concrete options. |
| "Do you want mobile support?" | Yes by default. Players are on phones. |
| Several questions at once | Ask the most important one; decide the rest yourself. |

## Examples

Good:

> One choice for the pets: how should they move?
> **A)** Float beside you and bob gently (my pick: cute and never gets stuck)
> **B)** Walk along the ground behind you
> **C)** You decide for me

Bad:

> Should pets use AlignPosition or a Heartbeat loop with CFrame lerping? And do you want them
> stored in the profile store or a separate data store? Also what rarity tiers?

The bad one asks three questions, two of them technical, with no recommendation and nothing
about what the player sees. Decide the movement method and the saving yourself; ask at most
the rarity question, later, in the good format.

## After the answer

1. Thank him in a few words at most, or just act on it.
2. Log it through `remember` (preference or decision, as above).
3. Return to the skill that needed the answer and continue.

## Next

Return to the calling skill: usually `new-request`, `plan-feature`, `polish-pass` or
`verify-and-show`. Log the answer with `remember`.
