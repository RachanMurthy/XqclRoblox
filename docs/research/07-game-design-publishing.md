# 07 - Roblox game design, production and publishing (late 2026)

Research date: 2026-12-10. All "seen" dates below are this date unless stated.
Primary sources: create.roblox.com/docs, Roblox DevForum staff announcements, about.roblox.com newsroom.
Anything not confirmed on a primary source is marked **UNVERIFIED**. Roblox changes policies often
(2026 alone brought age-checked chat, Roblox Plus, new publishing requirements and IARC ratings), so
skills built from this file must tell the agent to re-check the linked doc before acting on a rule.

---

## Key takeaways for the kit

1. **Design for the first 60 seconds.** Discovery ranks games on first-play bounce rate measured at
   under 60 s and 61-180 s. The player must be doing the core action within about 30-60 s of spawning.
2. **Core loop = minute-to-minute action + most repeated action + progression engine** (Roblox's own
   definition). Prototype this loop before anything else; no shop, no story, no extra maps first.
3. **Mobile first.** Most Roblox players are on phones. Big touch buttons, visual UI, little text, no
   overlap with chat/player list; then add gamepad and keyboard. Optimise for low-end devices.
4. **Social by default.** Single-player games struggle on Roblox. Build co-op, trading, visiting,
   leaderboards or party play into the core loop. "Intentional co-play days" is a ranking signal.
5. **Discovery signals (Recommended for You):** play-through rate, first-play bounce, play days per
   user (D1, D2-7, D8-28), playtime per user (capped 60 min/day), co-play, qualified sessions, spend
   days, Robux per user. All are per-user averages, so a small game with engaged players can grow.
6. **Watch D1 retention and average session time first**, then D7/D30, then payer conversion and
   ARPPU, then acquisition. Check all of these after every update.
7. **Realistic benchmarks** (GameAnalytics 2025, third party): median D1 is only about 4-11 % and
   median D7 about 0.4-1.8 % depending on session length. Top-10 % games reach about 15-19 % D1.
   Do not promise the owner big numbers.
8. **MVP rule:** ship the smallest version where the core loop is fun for 10 minutes, with one
   progression track and one social hook. Everything else goes on a "later" list.
9. **Prioritise by (impact on D1/session time) / (effort).** Bugs that block play beat everything.
10. **Every monetisation item must be optional and honest.** Game passes (one-time), developer
    products (repeatable), subscriptions (monthly), private servers, paid access, immersive ads,
    Roblox Plus sign-up bonus. Creators keep about 70 % of in-game Robux sales.
11. **Paid random items (eggs, crates, spins) need odds shown as percentages summing to 100 % before
    purchase**, and must be blocked for players where `PolicyService:GetPolicyInfoForPlayerAsync()`
    returns `ArePaidRandomItemsRestricted = true` (offer a free/earnable path instead).
12. **Use PolicyService gates** for paid random items, trading of paid items, subscriptions, commerce
    and ads (`AreAdsAllowed`). Never hard-code region checks.
13. **Roblox Premium is closed to new sign-ups (April 2026); Roblox Plus ($4.99/month) replaced it.**
    Creators earn 250 Robux/month for 3 months per Plus sign-up started in their game via
    `PromptRobloxSubscriptionPurchase`. Treat old "Premium Payouts" guides as outdated.
14. **Creator Rewards:** 5 Robux per Active Spender who plays 10+ minutes in a day (if your game is one
    of their first three that day), plus Audience Expansion (35 % of a new/returning user's first
    $100 of purchases in 60 days, for games averaging 100+ DAU). Automatic, no enrollment.
15. **All player-to-player text must go through TextChatService** (stated by Roblox, January 2026).
    Never build a custom chat that bypasses it.
16. **Filter all other user-entered text** (pet names, signs, plot names) on the server with
    `TextService:FilterStringAsync` then `GetNonChatStringForBroadcastAsync` / `ForUserAsync`.
    Unfiltered games may be removed.
17. **No off-platform links in-game** (Discord, X, YouTube) since 23 Feb 2026. Links are allowed only
    on the game page and are visible only to age-checked 13+ users.
18. **Store no personal data.** Store only UserId-keyed game data. Configure RTBF deletion templates
    so DataStore keys are erased automatically when Roblox sends a right-to-erasure request.
19. **No copyrighted characters, brands, music or assets.** Credit is not permission. Use own assets,
    Roblox-licensed Creator Store audio, or assets with clear rights. AI-altered copies still infringe.
20. **Complete the Content Ratings Questionnaire honestly.** Unrated games are restricted for all
    players. Minimal/Mild ratings reach Roblox Kids (5-8) and Select (9-15). Aim for Minimal/Mild for
    a broad audience.
