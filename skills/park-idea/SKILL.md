---
name: park-idea
description: "When the owner mentions a new idea while another task is running ('oh and pets', 'later we should...', 'what if...'), says 'save that for later', or asks 'what ideas do we have', 'what was that idea'. Captures the idea in one dated line in the parking lot, bookmarks the current task so it is not lost, confirms in one sentence and keeps going; offers parked ideas when a task finishes. Keeps new ideas from being lost or derailing the work in progress."
---

# Park an idea

Ideas arrive mid-task. Losing them is frustrating; chasing every one means nothing gets finished.
The parking lot holds them so his head does not have to, and so the current task stays on track.

## Reads

- `docs/notes/parking-lot.md`: to avoid duplicates and to list ideas when asked.
- `docs/notes/current-focus.md`: the task in progress.

## Writes

- `docs/notes/parking-lot.md`: the idea, one line.
- `docs/notes/current-focus.md`: a bookmark for the current task if it is not already there.

## Parking a new idea

1. **Decide: park or switch.** `new-request` normally decides this. Switch only if the idea is
   tiny (under a minute, no risk) or he clearly wants to switch now. Otherwise park.
2. **Write one line** at the top of the "Open" list in `parking-lot.md`:
   `- 2026-12-10: Pets that follow you around (said while building the shop)`
   Use his words where you can, so he recognises it later. Add a few words of context only if the
   idea would be unclear without them. If the same idea is already there, add nothing new; just
   update its wording if he added detail.
3. **Bookmark the current task** in `current-focus.md` if it has no up-to-date bookmark: what is
   done and the next step.
4. **Confirm in one sentence and carry on:** "Love it, parked **pets**. Finishing the shop first,
   about 2 steps left."

Do not start planning or researching the parked idea now. That would derail the current task.

## Offering parked ideas

- When a task is accepted (`verify-and-show`) and nothing is paused, offer one parked idea that
  fits: "Earlier you mentioned **pets**. Want that next?"
- At session start, `session-start` may offer one as the alternative next step.
- Offer one at a time. A list of ten ideas is a wall he will skip.

## "What ideas do we have?"

Show the open ideas as a short numbered list, newest first, at most seven, in plain words. If
there are more, say how many more and offer to show them. End with: "Want to start one?"

## Statuses

Keep two sections in `parking-lot.md`:

- **Open:** ideas not started.
- **Done or dropped:** move an idea here, with the date, when it is built (point to its changelog
  line) or when he says he no longer wants it.

When he picks an idea, move it out of "Open" and hand it to `new-request` as a fresh request.

## Pruning

During the tidy pass from `remember` (about every 10 sessions):

- Keep "Open" ideas unless they no longer fit the game (for example the design doc changed
  direction). For those, ask him once, in one line with the list: "These older ideas don't fit
  the game anymore. Drop them?" Never delete an idea without that yes; it is his.
- Trim "Done or dropped" to the last 20 entries; git keeps the rest.

## Next

Return to the task in progress (usually `build-feature` or `verify-and-show`). If he picked a
parked idea to start, go to `new-request`.
