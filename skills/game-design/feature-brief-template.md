# Feature brief template

One brief per feature, saved as `docs/game/features/<feature-name>.md` (lowercase, hyphens).
The `roblox-kit:game-design` skill writes it before `roblox-kit:plan-feature` plans the build, and updates the status and
result sections later. Keep it under one screen; the owner never needs to read it.

Copy everything below the line.

---

```markdown
# Feature: <name>

Status: idea | planned | building | testing | live | cut    Priority: P0-P4

## Player need
Which measure it should move: first-minute bounce, day-1 return, session time, day-7 return,
payer conversion.

## Player story
"As a new player I want ... so that ..."

## Design
Rules, numbers, what the screen shows, phone controls first, then gamepad and keyboard.

## Scope
In:
Out (goes to Later):

## Depends on and touches
Saved data, currency and shop, UI, networking, progression. Foundations to build first.

## Rules check
User text shown? (filter it) Paid random items? (odds and policy gate) Changes the content
rating? Any personal data? (do not collect) Any outside asset or music? (licence logged)

## Acceptance tests
Concrete steps that prove it works on a phone and a PC, with 2 players where social.

## Analytics
Events to log.

## Result after release
Measure before -> after. Keep, iterate or cut.
```