21. **Going public has owner-only steps:** age check (face or ID), 2-Step Verification, ID
    verification and Roblox Plus/Premium or a refundable 1,000 Robux fee for all-ages release, then
    an evaluation phase with 16+ players (100 unique plays from highly engaged players in 60 days).
22. **Thumbnails:** 16:9, 1920x1080, up to 10, must show real gameplay, no text at the bottom edge.
    Use thumbnail personalization with 2-5 active thumbnails. A custom thumbnail is required to be
    recommended at all.
23. **Titles:** original, describe the game; never "free Robux"-style titles (they get less exposure).
    Clones of existing games are deprioritised.
24. **Ship updates safely:** build in a separate test experience (or test place), playtest on phone +
    PC, then publish to live. Version History lets you roll a place back in minutes.
25. **Group ownership is preferred** for anything with collaborators or revenue sharing, but the group
    owner (the owner of the business) must personally meet verification rules.
26. **Live-ops cadence:** small content drops weekly to monthly (whatever is sustainable), QoL and bug
    fixes as needed, a major update every few months. Traffic peaks on Saturdays.
27. **The AI never touches money, IDs or verifications.** The owner does account, age check, ID, 2SV,
    Plus subscription, DevEx cash-out, questionnaire sign-off and the final "make public" click.

---

## 1. Game design for Roblox

### 1.1 What makes Roblox different (Creator Hub "Design for Roblox", seen 2026-12-10)
- Audience skews young; younger players prefer exploring, experimenting and socialising over hard
  competition. Older players (16+) are a growing, higher-spending segment.
- Players hop between games: favour fast onboarding over long tutorials. "Tourists" sample many games;
  "locals" form most of the active base and many start as tourists.
- Mobile is the majority platform (no exact % on the page). Visual UI, consistent icons, minimal text.
- Performance on low-end phones matters more than visual fidelity; load time drives bounce.
- Streamers bring audiences: streamer-friendly features help (example: Brookhaven's UI-hiding camera).
- Keep private servers affordable so friend groups play together (Plus subscribers get them free in
  supported games, see section 3).

### 1.2 Core loop
- Roblox definition: (a) minute-to-minute interaction, (b) most repeated actions (the defining
  mechanic), (c) progression engine that moves the player forward. Example: Explore -> Fight -> Upgrade.
- Write the loop as one sentence: "Players [action] to earn [reward] to [upgrade] so they can [action
  better/bigger]." If the sentence is not fun, the game will not be.
- Layer loops: 30-second loop (single action), 5-minute loop (a run/round/upgrade), session loop
  (daily goal), long-term loop (collections, rebirth, seasons).

### 1.3 Session length and first session
- Discovery caps playtime credit at 60 minutes per user per game per day; aim for 15-25 minute
  sessions. GameAnalytics 2025 data (third party) shows D1 and ARPPU rise strongly once average
  sessions pass 13 minutes; games with 0-3 min sessions have about 4 % median D1.
- First session goals: core action within 30-60 s, first reward within 2 min, first upgrade or
  "moment of joy" within 5 min, a visible next goal before the player leaves.

### 1.4 Onboarding / first 60 seconds (Creator Hub "Onboarding")
Roblox's three principles:
1. **Teach the essentials** - movement and interaction controls (prompts, not walls of text) and the
   core loop: what to do and why.
2. **Get to the fun quickly** - low early XP thresholds, starter items or currency, social motivators.
3. **Leave players wanting more** - short, mid and long-term goals shown in UI or world; end
   onboarding with a designed celebration (reward, animation, effect).
Practical first-60-second checklist for the agent:
- Spawn facing the action; no menus or loading screens blocking play (skip intro cutscenes).
- One glowing arrow/beam or highlighted object pointing at the first action.
- First action takes one tap/click; reward feedback (sound, particles, number popup) instantly.
- No purchase prompt in the first session's first minutes.
- Track it: log funnel steps with `AnalyticsService:LogOnboardingStepEvent` (step 1 = joined, 2 =
  first action, 3 = first reward ...) and read drop-off in the Funnel analytics page.
- Use Experiments (A/B) and Configs to tune starter currency and tutorial variants live (named in
  the onboarding doc; exact UI path **UNVERIFIED**).

### 1.5 Retention levers (D1 / D7)
- D1: clear next goal shown at session end, daily reward/streak, unfinished progress (timers,
  growing plants, eggs hatching), friends invite.
- D7: collections to complete, quests/dailies, weekly events, leaderboards that reset, rebirth/prestige,
  season pass, new content drops, social obligations (group, trading partners).
- Experience notifications (opt-in) for milestones or friend activity; events with up to 5 thumbnails
  and a notification opt-in on the game page.

