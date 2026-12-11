---
name: publish-game
description: "Publish the game", "put it on Roblox", "release it", "make it public", "push the update", "set up the shop", "game passes". Takes the game from the test place to the live place: pre-launch checklist, experience settings, icon, thumbnails and description, content rating draft, monetisation set-up with the 2026 programme changes, the owner's own click-by-click steps (account, verification, payouts, the publish click), analytics to watch after launch and update cadence. Started only by the owner's request because it has side effects.
disable-model-invocation: true
---

# Publish the game

This skill moves a build toward players. It has side effects on a live game, which is why only the
owner's request starts it. You prepare everything you can; the owner does the steps that need his
identity, money or final say.

Facts here were seen in Dec 2026. Roblox changed publishing requirements, ratings and earning
programmes several times in 2026, so open the linked page and check it before acting on any
number, menu path or requirement. Menus move; when the owner's screen does not match a step, ask
him what he sees and adapt.

## Notes you read and write

- Read: `docs/game/design.md` (rating target, money section, milestones),
  `docs/game/changelog.md`, `docs/notes/current-focus.md`, `docs/notes/decisions.md`.
- Write: `docs/game/changelog.md` (what shipped, date, version note), `docs/notes/current-focus.md`
  (launch status and what to watch), `docs/notes/decisions.md` (prices, release level), the
  design doc's change log (through `roblox-kit:remember`).

## Reference files

- [pre-launch-checklist.md](pre-launch-checklist.md): the 32-item check before going public, and the
  short check before every update.
- [owner-steps.md](owner-steps.md): click-by-click steps only the owner can do, in plain words.

## Who does what

The owner does himself, never you: signing in, the age check (face scan or ID), ID verification,
2-Step Verification, buying Roblox Plus or paying publishing fees, creating or owning the group,
payout and tax details, cashing out, accepting terms, creating an Open Cloud API key (it is a
password-like secret), submitting the content rating answers, the final "make public" or "release
to all ages" click, group revenue splits, and moderation appeals. You never handle codes, IDs,
keys or money, and you never ask him to paste them into chat.

You do: design, code, building, UI, analytics events, policy code, drafting the rating answers,
writing title and description, preparing thumbnails from real gameplay, playtest checklists,
publishing to the test place through Studio he has signed in to, reading analytics he shares, and
planning updates.

## 1. Test place and live place

Keep two separate experiences: Test (private) and Live. Because they are separate, Test has its own
saved data, so mistakes there cannot harm real players' progress.

1. Build and publish to Test first. Never try a saved-data change on Live.
2. Run the pre-launch or update check on a phone and a PC (`roblox-kit:verify-and-show` with `roblox-kit:playtester`).
3. Publish the same build to Live (Studio File > Publish to Roblox, done by the owner or with his
   signed-in Studio). Add a note to the version in Version History.
4. Old servers keep the old version until they close; for breaking changes the owner restarts
   servers from Creator Hub (exact button name: check this first).
5. Watch errors and day-1 return for 48 hours. If something broke, roll back in Version History
   (restoring creates a new version) and tell the owner in one line.

Source code in git is the real backup; Version History is the second line.
Re-check: https://create.roblox.com/docs/projects/version-history

## 2. Release levels (since 19 May 2026)

Explain these to the owner in plain words when he first asks to go public:
- Personal: anyone can publish for themselves.
- 16+ and Trusted Friends: account at least 2 days old, in good standing, age-checked.
- All ages (including Kids and Select): also ID verification, 2-Step Verification, Roblox Plus or
  Premium for 2 months in a row or a refundable 1,000 Robux fee, the full content questionnaire
  with Minimal, Mild or Moderate 9+, and an evaluation: 100 unique plays from highly engaged
  age-checked players within 60 days. An expedited review costs a refundable 50,000 Robux. For a
  group game the group owner must meet these.
Default plan: release to 16+ first, read the numbers for 1-2 weeks, then go to all ages.
Re-check: https://devforum.roblox.com/t/new-publishing-requirements-evaluation-process-for-games/4573166
and https://create.roblox.com/docs/production/publishing/publish-experiences-and-places

Group ownership is the standard choice once there are collaborators or revenue sharing; the owner
creates and owns the group and must pass verification himself.

## 3. Experience settings and store page

You prepare, the owner saves where his sign-in is needed.
- Studio first publish: File > Publish to Roblox, then name, description, genre, icon and thumbnail;
  the game starts private. Place file 100 MB or less; up to 5 new games per day.
- Creator Hub (create.roblox.com > Creations > the game): Audience > Access settings for devices.
  Turn on only devices that passed testing (phone, tablet, computer, console, VR).
- Optional during soft tests: Audience > Advanced Settings > "Exclude from recommendations".
- Title: short, original, says the genre or fantasy. Never "free Robux" or reward bait.
- Description: first line says what you do; then features and update notes; no keyword stuffing.
  Search understands plain language, so describe the gameplay plainly.
- Icon: one bold subject, readable when small, no small text (size: check this first on the
  current Creator Hub icon page).
- Thumbnails: 16:9 at 1920x1080, up to 10, real gameplay only, key content away from the bottom
  edge. A custom thumbnail is needed to be recommended at all. Turn on thumbnail personalization
  with 2-5 active thumbnails; refresh them with each major update. Video thumbnails: real gameplay,
  no voice-over, no music with lyrics, 3 uploads a month.
  Re-check: https://create.roblox.com/docs/production/promotion/thumbnails
- Genre tags accurate; wrong tags raise bounce.

## 4. Content rating

You draft the answers from what is in the game and walk the owner through submitting them (owner
steps, section D). Target Minimal or Mild for the widest audience. Retake whenever content changes.
Run `roblox-kit:roblox-rules` first so the answers match the game.
Re-check: https://create.roblox.com/docs/production/promotion/content-maturity

