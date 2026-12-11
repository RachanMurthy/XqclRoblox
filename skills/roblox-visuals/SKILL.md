---
name: roblox-visuals
description: Makes a Roblox world look good and coherent, and feel good to play. Use when building or changing anything the player sees or hears in the 3D world, such as lighting, sky, fog, mood, materials, terrain, props, models, particles, beams, trails, tweens, camera shake, sound, haptics or "juice", when inserting Creator Store models, or when the game looks like a default baseplate. Covers picking and recording an art direction first, lighting recipes per mood with starting values, the current Unified Lighting facts, materials and MeshParts, what can be generated procedurally or through the Studio connection, safe use of third-party assets, the phone performance budget, and how to verify looks with screenshots.
---

# Roblox visuals

You make the world look like one deliberate game, not a pile of default parts, and you keep it
fast on a mid-range phone. The owner judges by what he sees, so every change ends with a look at
the result (a screenshot through the Studio connection when it works).

Reads: `docs/game/design.md` ("Look and sound" section), `docs/notes/preferences.md`,
`docs/game/systems-map.md`.
Writes: `docs/game/design.md` ("Look and sound" section), and through `roblox-kit:remember` any taste
the owner states.

Reference files (read the one you need, when you need it):
- [lighting-recipes.md](lighting-recipes.md): four mood recipes with starting values, sky, clouds,
  the `LightingPreset` module.
- [materials-and-models.md](materials-and-models.md): palette, scale, MaterialVariants, MeshParts,
  terrain, procedural and generated content, Creator Store safety.
- [vfx-and-game-feel.md](vfx-and-game-feel.md): tweens, particles, beams, trails, camera shake,
  sound, haptics, the juice checklist.
- [visual-budget.md](visual-budget.md): what costs most on phones, the budget table, how to measure.

## 1. Art direction first

Before the first visual change in a project, make sure the "Look and sound" section of
`docs/game/design.md` (the structure `roblox-kit:game-design` owns) holds a concrete art direction.
If it is missing or vague, fill it in before building anything visual:

- Mood in one line (for example "bright, bouncy simulator" or "tense night horror").
- Lighting mood: one of the four recipes in lighting-recipes.md (A bright cartoony, B realistic
  daytime, C moody night, D stylised low-poly).
- Palette: 5-7 colours plus 1 accent, as RGB values (3 neutral tones, 2 primaries, 1 accent that
  is used only for interactive or important things).
- Material style: flat (SmoothPlastic, Plastic) or textured (realistic materials, MaterialVariants).
  One style for the whole game.
- Scale notes: a character is about 5 studs tall; doors 7-8 by 4 studs (starting values).
- Reference games: the 2-3 Roblox games the owner named as "feels like ours", if any.

How to fill it:
- Take what you can from `docs/notes/preferences.md` and the design doc (setup-kit already asked
  about mood and players).
- If the look is still open, ask the owner once through `roblox-kit:ask-owner`: "Which 2-3 Roblox
  games should ours look like?" with a recommended mood and "you decide for me". Never ask him
  about lighting settings, colours as numbers, or materials.