### 1.6 Progression
- Low early thresholds, then lengthen; always show "next unlock" and progress bar.
- Combine vertical progression (stats, levels) with horizontal (cosmetics, collections, new zones).
- Rebirth/prestige resets with a permanent multiplier are a Roblox simulator staple.
- Rebalance the economy every time a new event or currency source is added (Roblox "Balance virtual
  economies" guide). Keep a sources/sinks table in the GDD.

### 1.7 Social play
- Co-op tasks, shared servers with visible other players, trading, gifting, visiting plots, team
  rounds, party joins, emotes, leaderboards.
- Since 2026 chat is age-banded and requires an age check; some players cannot chat with each other.
  Social design must work without chat (emotes, pings, quick-chat buttons via TextChatService system
  messages, gestures). If chat is central, raise the Text Chat signal weight in Custom Matchmaking.

### 1.8 Genre conventions that work on Roblox (UNVERIFIED as "current top genres"; based on common
developer practice and chart observation, not a Roblox primary source)
| Genre | Core loop | Must-haves | Typical monetisation |
|---|---|---|---|
| Simulator | click/collect -> sell -> upgrade tool/backpack -> new zone | pets/eggs, rebirth, zones, multipliers | 2x currency pass, auto-collect pass, pet eggs (odds!), luck boosts |
| Tycoon | buy droppers -> earn -> buy more -> expand base | first purchase within 30 s, visible base growth, plot per player | 2x cash, auto-collect, VIP area, starter packs |
| Obby | jump stages -> checkpoint -> next stage | checkpoints, stage counter, skip-stage, fair difficulty curve | skip stage (developer product), cosmetics, trails |
| Horror | explore -> evade -> solve -> escape | co-op squads, short rounds, jump scares rated honestly (maturity!) | revives, cosmetics, private servers |
| Roleplay/hangout | pick role -> socialise -> customise house/car | avatars, houses, vehicles, jobs, emotes | cosmetic passes, premium houses/vehicles |
| Round-based / PvP | queue -> round -> reward -> unlock | short rounds (3-8 min), matchmaking, progression between rounds | battle/season pass, cosmetics |
Note: social hangouts depicting private spaces (bedrooms, bathrooms) are restricted to ID-verified
17+ players (August 2025 policy); avoid for a broad-audience game.

### 1.9 Common reasons new games fail
- Core action not reached in the first minute (high bounce) or unclear goal.
- Clone of a top game with nothing new (Roblox deprioritises non-unique games).
- Default or misleading thumbnail/title (not recommended / high bounce).
- Bad mobile UI, low performance, long loading.
- Pay-to-win or early purchase prompts; breaking trust.
- No social element; no reason to return tomorrow.
- Scope too large: never ships, or ships buggy.
- Policy problems: unrated game, unfiltered text, copyrighted assets, inaccurate maturity rating.
- No updates after launch.

### 1.10 Template - one-page Game Design Document (keep at `docs/game/GDD.md`, AI keeps updated)
```markdown
# <Game name> - One-page GDD          Last updated: YYYY-MM-DD   Version: x.y
## Pitch (1 sentence)
## Target player       (age band, devices, what they play now)
## Core loop (1 sentence) + loop diagram (30 s / 5 min / session / long-term)
## First 60 seconds    (spawn -> first action -> first reward -> first goal)
## Progression         (currencies, levels, unlocks, rebirth; sources & sinks table)
## Social hooks        (co-op, trading, leaderboards, party)
## Retention hooks     (daily reward, quests, events, collections)
## Monetisation        (item, type pass/product/sub, price, why it is fair, PolicyService gate)
## Content rating target (Minimal/Mild/...) + anything that affects it
## Art & audio direction (style, licensed sources only)
## MVP scope (in) / Later (out)
## Success metrics     (target D1, session length, bounce, after N days)
## Open questions for the owner
## Change log          (date - what changed - why)
```

### 1.11 Template - feature brief (one per feature, `docs/game/features/<name>.md`)
```markdown
# Feature: <name>          Status: idea | planned | building | testing | live | cut
## Problem / player need   (which metric it should move: D1, session time, conversion ...)
## Player story            "As a new player I want ... so that ..."
## Design                  (rules, numbers, UI sketch description, mobile controls)
## Scope                   in / out
## Dependencies & risks    (DataStore changes, policy, performance)
## Policy check            (text filtering? random paid items? maturity impact? personal data?)
## Acceptance tests        (concrete steps that prove it works on phone and PC)
## Analytics               (events to log)
## Result after release    (metric before -> after, keep/iterate/cut)
```

---

## 2. Scoping for a solo creator with AI

- **Stage 0 - Pitch (1 day):** owner idea -> one-sentence pitch, core loop sentence, genre reference,
  2-3 directions offered to the owner as plain-language choices.
