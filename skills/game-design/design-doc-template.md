# Design doc template (structure of docs/game/design.md)

The `roblox-kit:game-design` skill owns this structure. Create `docs/game/design.md` from it when missing;
when it exists, keep the owner's content and add missing sections in this order. Write in plain
words a player would understand. Keep each section short; detail belongs in feature briefs under
`docs/game/features/`.

Copy everything below the line.

---

```markdown
# <Game name>

Last updated: YYYY-MM-DD    Stage: pitch | prototype | vertical slice | soft launch | live

## Pitch
One sentence a player would understand.

## Who plays
Age band, devices (phone first), what they play now.

## Core loop
Players [action] to earn [reward] to [upgrade] so they can [action better or bigger].

- 30-second loop:
- 5-minute loop:
- Session loop (daily goal):
- Long-term loop (collections, rebirth, seasons):

## What makes it different
The one twist that is not in the games it resembles.

## First 60 seconds
Spawn -> first action (by 30-60 s) -> first reward (by 2 min) -> first upgrade or moment of joy
(by 5 min) -> next goal shown.

## Progression
Currencies, levels, unlocks, rebirth.

| Source (currency in) | Sink (currency out) | Notes |
|---|---|---|

## Social hooks
Co-op, trading, visiting, leaderboards, party play. How it works for players who cannot chat.

## Return hooks
Tomorrow: daily reward, unfinished progress, next goal.
Next week: collections, quests, events, resets.

## Money (optional and fair)
| Item | Type (pass / product / subscription / private server) | Price | Why it is fair | Earnable in play? | Policy gate |
|---|---|---|---|---|---|

## Content rating target
Minimal / Mild / Moderate, and anything in the game that affects it.

## Look and sound
Style, mood, colour, music feel. Licensed or original sources only (log in docs/assets/LICENSES.md).

## Milestones
| Milestone | Goal | Features | Exit check | Owner demo |
|---|---|---|---|---|
| Prototype | 30-second loop fun for 5 minutes | | | |
| Vertical slice | One zone at final quality | | | |
| Smallest fun version | Fun for 10 minutes, one progression track, one social hook | | | |

## Later
Ideas kept for after the current milestone (one line each).

## Success measures
Targets for day-1 return, session length, first-minute bounce, set from our own data after week 1.

## Open questions for the owner
One line each; ask one at a time when relevant.

## Change log
- YYYY-MM-DD: what changed, why.
```