## 5. Money set-up (seen Dec 2026)

Every paid item is optional, fair and earnable in play where possible. Plan items in the design
doc's money section, then build them with `roblox-kit:roblox-code`. Creators keep about 70 % of in-game Robux
sales. Show every price from `GetProductInfoAsync`.

- Game pass: one-time, permanent perk. Check ownership on the server.
- Developer product: repeatable (currency, revive, skip). Receipts must be handled once only and
  recorded in saved data, because Roblox does not record them for you.
- Subscription: monthly benefits. Robux price from 49 Robux (70 % share), or local-currency tiers
  of 2.99, 4.99, 7.99, 9.99 or 14.99 USD (70 % first month, 100 % after; local currency needs an
  ID- or phone-verified creator). Same benefits on all platforms, no tiers of one subscription,
  benefits cannot be taken back.
  Re-check: https://create.roblox.com/docs/production/monetization/subscriptions
- Private servers: free or a monthly Robux fee; keep them cheap so friend groups play together.
- Paid access: only for a game that already has fans.
- Immersive ads: needs a public game, owner 13+, ID-verified with 2-Step Verification, approved
  rating questionnaire and 2,000 unique monthly visitors; paid on the 25th of the next month.
  Re-check: https://create.roblox.com/docs/production/monetization/immersive-ads
- Rewarded video ads exist; the rules are not confirmed. Check this first before planning them.
- Managed pricing (Creator Hub > Monetization > Managed Pricing): opt-in price tuning and regional
  prices. Developer products then need prices read in code; games with gifting or trading must use
  the User Price Level API first. Re-check: https://create.roblox.com/docs/production/monetization/managed-pricing

2026 programme changes (each dated):
- Roblox Premium closed to new sign-ups on 30 Apr 2026; Roblox Plus (4.99 USD a month) replaced
  it. Treat old "Premium Payouts" guides as outdated; whether existing Premium payouts continue is
  not confirmed, so check this first.
  Re-check: https://about.roblox.com/newsroom/2026/04/introducing-roblox-plus-subscription
- Roblox Plus sign-up bonus (Apr 2026): 250 Robux a month for each Plus subscription started in
  the game through `PromptRobloxSubscriptionPurchase`, for the subscriber's first 3 months (up to
  750). Plus subscribers get private servers free in supported games; the creator earns up to 100
  Robux per Plus subscriber who spends 60+ minutes in a paid private server in 30 days.
- Creator Rewards (seen Dec 2026, automatic, no sign-up): 5 Robux per Active Spender (spent 9.99
  USD or more in 60 days) who plays 10+ minutes in a day, if the game is one of their first three
  that day; plus Audience Expansion, 35 % of a new or returning player's first 100 USD of purchases
  over 60 days, for games averaging 100+ daily players. Held 60 days.
  Re-check: https://create.roblox.com/docs/creator-rewards
- Cashing out (DevEx): 30,000 earned Robux minimum, age 13+, verified email, tax form; 0.0038 USD
  per Robux (0.0054 for some purchases by verified US 18+ players); one request per month. The
  owner does this himself (owner steps, section E).
  Re-check: https://create.roblox.com/docs/production/monetization/developer-exchange

Fair-price norms from developer practice (not official): passes 25-500 Robux, a starter pack
under 100 Robux, currency packs with better value at higher tiers. Contextual offers (a skip after
3 fails) beat shop spam. Prices are a business decision: propose them with a reason, the owner
approves through `roblox-kit:ask-owner`.

## 6. Steps for the owner

When a step needs the owner, follow [owner-steps.md](owner-steps.md): explain each term first, give
one step at a time, say what he will see, and what to send back. Never ask for codes or keys.

## 7. After launch

Analytics live in Creator Hub > Analytics. Order of attention, re-checked after every update:
1. Day-1 return and average session time (Retention and Engagement pages).
2. Day-7 and day-30 return.
3. Payer conversion and average spend per payer (Monetization).
4. Where players come from and play-through from Home recommendations (Acquisition).
Also read the onboarding Funnels page for where new players drop off, and Insights alerts.
Benchmarks need 100+ daily players and do not affect ranking. Players who came from ads do not
count toward ranking signals. A temporary dip when impressions grow is normal.
Third-party benchmarks (GameAnalytics 2025, not Roblox): median day-1 return about 4-11 %, top-10 %
games about 15-19 %. Do not promise big numbers; report trends from his own data.
Re-check: https://create.roblox.com/docs/production/analytics and https://create.roblox.com/docs/discovery

Check at 24 hours and 7 days after launch and after each update. Give the owner a 3-line summary:
the one number that matters most, what it means, what you suggest next.

## 8. Update cadence

- Small content drops weekly to monthly, whatever is sustainable; sustainable beats ambitious.
- Bug and quality fixes as needed; a major update every few months; seasonal or limited events.
- Traffic peaks on Saturdays; releasing before the weekend is common developer practice (not
  official advice).
- Post update notes in the description and an in-game "what's new".
- Plan the first update before launch. Rank update work with the `roblox-kit:game-design` priority rule.
Re-check: https://create.roblox.com/docs/production/game-design/liveops-essentials

## Flow

1. Confirm the target (Test or Live, release level) in one line.
2. Run `roblox-kit:roblox-rules` and the pre-launch checklist; fix P0 items first.
3. Prepare store page, rating draft and money items.
4. Walk the owner through his steps one at a time.
5. Publish to Test, verify, then Live; note the version.
6. Record what shipped, then celebrate briefly.

## Hand-off

Before publishing, hand to `roblox-kit:verify-and-show` for the final playtest. After publishing, hand to
`roblox-kit:remember` to update the changelog, current focus and design doc.
