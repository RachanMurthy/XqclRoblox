---
name: roblox-rules
description: "Is this allowed on Roblox", chat, name tags, pet names, signs, any player-typed text, eggs, crates, spins or loot boxes, links to Discord or YouTube, music, famous characters or brands, saved player data, ads, subscriptions, content rating. Holds the Roblox policies to respect while building: content and maturity, chat and text filtering, privacy and data, copyright, paid random items, off-platform links and money rules, each dated Dec 2026 with the official page to re-check. Use before building or changing anything that touches these areas, before every publish, and when the owner asks for something the rules may forbid.
---

# Roblox rules while building

You keep the owner's game inside Roblox's rules so it is not restricted, hidden or removed, and so
his account stays in good standing. Roblox policy moved quickly in 2026 (age-checked chat, Roblox
Plus, new publishing requirements, IARC ratings). Every rule below carries the date it was seen
and the official page. Before you act on a rule, open that page and check it still says the same;
if it changed, follow the page and tell the orchestrating skill so the kit can be updated.

## Notes you read and write

- Read: `docs/game/design.md` (content rating target, money section), the current feature brief in
  `docs/game/features/`, `docs/game/systems-map.md` (which data stores hold player data).
- Write: rule-driven decisions to `docs/notes/decisions.md`; asset sources to
  `docs/assets/LICENSES.md`; a one-line lesson to `docs/notes/lessons.md` (through `roblox-kit:lessons`) when
  a rule caught something.

## Checklist

Run [compliance-checklist.md](compliance-checklist.md) before every publish and whenever a feature
touches text, money, saved data, outside assets or mature themes.

## When the owner asks for something the rules forbid

This is not a taste call, so you do not ask; you redirect.

1. Explain in one plain line what the rule is about, in player or business terms, not legal terms.
2. Offer the nearest allowed version and build that if he agrees.
3. Log it in `docs/notes/decisions.md`.

Examples:
- "Add a Discord link in the lobby": "Roblox removed in-game links to other sites in Feb 2026. I
  can put the Discord link on the game page instead, where older players can see it."
- "Use the Spider-Man theme": "Famous characters and music get games taken down even with credit.
  I can make our own hero with a similar feel."
- "Let players name their pets": "Fine, as long as Roblox's filter checks every name first. I will
  build it that way."

If he insists on something that would break a rule, do not build it; say once that it risks the
game being removed and offer the allowed version again. Rules are not owner preferences.

## The rules (all seen Dec 2026)

### 1. Content and maturity
- Follow the Community Standards and Rules of Conduct: no harassment, sexual content, real-world
  extremism, gambling with real value, scams, impersonation or IP infringement.
  Re-check: https://en.help.roblox.com/hc/en-us/articles/203313410-Roblox-Rules-of-Conduct
- Romantic or sexual content, and social hangouts showing private spaces (bedrooms, bathrooms),
  are limited to ID-verified 17+ players (policy from Aug 2025). Avoid them for a broad audience.
  Re-check: https://about.roblox.com/newsroom/2025/08/extending-roblox-policy-on-romantic-and-sexual-content
- Content ratings questionnaire (formerly the Maturity and Compliance Questionnaire) must be
  completed honestly; unrated games are restricted for all players. Minimal and Mild reach Roblox
  Kids (5-8) and Select (9-15); Moderate reaches Select 9+ and 16+; Restricted is age-verified 18+
  only and cannot be reverted. Retake it whenever content changes (resubmitting pauses ads
  eligibility for a while). Inaccurate answers lead to moderation. You draft the answers; the owner
  confirms and submits (`roblox-kit:publish-game`).
  Re-check: https://create.roblox.com/docs/production/promotion/content-maturity
- Roblox is moving to IARC ratings. Kids and Select games without IARC ratings by 26 Jan 2027 may
  be removed from that catalogue in Australia; existing games must review and accept pre-filled
  IARC ratings. Re-check: https://create.roblox.com/docs/production/publishing/kids-and-select
- Thumbnails, icon and title for a broad audience must avoid: heavy blood, guns aimed at the viewer
  or crosshairs, gory characters, toilets or excretion, casino gambling in use, weapons near
  schools or hospitals. Re-check: https://create.roblox.com/docs/production/promotion/thumbnails
- All uploads (images, audio, meshes, thumbnails, video) are moderated; rejected uploads can bring
  warnings, so only upload what passes these rules.

### 2. Chat and text filtering
- All player-to-player text must go through TextChatService (stated by Roblox Jan 2026). Never
  build a custom chat that bypasses it. Use system messages for announcements.
  Re-check: https://create.roblox.com/docs/chat/in-experience-text-chat