- **Stage 1 - Prototype / greybox (days):** grey parts, placeholder UI, only the core loop. Roblox's
  prototyping guide: keep prototypes small, validate core loop, UI/UX, game rules and edge cases;
  playtest with outsiders. Gate: is the 30-second loop fun for 5 minutes?
- **Stage 2 - Vertical slice (1-2 weeks, UNVERIFIED typical duration):** one zone/level at final
  quality: onboarding, one progression track, saving, one social hook, mobile UI. Gate: friends play
  10+ minutes unprompted and want to return.
- **Stage 3 - MVP / soft launch:** saves robust, 1-3 monetisation items, thumbnails, rating, analytics
  funnel. Release to 16+ first (this is now required anyway) and read D1/bounce for 1-2 weeks.
- **Stage 4 - Launch to all ages + live ops:** pass evaluation, weekly-to-monthly content drops.
- **Milestone plan format:** each milestone = goal, feature list, playtest checklist (section 6),
  exit criteria, owner demo.
- **Prioritisation rule (use always):** P0 = blocks play, loses data or breaks policy; P1 = improves
  first 5 minutes / D1; P2 = improves session length or D7; P3 = monetisation polish; P4 = nice to
  have. Within a band, pick highest impact / effort. Cut anything that adds a new system before the
  existing loop is fun.
- **Playtest early:** at the end of every stage, minimum one phone and one PC session; invite up to
  10 early testers via File > Invite early testers before going public.

---

## 3. Monetisation basics and rules (seen 2026-12-10)

### 3.1 Products
| Product | What | Notes |
|---|---|---|
| Game pass | one-time purchase, permanent perk | check ownership with `MarketplaceService:UserOwnsGamePassAsync` |
| Developer product | repeatable purchase (currency, revive, skip) | must handle `ProcessReceipt` and record purchases yourself in DataStores (Roblox does not record them for you) |
| Subscription | monthly benefits | Robux price min 49 Robux (70 % share); or local currency tiers $2.99/4.99/7.99/9.99/14.99 (70 % first month, 100 % after); same benefits on all platforms; no tiered Bronze/Silver/Gold; cannot revoke promised benefits; local-currency needs ID/phone-verified creator |
| Private servers | free or monthly Robux fee | Plus subscribers: creator earns up to 100 Robux per Plus subscriber spending 60+ min in a paid private server in 30 days |
| Paid access | entry fee in Robux or local currency | only for games with an existing fanbase |
| Immersive ads | billboards (video/image), portal ads | game must be public, owner 13+, ID-verified + 2SV, approved rating questionnaire, 2,000 unique monthly visitors; paid on the 25th of the following month; hide ads when `AreAdsAllowed` is false |
| Rewarded video ads | player opts in to watch an ad for a reward | mentioned in docs, rules not detailed (**UNVERIFIED** details) |
| Roblox Plus sign-up | prompt via `PromptRobloxSubscriptionPurchase` | 250 Robux/month for subscriber's first 3 months (max 750) |
| Creator Rewards | automatic engagement payouts | 5 Robux per Active Spender (spent $9.99+ in 60 days) with 10+ min/day; Audience Expansion 35 % of first $100 of new/reactivated users' purchases for 60 days, game must average 100+ DAU; held 60 days |
| Commerce | physical goods via native checkout | PolicyService-gated; details not checked |
- **Premium Payouts:** Premium closed to new sign-ups 30 April 2026 (replaced by Plus); a separate
  Premium engagement payout is not mentioned in current monetisation docs. Treat it as legacy;
  whether residual Premium payouts continue for existing Premium members is **UNVERIFIED**.
- **Managed pricing** (Creator Hub > Monetization > Managed Pricing): opt-in price optimisation +
  regional pricing per item. Developer products need dynamically scripted prices; games with
  gifting/trading must use the User Price Level API before opting in (arbitrage risk). Display
  prices with `GetProductInfoAsync`, never hard-coded.
- **DevEx:** 30,000 Earned Robux minimum, age 13+, verified email, W-9/W-8 tax form, Tipalti portal.
  Rate 0.0038 USD per Robux (10,000 Robux = $38); 0.0054 for some purchases from US 18+ verified
  players. One request per calendar month.

### 3.2 Policy limits
- **Paid random items:** odds as percentages, summing to exactly 100 %, shown before purchase;
  luck boosts explained and updated odds shown while active; includes keys/tokens/spins bought with
  Robux; restricted users (`ArePaidRandomItemsRestricted`) must not interact - give a free/earnable
  path or a fixed, pre-disclosed outcome order; restricted users must not trade results;
  `IsPaidItemTradingAllowed` governs trading of paid items.
- Subscriptions: no scams/misleading offers; no extra tasks (e.g. social posts) after payment to
  unlock benefits (battle passes exempt); never direct players to buy on another platform.
