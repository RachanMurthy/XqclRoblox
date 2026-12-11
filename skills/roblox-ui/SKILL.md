---
name: roblox-ui
description: Builds Roblox interfaces that look consistent and work on phone, tablet, PC and console. Use when creating or changing any on-screen interface, such as a HUD, shop, inventory, menu, settings screen, popup, toast, button, health bar, coin counter or loading screen, or when UI looks stretched, clipped, too small, or different on a phone. Covers ScreenGui structure, Scale versus Offset, layout and constraint objects, safe areas and notches, touch, gamepad and keyboard input, readable text sizes and contrast, design tokens kept in one UITheme module, UI motion timings, and when a UI library is or is not worth it for an AI-built project.
---

# Roblox UI

You build interfaces that the owner can glance at on his phone and that look like one game. The
interface follows the art direction in `docs/game/design.md`, uses one theme module, and is checked
at several screen sizes before it is called done.

Reads: `docs/game/design.md` ("Look and sound" section), `docs/notes/preferences.md`,
`docs/game/systems-map.md` (which systems feed the UI).
Writes: `docs/game/systems-map.md` when you add a new screen, and through `roblox-kit:remember` any
UI taste the owner states.

Recipes, the token table, input details and code: [ui-recipes.md](ui-recipes.md).

All numbers in this skill are starting values unless marked verified. Tune by screenshot.

## 1. Structure

- One ScreenGui per feature under `StarterGui` (HUD, Shop, Settings, Notifications), named
  `<Feature>Gui`.
- Every ScreenGui: `ResetOnSpawn = false` (so UI does not rebuild on respawn), `IgnoreGuiInset =
  false`, `ZIndexBehavior = Sibling`, and a `DisplayOrder` band: HUD 0, menus 10, modals 20,
  toasts 30.
- Inside each ScreenGui, one root frame: `Size = UDim2.fromScale(1, 1)`, transparent, with a
  `UIPadding` of 2-3% Scale. All panels go inside it.
- Build UI as plain Instances through small helper functions (section 8), so you and the Studio
  connection (`inspect_instance`) can see the real tree.

## 2. Safe areas (verified, Dec 2026)

- Interactive UI: `ScreenInsets = CoreUISafeInsets` (the default). It keeps clear of the Roblox top
  bar and of notches.
- Full-screen backgrounds: `ScreenInsets = DeviceSafeInsets` (or `None`), with
  `SafeAreaCompatibility = FullscreenExtension` so the background fills the notch area.
- `TopbarSafeInsets` places content in the top bar strip; use it only for small top-bar items.
- Never put buttons where the default thumbstick (bottom left) or jump button (bottom right) sit.

## 3. Scale versus Offset (one approach per project)

Default for this kit:
- Position and size top-level panels with Scale, with `AnchorPoint = (0.5, 0.5)` for centred
  panels.
- Lock the shape of any panel or icon that must keep its proportions with
  `UIAspectRatioConstraint` (`AspectRatio` = width / height, `DominantAxis = Width`).
- Author inner details (padding, strokes, corner radius, text sizes) in Offset at a 1080 px tall
  reference, and put one `UIScale` in each ScreenGui that a script sets to
  `clamp(viewport height / 1080, 0.6, 1.25)`. This gives crisp, predictable sizes on every screen.
- Never size a top-level frame in Offset only; it breaks on phones.

Record the approach in the design doc's "Look and sound" section the first time, and keep it.

## 4. Layout and constraint objects

Never hand-place items in a list. Use:
- `UIListLayout` (`Padding` 8 px, `SortOrder = LayoutOrder`) for rows and columns. Flex behaviour
  turns on with `Wraps = true` or a child `UIFlexItem` (verified).
- `UIFlexItem` (`FlexMode` Grow, Shrink, Fill or Custom with `GrowRatio` / `ShrinkRatio`) for tab
  bars and toolbars; `HorizontalFlex` spreads spare space.
- `UIGridLayout` (`CellSize`, `CellPadding`) for inventories and shops, with a
  `UIAspectRatioConstraint` so cells stay square.
- `UIPadding` inside every panel and button.
- `AutomaticSize` for text-driven buttons; lists inside a `ScrollingFrame` with
  `AutomaticCanvasSize = Y`.