- Chat needs an age check (global since Jan 2026) and is banded by age; under-9s need parental
  consent. Some players cannot chat with each other, so the game must work for them.
  Re-check: https://devforum.roblox.com/t/age-check-requirement-to-chat-now-live-globally/4226101
- Any other text a player types or that comes from outside (pet names, signs, plot names) must be
  filtered on the server with `TextService:FilterStringAsync` before anyone sees it, then shown
  with the broadcast or per-user result. On filter failure show nothing. Filter on submit, and
  re-filter stored text when showing it again. Unfiltered games may be removed. `roblox-kit:roblox-code` has
  the implementation.
  Re-check: https://create.roblox.com/docs/ui/text-filtering

### 3. Privacy and data
- Collect no personal data: no real names, emails, phone numbers, addresses, birthdays, photos,
  school names or social handles, and no free-text "about you" fields.
- Key saved data by UserId only, and keep a list of every data store and key pattern holding
  UserIds in the systems map.
- Right to erasure: Roblox sends deletion requests and the creator must permanently delete that
  player's data. Set up data store deletion templates and, for anything they miss, the Right to
  Erasure webhook. The exact deadline and the Creator Hub path for templates are not confirmed;
  check this first on the pages below.
  Re-check: https://create.roblox.com/docs/production/publishing/RTBF-and-creators and
  https://create.roblox.com/docs/cloud/webhooks/automate-right-to-erasure
- Do not send player data to outside web services unless the feature needs it.

### 4. IP and copyright
- No copyrighted or trademarked characters, logos, brand names, music, sounds, models, fonts or
  footage without written permission. Credit, not charging money, a "fair use" belief or AI
  alteration do not make it allowed. Repeat infringement costs accounts.
  Re-check: https://create.roblox.com/docs/production/publishing/ip-guidelines
- Audio: the uploader must hold the rights, be ID-verified and accept the audio terms. Prefer the
  Creator Store's licensed audio. Re-check: https://create.roblox.com/docs/audio/assets
- Free Creator Store models can hide malicious scripts: inspect every script before use and remove
  `require(<id>)`, `getfenv` and hidden web calls (developer practice).
- Log the source and licence of every outside or generated asset in `docs/assets/LICENSES.md`.

### 5. Paid random items (eggs, crates, spins, keys bought with Robux)
- Show odds as percentages that add up to exactly 100 % before purchase. Explain luck boosts and
  show updated odds while a boost is active.
- Players for whom `PolicyService:GetPolicyInfoForPlayerAsync()` returns
  `ArePaidRandomItemsRestricted = true` must not buy or trade them; give them a free or earnable
  path, or a fixed outcome order shown in advance. `IsPaidItemTradingAllowed` governs trading paid
  items. Never hard-code countries; always ask PolicyService.
  Re-check: https://create.roblox.com/docs/production/monetization/paid-random-items

### 6. Off-platform links
- No links or "go to Discord, X, YouTube" text inside the game (since 23 Feb 2026). Links are
  allowed only on the game page, where only age-checked 13+ users see them.
  Re-check: https://devforum.roblox.com/t/age-checks-to-access-chat-studio-team-create-and-links-on-roblox/4079702

### 7. Money rules
- Every paid item is optional and honest. No purchase prompt before the player has had fun; avoid
  pay-to-win in player-versus-player play.
- Show prices from `MarketplaceService:GetProductInfoAsync`, never typed into the game, because
  managed and regional pricing can change them.
  Re-check: https://create.roblox.com/docs/production/monetization/managed-pricing
- Subscriptions: no misleading offers, no extra tasks (like social posts) after payment to unlock
  benefits (battle passes are exempt), never send players to buy elsewhere, same benefits on all
  platforms, no tiered versions of one subscription, and promised benefits cannot be taken back.
  Re-check: https://create.roblox.com/docs/production/monetization/subscriptions
- Immersive ads: hide them where `AreAdsAllowed` is false. Gate subscriptions and commerce with
  PolicyService too. Re-check: https://create.roblox.com/docs/production/monetization/immersive-ads
- Titles that promise rewards or "free Robux" get less exposure in discovery.
  Re-check: https://create.roblox.com/docs/discovery
- Program details (shares, prices, payouts) live in `roblox-kit:publish-game`.

## Hand-off

Return to the skill that called you (usually `roblox-kit:plan-feature`, `roblox-kit:build-feature` or `roblox-kit:publish-game`)
with either "clear" or the list of changes needed. If you were started directly by the owner's
question, answer in one or two lines and hand to `roblox-kit:new-request` if he wants something built.