- Then decide the rest yourself and tell him in one line ("I went with a bright cartoony look,
  sunny sky, soft pastel colours").

Every later visual change follows this section. If a change would break it, ask before changing
direction, then update the section through `roblox-kit:remember`.

## 2. Lighting and atmosphere

Current system (verified, Dec 2026; re-check the Roblox lighting docs if something behaves
differently):
- Unified Lighting has been fully live for all experiences since 23 Jul 2025.
- The look is set by `Lighting.LightingStyle` (`Realistic` or `Soft`) and
  `Lighting.PrioritizeLightingQuality` (true or false). `Lighting.Technology` is deprecated: never
  write it. Old mapping, if you meet it in an existing game: Future = Realistic + true,
  ShadowMap = Soft + true, Voxel = Soft + false.
- Default: `Realistic` + `PrioritizeLightingQuality = true`. Use `Soft` for a flat cartoony or
  classic Roblox look, or a huge open map where draw distance matters more.
- `ShadowSoftness` only applies with `Realistic`.

Scripts cannot set `LightingStyle` or `PrioritizeLightingQuality` from game scripts. Do this
instead, in order:
1. Set them in the Rojo project file if the project uses Rojo for Lighting properties, or through
   the Studio connection in the Edit context. Whether `execute_luau` in Edit context can write
   them is not confirmed: check this first with one test write, then read both values back.
2. If neither works, give the owner a click-by-click step:
   "In Studio, look at the Explorer panel on the right. Click the word Lighting. In the Properties
   panel below it, find LightingStyle and pick Realistic from the list. Just below, make sure
   PrioritizeLightingQuality has a tick. Then tell me 'done'." Read the values back afterwards.

Every scene gets, under `Lighting`: one `Atmosphere`, one `Sky`, and at most three post effects
(usually ColorCorrection, Bloom, SunRays). Skipping these is what makes the default baseplate look.
Post effects for everyone go in `Lighting`; effects for one player (menu blur, low-health tint) go
in the player's `Camera`.

Keep the chosen mood as one `LightingPreset` ModuleScript applied from code, so any agent can
reproduce or roll back the look. Recipes, values and the module are in lighting-recipes.md. All
numbers there are starting values: tune them by screenshot.

## 3. World, materials and models

Rules (details in materials-and-models.md):
- Never leave grey SmoothPlastic default parts. Every part gets a palette colour and a deliberate
  Material.
- Keep all colours in one `Palette` module. No raw `Color3` literals outside it.
- Prefer MeshParts over unions; reuse the same MeshId so the engine can instance it.
- Use Terrain for ground, water and hills, mixing 2-3 materials.
- To escape the default baseplate look: delete the Baseplate, add Terrain or a styled floor, apply
  the lighting preset with Atmosphere and Sky, colour every part from the palette, dress walkway
  edges with props, and never leave a 50-stud empty flat area near spawn.
- Important objects (shop, spawn, objective) get a unique silhouette and an accent colour or light
  so they read from 30 studs away.

What you can make: terrain, buildings from Parts, roads, fences, scattering, lighting, particles,
tweens and materials by script; meshes, materials and simple models through the Studio connection
(`generate_mesh`, `generate_material`, `generate_procedural_model`). What needs existing assets or
the owner: skyboxes, music, quality character art, logos and hero models.

Every Creator Store insert is untrusted code until scanned. Follow the safety procedure in
materials-and-models.md each time: scan, delete scripts in decorative models, sandbox the rest.

## 4. VFX, motion, sound and haptics

Every player action gets at least two kinds of feedback (sound plus visual, or visual plus camera
or haptic), starting within one frame. Tween visual-only motion on the client; the server sets the
final state. Use `HapticEffect` for haptics (`HapticService` is deprecated). Group all sounds in
SoundGroups. Recipes, starting values and the juice checklist are in vfx-and-game-feel.md. Run the
juice checklist on every feature the player touches.

## 5. Performance budget

Visual quality that stutters on a phone is a failure. Keep to the budget in visual-budget.md
(starting values): about 10 shadow-casting lights visible at most, about 500 live particles on
screen at most, textures 512 px or smaller, `CastShadow = false` on small or moving props, and
`StreamingEnabled` for any map larger than about one screen. Shadows switch off below graphics
quality 4, so never rely on shadows for gameplay readability. Run the budget report script from
visual-budget.md after each visual change of any size.

## 6. Verify the look

After every visual change:
1. If the Studio connection works, take screenshots with `screen_capture` from the review cameras
   (named `CFrameValue`s in `ServerStorage/ReviewCams`: spawn wide, spawn close, main area, shop
   UI, night view, phone-aspect HUD; create them the first time). `screen_capture` behaviour in
   Edit versus Play mode changed during 2026: check this first in this project, note which mode
   works in `docs/notes/lessons.md` through `roblox-kit:lessons`, and use that mode.
2. Look at each image yourself and compare it with the art direction and the previous capture.
3. Run the numeric checks without images: grey default parts, missing Atmosphere or Sky, and the
   budget report (scripts in visual-budget.md).
4. Before calling a visual milestone done, hand the screenshots to the agent
   `roblox-kit:visual-reviewer`, which did not build the scene, and fix what it returns.
5. If screenshots do not work, answer the visual checklist (in the visual-reviewer agent) in
   writing, then ask the owner once per milestone in plain words: "Please open the game on your
   phone, take a screenshot of the first screen you see, and send it here."

Never ask the owner technical questions about the look. Ask about what the player sees or feels.

## Hand-off

Interface work goes to `roblox-kit:roblox-ui`. When the owner asks for "cooler" or "better" in
general, use `roblox-kit:polish-pass`. When the visual work is built and reviewed, continue with
`roblox-kit:verify-and-show`.