- Discovery penalises "free Robux"/reward-promising titles.
- No social-media or off-platform links in game (since 23 Feb 2026).

### 3.3 Fair-pricing norms (developer practice, UNVERIFIED as official)
- Game passes typically 25-500 Robux; starter pack under 100 Robux; currency packs in ladders with
  better value at higher tiers; avoid pay-to-win in PvP; everything purchasable should also be
  earnable through play where possible (also satisfies the paid-random-items rule).
- No purchase prompts before the player has had fun; contextual offers (e.g. "skip stage" after 3
  fails) convert better than shop spam (Roblox "Contextual purchases" guide).

---

## 4. Roblox policies an AI must respect

### 4.1 Community Standards and content
- Follow Roblox Community Standards / Rules of Conduct (no harassment, sexual content, real-world
  extremism, gambling with real value, scams, impersonation, IP infringement).
- Romantic/sexual and private-space hangout content: restricted to ID-verified 17+ (August 2025).
- Thumbnail/metadata limits for broad audiences: no age-restricted content, heavy blood, guns aimed
  at viewer or crosshairs, gory/disfigured characters, toilets/excretion, gambling/casino in use,
  weapons near schools/hospitals.

### 4.2 Content ratings (formerly Maturity & Compliance Questionnaire)
- Location: Creator Dashboard > click game thumbnail > Publish settings > Content ratings.
- Ratings: Minimal / Mild (Kids 5-8 and Select 9-15), Moderate (Select 9+ and 16+), Content May Vary
  (age-checked 16+, given when you answer "No" to the first age-restricted question without finishing
  the questionnaire), Restricted (age-verified 18+, creator must be 18+ verified; cannot revert).
- Unrated games: playability restricted for all players.
- Roblox is moving to **IARC** ratings; Kids & Select games without IARC ratings by 26 Jan 2027 may
  be removed from the Kids & Select catalog in Australia. Existing games must review and accept
  pre-filled IARC ratings.
- Retake the questionnaire whenever content changes (resubmitting temporarily pauses ads eligibility).
  Inaccurate answers lead to moderation.

### 4.3 Chat and text
- Chat requires an age check (global since January 2026), banded by age; under-9 needs parental
  consent; Kids accounts chat off by default.
- All player-to-player text must use TextChatService (`ChatVersion = TextChatService`). Callbacks must
  not yield. Use `TextChannel:DisplaySystemMessage` for announcements.
- Any other displayed user text: server-side `TextService:FilterStringAsync(text, userId)` ->
  `GetNonChatStringForBroadcastAsync()` (everyone) or `GetNonChatStringForUserAsync()` (one player).
  Wrap in `pcall`; on failure show nothing. Never display the raw string. Filter on submit, not per
  keystroke. Re-filter stored text (pet names in DataStores) when displaying.
- `TextChatService:CanUserChatAsync`/`CanUsersChatAsync` for chat-permission checks (API exists;
  details not re-verified, **UNVERIFIED**).

### 4.4 Privacy and data
- Do not collect personal data: no real names, emails, phone numbers, addresses, birthdays, photos,
  school names, socials. No free-text "tell us about yourself" fields.
- Key DataStores by UserId only; keep a list of every store/key pattern containing UserIds.
- Right to erasure: Roblox sends daily RTBF messages; creator must permanently delete the user's
  data. Set up DataStore RTBF deletion templates first, and a webhook (Right to Erasure Request
  trigger) for anything templates cannot cover. Deadline not stated in docs; a month is commonly
  cited (**UNVERIFIED**). Template configuration path: see "Data store right to be forgotten" doc
  (exact Creator Hub path **UNVERIFIED**).
- No external HTTP calls that send player data to third parties without need.

### 4.5 IP / copyright
- No copyrighted or trademarked characters, logos, brand names, music, sounds, models, fonts or
  footage without written permission. Credit, non-monetisation, "fair use" belief or AI alteration
  do not make it legal. Repeat infringers lose accounts.
- Audio: uploader must hold the rights, be ID-verified and accept the Audio Terms. ID-verified users
  can import 2,000 free audio files per 30 days (100 unverified). Prefer Creator Store licensed audio
  (100,000+ partner tracks/sounds).
- Creator Store models: check author/licence; free models can contain malicious scripts - inspect
  every script before use (developer practice).
- Generated art/3D: keep provenance notes in `docs/assets/LICENSES.md`.

### 4.6 Asset moderation
- All uploads (images, audio, meshes, thumbnails, videos) are moderated; rejected assets can cause
  warnings. Video thumbnails: real gameplay only, no voice-over, no music with lyrics, quota 3/month,
  rejected uploads still count.

