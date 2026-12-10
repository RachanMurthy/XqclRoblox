# Compliance checklist

Seen Dec 2026. Run before every publish (Test or Live) and when a feature touches text, money,
saved data, outside assets or mature themes. Re-check the page linked in `SKILL.md` for any rule
you are unsure about; Roblox changed several of these in 2026.

Copy this list into your working notes and tick each item with how you checked it (file, test or
search). An item that does not apply is marked "n/a" with the reason.

## Content and rating
- [ ] Content ratings questionnaire is complete and matches what is in the game now.
- [ ] The rating reached matches the target in `docs/game/design.md` (usually Minimal or Mild).
- [ ] No romantic or sexual content and no private-space hangouts (bedrooms, bathrooms).
- [ ] Icon, thumbnails, title and description are accurate, show real gameplay, carry no reward
      bait and no disallowed imagery (blood, aimed guns, crosshairs, gore, toilets, casinos).

## Text and chat
- [ ] All player-to-player chat uses TextChatService; no custom chat bypass.
- [ ] Every player-typed, stored or outside string is filtered on the server before display;
      on filter failure nothing is shown; stored text is re-filtered when shown.
- [ ] The game is playable for players who cannot chat (emotes, pings, buttons).

## Privacy and data
- [ ] No personal data collected or stored; no free-text "about you" fields.
- [ ] Every data store is keyed by UserId; the list of stores with UserIds is in the systems map.
- [ ] Right-to-erasure deletion templates or the webhook cover every store holding UserIds.
- [ ] No player data sent to outside web services without need.

## IP and assets
- [ ] No copyrighted or trademarked characters, names, logos, music, sounds, fonts or footage.
- [ ] `docs/assets/LICENSES.md` lists the source and licence of every outside or generated asset.
- [ ] Free-model scripts inspected; no `require(<id>)`, `getfenv` or hidden web calls.

## Money
- [ ] Paid random items show odds in percent adding to exactly 100 %, before purchase.
- [ ] Luck boosts are explained and show the boosted odds while active.
- [ ] Paid random items and trading of paid items are gated by PolicyService
      (`ArePaidRandomItemsRestricted`, `IsPaidItemTradingAllowed`), with a free or earnable path.
- [ ] Ads hidden where `AreAdsAllowed` is false; subscriptions and commerce gated by PolicyService.
- [ ] Prices shown come from `GetProductInfoAsync`, not typed into the game.
- [ ] Developer product receipts are handled once only and every purchase is recorded.
- [ ] Game pass ownership is checked on the server.
- [ ] No purchase prompt in the first minutes of a first session; nothing pay-to-win in PvP.
- [ ] Subscription benefits match the description and need no extra tasks after payment.

## Links
- [ ] No off-platform links or "join our Discord / YouTube" text anywhere in the game.

## Result
Report to the calling skill: "clear", or each failed item with the fix. Failed items are P0 (they
break a Roblox rule) and are fixed before publishing.
