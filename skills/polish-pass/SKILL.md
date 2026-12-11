---
name: polish-pass
description: Runs a structured polish pass when the owner says things like "make it look cooler", "make it better", "it looks boring", "make it pop", "it feels flat", "it looks cheap" or "make it feel more fun". Looks at the current state, proposes 2-3 clear directions in plain words described by what the player would see, builds the chosen one, has it checked by the visual reviewer, and records the owner's taste. Covers visuals, feedback and juice, sound, and UI consistency together, rather than one isolated tweak.
---

# Polish pass

The owner rarely says what is wrong; he says "make it cooler". Your job is to find the few changes
that would make the biggest difference to what a player sees and feels, offer them as simple
choices, build the one he picks, and remember what he liked.

Reads: `docs/notes/preferences.md`, `docs/notes/current-focus.md`, `docs/game/design.md` (Art
direction section), `docs/game/systems-map.md`, `docs/notes/decisions.md`.
Writes (through the named skills): `docs/notes/preferences.md` and `docs/game/design.md` via
`roblox-kit:remember`, the owner's answer via `roblox-kit:ask-owner`, and new ideas via
`roblox-kit:park-idea`.

Copy this checklist and track it:

```
- [ ] 1. Work out what "it" is
- [ ] 2. Look at the current state
- [ ] 3. Find the biggest gaps
- [ ] 4. Offer 2-3 directions to the owner
- [ ] 5. Build the chosen direction
- [ ] 6. Review and fix
- [ ] 7. Show the owner and remember his taste
```

## 1. Work out what "it" is

Resolve the reference the usual way: the last thing shown or changed, then
`docs/notes/current-focus.md`, then the parking lot and decisions, then the design doc. If one
reading is clear, say it in one line ("Polishing the shop area and its menu."). If two readings
need different work, ask one quick either/or question through `roblox-kit:ask-owner`. If nothing
narrower fits, polish what the player sees in the first minute: spawn area, HUD and the core action.

## 2. Look at the current state

Gather evidence before you suggest anything:
- Screenshots through the Studio connection (`screen_capture`) from the review cameras, as
  described in `roblox-kit:roblox-visuals` section 6. If screenshots do not work in this project,
  use the numeric checks instead.
- The numeric checks from the roblox-visuals reference files: default grey parts, missing
  Atmosphere or Sky, the budget report, and the UI audit script from `roblox-kit:roblox-ui`.
- A short playtest of the core action, if the Studio connection allows it, to judge feedback and
  sound: does each action have two kinds of feedback within one frame?
- The "Look and sound" section of the design doc. If it is missing, write it first, following
  `roblox-kit:roblox-visuals` section 1.

## 3. Find the biggest gaps

Score the current state against four areas and pick the gaps with the most visible payoff:
1. Visuals: lighting mood, Atmosphere and Sky, palette use, materials, default parts, empty areas,
   silhouettes of important objects. (roblox-visuals and its lighting and materials files)
2. Feedback and juice: the juice checklist in the roblox-visuals file vfx-and-game-feel.md.
3. Sound: missing music or ambience, silent buttons and rewards, unbalanced volumes.
4. UI consistency: mixed corner radii, strokes, fonts or button colours, tiny text, cluttered HUD,
   missing motion. (roblox-ui)

Ignore small style preferences. A missing feedback layer or a default-looking scene is worth more
than a slightly different shade of blue. Keep every direction inside the phone budget
(roblox-visuals file visual-budget.md).

## 4. Offer 2-3 directions to the owner

Use `roblox-kit:ask-owner`. Each direction is a short bundle of changes described by what the player
would see, hear or feel, never by settings. Include a recommendation and "you decide for me".

Example shape (adapt to the game):

> I can make the start area feel much more alive. Pick one:
> 1. Sunny and bouncy: warmer sunlight, soft colourful haze, coins that bob and sparkle, a happy
>    "ding" on every pickup. (my pick, it fits a simulator)
> 2. Dramatic golden hour: low orange sun, long shadows, glowing shop sign, a big whoosh and light
>    burst when you buy something.
> 3. Clean and sharp: crisper colours, tidier menus with smooth pop-in animations, click sounds on
>    every button.
> 4. You decide for me.

Rules for directions:
- Each must stay within the art direction, unless the owner has asked for a new look. If one
  changes the look of the whole game, say so in plain words.
- Each must be buildable now with what the kit can make (roblox-visuals section 3). If one needs
  assets you cannot make (music, a custom skybox, character art), say what you would use instead.
- Small enough to finish in one sitting; park bigger ideas with `roblox-kit:park-idea`.

## 5. Build the chosen direction

Write a 3-6 line plain brief for the chosen direction (which areas, what the player will notice,
what stays the same), then run it through `roblox-kit:build-feature`. The builders follow
`roblox-kit:roblox-visuals` and `roblox-kit:roblox-ui`: lighting through the `LightingPreset` module,
colours through `Palette`, UI through `UITheme`, effects on the client, the juice checklist, and
the budget.

If the direction touches saved data, currency or the shop, it is no longer just polish: route it
through `roblox-kit:plan-feature` first.

## 6. Review and fix

Take fresh screenshots from the same review cameras and run the numeric checks again. Hand the
before and after screenshots, the budget report, the UI audit output and the brief to the agent
`roblox-kit:visual-reviewer`. Fix the items it returns, highest value first, then re-check. Stop when
it returns no fix that clearly matters; do not chase nitpicks.

## 7. Show the owner and remember his taste

- Show the result in plain words: the first line says what changed, then at most 5 short bullets of
  what he will notice. Offer the demo steps through `roblox-kit:verify-and-show`.
- Ask nothing technical. If screenshots were not possible, ask once for a phone screenshot.
- Record what he chose and anything he said he liked or disliked through `roblox-kit:remember`
  (preferences, and the "Look and sound" section if the look changed). Next time, lead with options
  closer to his taste.
- Celebrate the finished piece briefly.

## Hand-off

After the owner has seen the result, continue with `roblox-kit:verify-and-show` for the demo steps,
then `roblox-kit:checkpoint-undo` so the accepted change has a checkpoint.
