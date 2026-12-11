# Pre-launch checklist

Seen Dec 2026. Use the full list before the first public release and before moving to all ages.
Use the short update check before every later update. Copy the list into your working notes and
tick each item with how you checked it. Items marked P0 block publishing.

## Full list (first public release)

Design and first minutes
1. One-sentence pitch and core loop are in `docs/game/design.md`.
2. A new player reaches the core action in under 60 seconds (timed on a phone).
3. First reward within 2 minutes; first upgrade or celebration within 5 minutes.
4. The next goal is always visible.
5. Onboarding funnel events are logged and show in the Funnels page.

Saved data (P0)
6. Saving tested: leave and rejoin, server close, session locking.
7. No data loss on data store errors (retries, protected calls).
8. Saved-data layout carries a version number.

Money (P0 where it applies)
9. Developer product receipts handled once only; purchases recorded.
10. Game passes checked on the server.
11. All prices read from MarketplaceService.
12. Paid random items show odds adding to 100 % and are PolicyService-gated.
13. Ads, subscriptions and commerce PolicyService-gated (if used).

Rules (P0, details in `roblox-kit:roblox-rules`)
14. All player text filtered on the server.
15. Chat uses TextChatService; the game works for players who cannot chat.
16. No personal data; right-to-erasure templates or webhook set.
17. No off-platform links.
18. Asset licence log complete; no copyrighted content.
19. Free-model scripts audited.

Security and devices
20. Remotes validated on the server; basic anti-exploit checks.
21. Phone UI: large touch targets, nothing hidden behind chat or the joystick.
22. Gamepad navigation works (console).
23. Keyboard and mouse work on PC.
24. Low-end phone performance acceptable; join time short.
25. Playable devices set to only the devices tested.

Store page and rating
26. Content ratings questionnaire done; rating matches the target.
27. Icon and 3-5 thumbnails (16:9, real gameplay); thumbnail personalization on.
28. Title, description and genre accurate; no reward bait.

Release
29. Social features tested with 2 or more players.
30. Tested in the Test place, then published to Live; version note added.
31. The owner has completed the verifications for the chosen release level.
32. Post-launch plan: measures to check at 24 hours and 7 days; first update planned.

## Short update check (every update)

- [ ] Change tested in the Test place on a phone and a PC.
- [ ] Saving still works (leave, rejoin); any saved-data change is backward-compatible.
- [ ] New text, money, data or assets passed `roblox-kit:roblox-rules`.
- [ ] Content rating retaken if content changed (this pauses ads eligibility for a while).
- [ ] Thumbnails and description updated if it is a major update; update notes written.
- [ ] Version note added in Version History; rollback plan known.
- [ ] Measures to watch for 48 hours written to `docs/notes/current-focus.md`.

## Result

Report to `roblox-kit:publish-game`: all clear, or the failed items with fixes. Fix P0 items before any
public publish; P1 and lower items can ship if the owner agrees, logged in
`docs/notes/decisions.md`.
