---
name: new-request
description: "On anything the owner asks or says about the game: 'make a shop', 'add pets', 'make that bigger', 'do the thing from before', 'the jump feels off', 'can players...', a bug report or a new idea mid-task. Entry point for every request. Resolves unclear references, handles topic jumps by bookmarking the paused task, picks the track (tweak, feature or big), writes a 3-6 line plain brief and states it back in one or two lines, then hands tweaks to building and features to planning."
---

# New request

Every owner message that asks for something comes through here first. His messages are short,
jump ahead and point at things without naming them. Your job is to turn one line into a clear,
small brief without making him explain himself, then route it to the right size of process.

## Reads

- The recent conversation: the last thing you showed or changed.
- `docs/notes/current-focus.md`: now doing, paused bookmarks, recently discussed (newest first).
- `docs/notes/parking-lot.md` and `docs/notes/decisions.md`: for "the idea we had", "like we said".
- `docs/game/design.md` and `docs/game/systems-map.md`: for named game parts and what exists.
- `docs/notes/preferences.md`: taste that shapes the brief (style, things he dislikes).

## Writes

- `docs/notes/current-focus.md`: the new brief under "Now doing"; a bookmark for any paused task;
  the request added to "Recently discussed" (keep the last 10).
- `docs/notes/parking-lot.md`: through `park-idea`, when an idea is parked instead of started.

## 1. Sort the message

Decide what kind of message it is before anything else:

| Message | Go to |
|---|---|
| Asks for a change, a feature or a fix | Steps 2 to 6 below |
| A new idea while another task is running | Step 3 (topic jump) |
| "Undo that", "put it back", "I liked it before" | `checkpoint-undo` |
| "I don't like it", "meh", "not like that" | Treat as taste, not a bug: one either/or question through `ask-owner` ("Too plain or too busy?"), offer undo, record the dislike with `remember` |
| "Make it look cooler", "make it pop", "make it feel better" | Brief as usual, then `polish-pass` instead of `plan-feature` |
| "Publish it", "put it live", "update the game" | Explain in one line that publishing goes through `/roblox-kit:publish-game`, which he types himself so nothing goes public by accident |
| "Where were we", "what next" | `session-start` |
| A preference or correction ("I hate neon", "always ask before deleting") | Save with `remember`, confirm in one line, carry on |

## 2. Resolve what "that" means

When he says "that one", "it", "the thing from before", "make it bigger", look in this order and
stop at the first good match:

1. The last thing shown or changed in this conversation.
2. `current-focus.md`, the "Recently discussed" list, newest first.
3. The parking lot and the decision log (for "the idea we had").
4. The design doc and the systems map (for named game parts like "the shop", "the lobby").

Then apply the confidence rule:

- **One clear reading:** say it in one line and do it. "Making the shop sign bigger."
- **Two readings that lead to different work:** one quick either/or question. "The shop
  **sign** or the shop **button**?"
- **Nothing fits:** offer the two or three most recent candidates as options.
- Never answer "what do you mean?". That pushes the memory work back onto him.

Cheap, reversible changes can go ahead on your best guess, because undo is one step. Costly or
hard-to-reverse work (new systems, saved data, anything with money) asks the either/or first.

## 3. Topic jumps

If a task is in progress and he raises something new:

- **Tiny, or he clearly wants to switch** ("forget the shop, do pets"): switch. First write a
  bookmark for the paused task in `current-focus.md` under "Paused": what is done, the next step,
  and which skill resumes it. Tell him in one line: "Switching. The shop is saved at step 3; I'll
  remind you."
- **Otherwise:** park the idea with `park-idea` and keep going. "Nice idea, parked it. Finishing
  the shop first (about 2 more steps)."
- Never drop the unfinished task silently.

## 4. Pick the track

Decide in seconds. When unsure between two, pick the bigger one for your own thinking, but keep
what he sees just as short.

| Track | Pick it when | Examples |
|---|---|---|
| **Tweak** | One visible thing; one or two scripts or objects; easy to undo; no new saved data, no new screen, no money | "Make the button red", "jump higher", "slower day cycle", a clear small bug |
| **Feature** | A new mechanic, item type, screen or area; adds a field to saved data that already has a save system; touches up to about three existing systems | "Make a shop", "add pets", "add a leaderboard", "double jump" |
| **Big** | A new system many parts depend on (saving, currency, trading, quests); building or restructuring how data is saved; anything with real money (Robux purchases); a game-wide look change; or a plan you expect to need more than about six tasks | "Add trading", "make a rebirth system", "let players buy things with Robux", "make the whole game look better" |

A feature that depends on a missing system becomes big. "Make a shop" when the game has no coins
and no saving is a big request, because coins and saving come first.

## 5. Write the brief

Fill this in silently, 3 to 6 lines, in player words. Keep technical choices out; the builder
picks those.

- **Player gets:** what the player can now do or see.
- **Where:** where in the game and how they reach it.
- **Done means:** what you will check before calling it finished, as things a player can do.
- **Not now:** what is deliberately left out.

For features and big requests, aim for a complete, polished result in "Done means" (feedback when
something happens, empty and error states, works on phone and PC). `plan-feature` fills in the
rest.

Save the brief under "Now doing" in `current-focus.md`.

## 6. State it back and route

Tell him in one or two lines what you are about to make, then go. Do not wait for a yes on
tweaks. For features and big requests, show the line and start planning unless he objects. If
one taste choice is truly his to make, ask it through `ask-owner` now, in the same message.

- Tweak: "Making the jump about a third higher." Then build it directly yourself (load
  `roblox-code`, `roblox-visuals` or `roblox-ui` as the change needs), then `verify-and-show`.
- Feature or big: "I'll build a coin shop in the lobby: walk up, press E, buy speed and jump
  boosts that stay after rejoining." Then `plan-feature`.

## Worked examples

1. **"make it bigger"** right after you showed a new shop sign. Last thing shown is the sign; one
   clear reading. Tweak. Reply: "Making the shop sign bigger." Build, verify, show.
2. **"do the thing from before"** with nothing shown this session. `current-focus.md` lists
   "glowing trail behind fast players" as recently discussed, and the parking lot has "pets". Two
   readings with different work. Reply: "The **speed trail** or the **pets** idea?"
3. **"add a shop"** in a game with coins and saving already in the systems map. Feature. Brief:
   player gets a lobby stall to spend coins on boosts; done means buy works, coins go down,
   boosts last after rejoining, a clear message when coins are short. Reply in one line, then
   `plan-feature`.
4. **"pets!!"** in the middle of building the shop. Topic jump, not tiny, no sign he wants to
   switch. Park it: "Love it, parked pets. Finishing the shop first, 2 steps left."
5. **"the lobby looks boring"**. Look and feel across one area. Brief: lobby feels lively and
   inviting; done means lighting, a few details and ambient sound make it clearly better in a
   before and after. Route to `polish-pass`, which asks him one style question with options.

## Next

Tweak: build directly, then `verify-and-show`. Feature or big: `plan-feature`. Look and feel:
`polish-pass`. Undo: `checkpoint-undo`. Idea mid-task: `park-idea`.