### 4.7 Compliance checklist (run before every public publish)
- [ ] Content ratings questionnaire complete and matches current content; target rating achieved.
- [ ] All chat via TextChatService; no custom chat bypass.
- [ ] Every user-entered/generated/external string filtered server-side before display.
- [ ] No personal data collected or stored; DataStores keyed by UserId only.
- [ ] RTBF deletion templates/webhook cover every DataStore holding UserIds.
- [ ] Paid random items: odds shown, sum 100 %, luck boosts disclosed, PolicyService gate, free path.
- [ ] Ads hidden for `AreAdsAllowed = false`; subscriptions/commerce gated by PolicyService.
- [ ] No off-platform links or "go to Discord/YouTube" text in game.
- [ ] No copyrighted/trademarked characters, names, music, logos; asset licence log up to date.
- [ ] Prices displayed from `GetProductInfoAsync`, not hard-coded.
- [ ] Thumbnails/title/description accurate, no reward-bait, no disallowed imagery.
- [ ] No free-model scripts with `require(<id>)`, `getfenv`, or hidden HTTP backdoors.
- [ ] Developer product `ProcessReceipt` is idempotent and records purchases.

---

## 5. Publishing and operations

### 5.1 First publish (Studio)
1. File > Publish to Roblox -> Game details: icon, thumbnail, Name, Promotional text, Genre/Subgenre,
   Description -> Save (game is **private** by default).
2. Settings in Creator Hub (create.roblox.com > Creations > game): Audience > Access settings
   (Devices: Computer, Phone, Tablet, Console, VR checkboxes; also Studio Game Settings > Basic Info >
   Playable Devices), Places, Monetization, Publish settings.
3. Up to 5 new games per day. Place file must be 100 MB or less.
4. Release: File > Publish > Continue (or Invite early testers) > answer first questionnaire question >
   Publish. Audience control: Creator Dashboard > game > Publish settings > Manage Audience > Manage
   access (Playtest tab / Public tab) > Save Changes. Optional: Audience > Advanced Settings >
   "Exclude from recommendations" during soft tests.
5. **Release levels (since 19 May 2026):** personal use (anyone); 16+ and Trusted Friends (owner
   account 2+ days old, good standing, age check); all ages incl. Kids/Select (plus ID verification,
   2SV, Roblox Plus or Premium for 2 consecutive months **or** 1,000 Robux refundable fee, full
   questionnaire with Minimal/Mild/Moderate 9+, pass evaluation: 100 unique plays from highly engaged
   age-checked players within 60 days; progress in Publish Settings > Manage Audience). Expedited
   review: 50,000 Robux refundable fee. Group games: the group owner must meet requirements.

### 5.2 Store page best practices
- Icon: bold single subject, readable at small size, no small text (icon spec page not checked,
  512x512 is the common size, **UNVERIFIED**).
- Thumbnails: 16:9, 1920x1080, up to 10 images/videos, real gameplay, keep key content off the
  bottom edge. Turn on thumbnail personalization with 2-5 active thumbnails; refresh with each major
  update, then leave alone.
- Title: short, original, says the genre/fantasy. Description: first line = what you do; then
  features, update notes; no keyword stuffing, no reward bait. Accurate genre tags (reduces bounce).
- Search is semantic/natural language: describe gameplay plainly ("pet collecting simulator").

### 5.3 Discovery
- Retrieval (ads, curation, search, friends, sharing) then ranking (engagement only from users who
  came via Recommended for You). Ad-acquired players do not count toward ranking signals.
- New games get explore/expand phases: a small cohort with good engagement earns wider distribution.
  Temporary play-through drop when impressions grow is normal.
- Quality reassessed every update; Creator Dashboard banner shows reduced-exposure status.
- Share Links attribute new players (counts for Audience Expansion rewards).

### 5.4 Analytics to watch (Creator Hub > Analytics)
- Overview (benchmarks need 100+ DAU), Acquisition (sources, Home recommendations play-through),
  Retention (D1/D7/D30), Engagement (session time, DAU), Monetization (payer conversion, ARPPU,
  daily revenue), Funnels (onboarding steps), Insights (anomaly alerts).
- Order of attention: D1 + session time -> D7/D30 -> payer conversion/ARPPU -> acquisition and
  play-through. Re-check after every update. Benchmarks do not affect ranking.

### 5.5 Live-ops cadence
- Content cadence weekly to monthly (Roblox: depends on capability; sustainable beats ambitious).
- Major updates every few months; QoL and bug fixes as needed; limited-time and seasonal events.
- Publish updates before peak (Saturday peak; Friday release is common developer practice,
  **UNVERIFIED** as official advice). Post update notes in description and an in-game "what's new".

### 5.6 Collaboration, ownership, backups
- Prefer a Roblox **group (community)** owned by the owner's account for the live game: allows
  roles, revenue splits, collaborators. Group owner must pass verification; members who publish need
  2SV. Open Cloud API keys that publish must belong to a user account (group keys cannot publish).