- `UITextSizeConstraint` (MaxTextSize = the token size) whenever `TextScaled` is on. `TextScaled`
  without it makes text huge on big screens.

## 5. Devices and input

- Test at 1920x1080, 1280x720, phone landscape 844x390 and tablet 1024x768 (Device Emulator, or
  `AbsoluteSize` checks; see ui-recipes.md).
- Phone: main action buttons in the bottom-right thumb zone, above the jump button. Touch targets
  at least 44x44 px at the smallest UIScale (a common guideline, not a Roblox rule).
- Gamepad and console: every button `Selectable = true` with a visible selection style, and
  `GuiService.SelectedObject` set when a menu opens. Keep content inside an inner TV-safe area
  (about 90% of the screen is the usual figure; check this first).
- Keyboard: show key hints (E, Q) only when the last input was keyboard, switching with
  `UserInputService.LastInputTypeChanged`.
- Quick cross-platform actions: `ContextActionService:BindAction` with `createTouchButton = true`.

## 6. Readable and consistent

- Text sizes at 1080p before UIScale: body 18, small 14, heading 28, title 40. Never below 14 px on
  a phone after scaling.
- Contrast at least 4.5:1 (WCAG AA). White text on bright colours gets a `UIStroke` outline
  (Thickness 2, Transparency 0.3, black).
- At most two font families. Primary actions use an icon plus a label, never an icon alone.
- The standard button: `UICorner` 8-12 px, `UIStroke` 2-3 px with `ApplyStrokeMode = Border`, a
  subtle top-to-bottom `UIGradient`, `UIPadding` 8-12 px.
- The HUD stays minimal: at most 4-5 always-visible elements, nothing over the centre of the screen.
- Colour meaning stays fixed: buy is green, close is red or grey, premium is gold, the accent
  colour marks what is interactive.

## 7. Design tokens in one module

Keep every colour, radius, stroke, padding, font and text size in one `UITheme` ModuleScript (for
example `ReplicatedStorage/Shared/UITheme.luau`), with colours taken from the `Palette` module. UI
code reads tokens; it never contains raw `Color3`, font or pixel literals. One edit then restyles
the whole game. Token values are in ui-recipes.md.

## 8. UI motion

- Hover 0.12 s, press 0.06 s down and 0.12 s up, panel open 0.25 s, panel close 0.18 s.
- Entering: `Quad` or `Quint` Out. Leaving: `Quad` In. `Back` Out only for small playful pops.
- No UI tween longer than 0.5 s (except a coin counter of 0.4-0.6 s).
- Animate a `UIScale` child for size effects, never `Size`, so layouts do not reflow.
- Disable a button while its close tween runs, to stop double clicks.
- Every button gets a click sound (UI SoundGroup); see the roblox-visuals juice checklist.

Full timing table and a button helper are in ui-recipes.md.

## 9. UI libraries

For an AI-built project, plain Instances built by small helper functions (`make("Frame", props,
children)`) plus a small state helper are the default. Reasons: you can inspect them in Studio and
through the Studio connection, the owner can see them in Explorer, and there is no build step.

Use Fusion, React-lua or Vide only if a human engineer will maintain the UI code and asks for it.
They add an abstraction layer that makes Studio inspection and edits through the Studio connection
harder. Their current maturity changes often: check their official pages before recommending one.

## 10. Verify

Before calling UI done:
1. Run the UI audit script in ui-recipes.md (elements outside the safe area, text under 14 px,
   Offset-only top-level frames, missing UIScale).
2. Take screenshots through the Studio connection (`screen_capture`) at the phone-aspect HUD review
   camera and with each menu open, if screenshots work in this project.
3. Hand the screenshots and audit output to the agent `roblox-kit:visual-reviewer` (checklist items
   15-22) and fix what it returns.
4. If screenshots do not work, ask the owner once per milestone for one phone screenshot, in plain
   words.

## Hand-off

World visuals, sound and effects go to `roblox-kit:roblox-visuals`. General "make it better"
requests go to `roblox-kit:polish-pass`. When the UI is built and reviewed, continue with
`roblox-kit:verify-and-show`.