- Team Create with others needs an age check (2026); collaborators only with similar age groups.
- Version History: Studio Window > Version History, or Creator Dashboard > Configure > Places;
  restoring creates a new version. Add notes/tags to versions (redesigned March 2026).
- Keep source in Git (Rojo or similar) as the real backup; Version History is the second line.

### 5.7 Safe update rollout
1. Two experiences: **Test** (private, same places, separate DataStores by virtue of separate
   universe) and **Live**. Never test DataStore migrations on Live.
2. Build and publish to Test; run the milestone playtest checklist on phone + PC.
3. Publish to Live (Studio File > Publish, or Open Cloud
   `PATCH https://apis.roblox.com/assets/v1/assets/{placeId}` with `published: true`, API key
   permission `universe:publish`; `universe-places:write` for save-only).
4. Old servers keep running old code until shutdown/migration; use "Restart servers" / migrate in
   Creator Hub for breaking changes (exact button names **UNVERIFIED**).
5. Watch errors (Creator Hub error report / Developer Console) and D1/session for 48 h; roll back
   via Version History if broken.
6. Version every DataStore schema; migrations must be backward-compatible.

---

## 6. Playtesting

### 6.1 Every milestone, check
- Core loop works end to end; first action within 60 s for a brand-new player.
- Data saves and loads (leave, rejoin, server shutdown); no duplication exploits.
- Purchases grant once and persist (test with Studio test purchases).
- UI on smallest phone, tablet, PC, console (gamepad only), and Studio Device Simulator.
- Performance: frame rate and memory on a low-end phone; join time.
- Multiplayer: 2+ real players, server near capacity.
- Exploit sanity: client cannot grant currency; remotes validated on server.
- Text filtering visible on any user text; chat works via TextChatService.

### 6.2 Device coverage
Phone (iOS + Android, small screen), tablet, Windows/Mac PC, Xbox/PlayStation (gamepad, 10-foot UI,
video thumbnails not shown on consoles/VR), VR only if enabled. Disable devices you have not tested.

### 6.3 Pre-launch checklist (32 items)
1. One-sentence pitch and core loop documented in GDD.
2. New player reaches core action in under 60 s (timed on phone).
3. First reward within 2 min, first upgrade/celebration within 5 min.
4. Next goal always visible.
5. Onboarding funnel events logged and visible in Funnels.
6. Data saving tested: rejoin, server close (`BindToClose`), session locking.
7. No data loss on DataStore errors (retries, pcall).
8. DataStore schema versioned.
9. Developer product `ProcessReceipt` idempotent, purchases recorded.
10. Game passes checked server-side.
11. All prices read from MarketplaceService.
12. Paid random items show odds summing to 100 % and are PolicyService-gated.
13. Ads/subscriptions/commerce PolicyService-gated (if used).
14. All user text filtered server-side.
15. Chat uses TextChatService; works for players who cannot chat.
16. No personal data; RTBF templates/webhook set.
17. No off-platform links.
18. Asset licence log complete; no copyrighted content.
19. Free-model scripts audited.
20. Remotes validated server-side; basic anti-exploit.
21. Mobile UI: touch targets large, nothing hidden behind chat/joystick.
22. Gamepad navigation works (console).
23. PC keyboard/mouse works.
24. Low-end phone performance acceptable; join time short.
25. Playable Devices set to only tested devices.
26. Content ratings questionnaire done, rating matches target.
27. Icon, 3-5 thumbnails (16:9), thumbnail personalization on.
28. Title, description, genre accurate; no reward bait.
29. Social features tested with 2+ players.
30. Tested in the Test experience and then published to Live; Version History note added.
31. Owner has completed verifications needed for the chosen release level.
32. Post-launch plan: metrics to check at 24 h / 7 days, first content update scheduled.

---

## 7. Owner actions vs AI actions

### 7.1 The owner must do himself (never the AI)
Account sign-in, age check (face scan or ID), ID verification, 2-Step Verification, buying Roblox Plus
or paying publishing fees, creating/owning the group, entering payout/tax details, DevEx cash-out,
accepting terms, creating the Open Cloud API key (it is a credential), the final "make public"/"release
to all ages" decision, answering the content questionnaire (AI drafts answers; owner confirms),
setting group revenue splits, responding to moderation appeals.

### 7.2 The AI can do
Design, GDD and feature briefs, scripting, building, UI, analytics events, filtering/policy code,
drafting questionnaire answers, writing titles/descriptions, preparing thumbnails from real gameplay,
playtest checklists, publishing to the Test experience (through Studio/tooling the owner has signed
in), reading analytics the owner shares, planning updates.

### 7.3 Click-by-click owner steps (verify against live UI; menus move)
**A. Age check and ID verification**
1. Open roblox.com, sign in, click the gear icon (Settings) top right.
2. Open "Account Info" and find "Verify My Age" / "Verify ID" (labels **UNVERIFIED**; the 2026
   prompts also appear inside Studio and Creator Hub).
3. Choose face scan (fastest) or government ID (needed for all-ages publishing if 18+). Follow the
   phone camera steps. You will see a confirmation; tell the AI "age/ID verified".
**B. 2-Step Verification**
1. roblox.com > Settings > Security > turn on 2-Step Verification (Authenticator app recommended).
2. Save the backup codes somewhere private. Tell the AI "2SV on" (never send codes).
**C. Roblox Plus (or pay 1,000 Robux fee)**
1. roblox.com > Robux/Plus page > subscribe ($4.99/month). Alternatively pay the fee when publishing
   to all ages (it is refunded 90 days after the game becomes eligible).
**D. Make the game public**
1. In Studio (signed in), File > Publish to Roblox > Continue > answer the first content question as
   agreed with the AI > Publish.
2. create.roblox.com > Creations > the game > Publish settings > Content ratings: finish questions
   with the AI's draft. Then Publish settings > Manage Audience > Manage access > Public > Save.
**E. Cash out (DevEx)**
1. create.roblox.com > Finances (left menu) > Cash Out (top right). Legal name, amount (30,000+
   Earned Robux), agree, Cash Out. First time: email invites you to the Tipalti portal - add bank and
   tax form within one week.
**F. Open Cloud API key (only if the AI should publish automatically)**
1. create.roblox.com > Open Cloud > API Keys > Create API Key (path **UNVERIFIED**). Add the game
   under Access Permissions with `universe-places:write` (save) and/or `universe:publish`. Restrict
   IP if possible, set an expiry. Paste the key only into the local secret file the AI names, never
   into chat.

---

## Sources (seen 2026-12-10)
- https://create.roblox.com/docs/production/game-design
- https://create.roblox.com/docs/production/game-design/design-for-roblox
- https://create.roblox.com/docs/production/game-design/core-loops
- https://create.roblox.com/docs/production/game-design/prototyping
- https://create.roblox.com/docs/production/game-design/onboarding
- https://create.roblox.com/docs/production/game-design/liveops-essentials
- https://create.roblox.com/docs/discovery
- https://create.roblox.com/docs/discovery-faq
- https://create.roblox.com/docs/production/promotion/thumbnails
- https://create.roblox.com/docs/production/analytics
- https://create.roblox.com/docs/production/monetization
- https://create.roblox.com/docs/production/earning-on-roblox
- https://create.roblox.com/docs/production/monetization/paid-random-items
- https://create.roblox.com/docs/production/monetization/subscriptions
- https://create.roblox.com/docs/production/monetization/immersive-ads
- https://create.roblox.com/docs/production/monetization/managed-pricing
- https://create.roblox.com/docs/production/monetization/developer-exchange
- https://create.roblox.com/docs/creator-rewards
- https://about.roblox.com/newsroom/2026/04/introducing-roblox-plus-subscription
- https://devforum.roblox.com/t/introducing-roblox-plus/4567894
- https://devforum.roblox.com/t/new-publishing-requirements-evaluation-process-for-games/4573166
- https://create.roblox.com/docs/production/publishing/publish-experiences-and-places
- https://create.roblox.com/docs/production/publishing/kids-and-select
- https://create.roblox.com/docs/production/promotion/content-maturity
- https://devforum.roblox.com/t/age-check-requirement-to-chat-now-live-globally/4226101
- https://devforum.roblox.com/t/age-checks-to-access-chat-studio-team-create-and-links-on-roblox/4079702
- https://about.roblox.com/newsroom/2025/08/extending-roblox-policy-on-romantic-and-sexual-content
- https://create.roblox.com/docs/chat/in-experience-text-chat
- https://create.roblox.com/docs/ui/text-filtering
- https://create.roblox.com/docs/production/publishing/RTBF-and-creators
- https://create.roblox.com/docs/cloud/webhooks/automate-right-to-erasure
- https://create.roblox.com/docs/production/publishing/ip-guidelines
- https://en.help.roblox.com/hc/en-us/articles/203313410-Roblox-Rules-of-Conduct
- https://create.roblox.com/docs/audio/assets
- https://create.roblox.com/docs/projects/version-history
- https://devforum.roblox.com/t/redesigned-place-version-history-in-studio/4451086
- https://create.roblox.com/docs/studio/game-settings
- https://create.roblox.com/docs/cloud/guides/usage-place-publishing
- https://www.gameanalytics.com/cn/reports/2025-roblox-report (third party benchmarks)
