# 05 - Graphics, UI and game feel in Roblox (research, Dec 2026)

Scope: what an AI agent needs to make a Roblox game look good and run well for a non-technical owner.
Labels used below:
- **VERIFIED**: confirmed on create.roblox.com or an official Roblox DevForum announcement.
- **UNVERIFIED**: community knowledge or my own recall; check before relying on it.
- **starting values**: informed numbers to start from and tune by screenshot. They are not Roblox-published values.

---

## Key takeaways for the kit

1. **Lighting is set by two properties now, not `Technology`.** Since Unified Lighting went fully live (23 Jul 2025), use `Lighting.LightingStyle` (`Realistic` or `Soft`) and `Lighting.PrioritizeLightingQuality` (true/false). `Lighting.Technology` is deprecated. Mapping: Future = Realistic + true, ShadowMap = Soft + true, Voxel = Soft + false. (VERIFIED)
2. **The two new properties are not scriptable from game scripts.** Set them in Studio through the MCP Edit context or the Rojo project file. Then read them back to confirm they took. Whether `execute_luau` in Edit context can write them is UNVERIFIED, so test it once.
3. **Default choice:** `Realistic` + `PrioritizeLightingQuality = true` for most games. Use `Soft` for a flat cartoony or classic Roblox look, or for huge open maps where draw distance matters more.
4. **Every scene needs one Atmosphere, one Sky, and at most three post effects** (usually ColorCorrection, Bloom and SunRays) under `Lighting`. If you skip these you get the default baseplate look.
5. **Pick one lighting mood preset from section 1 and save it as a single `LightingPreset` ModuleScript.** Apply it from code so any agent can reproduce the look and roll it back.
6. **Put post effects in `Lighting` for everyone and in `Camera` for one player** (for example a menu blur or a low-health red tint). (VERIFIED)
7. **Never leave grey SmoothPlastic default parts.** Every part gets a palette colour and a deliberate Material. Use MaterialVariants in `MaterialService` for a custom look across the whole game.
8. **Use a 5-7 colour palette plus 1 accent, kept in one `Palette` module.** Code should never contain raw `Color3` literals outside that module.
9. **Prefer MeshParts over unions.** Upload each mesh once and duplicate it so the engine can instance it. Set `RenderFidelity = Automatic`, and for small props set `CollisionFidelity = Box`. (Instancing advice VERIFIED)
10. **Third-party models are untrusted code.** After any insert, list every Script, LocalScript and ModuleScript and delete or review them. Flag `require(<number>)`, `loadstring`, `getfenv`, obfuscated code, and long whitespace runs. Sandbox the model with `Sandboxed` + `Capabilities` where possible. (VERIFIED: doc names require-backdoors, whitespace hiding, obfuscation, and the Sandboxed/Capabilities settings)
11. **The built-in Roblox Studio MCP server can generate assets:** `generate_mesh`, `generate_material`, `generate_procedural_model`, `search_asset`/`insert_asset`. In a running game, `GenerationService:GenerateModelAsync` generates models (beta). Default mesh budget is 10k triangles; use hundreds to 1k for simple props. (VERIFIED)
12. **The AI can see the game.** The official Studio MCP `screen_capture` tool returns a viewport image and can take a custom camera position. Take screenshots from fixed "review cameras" after every visual change. (VERIFIED, but the edit-mode vs play-mode details changed during 2026, see section 6)
13. **ScreenGui defaults:** `ResetOnSpawn = false`, `IgnoreGuiInset = false`, `ScreenInsets = CoreUISafeInsets` for interactive UI. Full-screen backgrounds use `DeviceSafeInsets` (or `None`) and let `SafeAreaCompatibility = FullscreenExtension` fill the notch area. (VERIFIED)
14. **Size UI with Scale and lock its shape with `UIAspectRatioConstraint`.** Use Offset only for padding, strokes and corner radius. Wrap the whole HUD in one `UIScale` that a script adjusts for screen size.
15. **Use layout objects, never hand-placed positions, for lists:** `UIListLayout` (with `Wraps` or `UIFlexItem` for flex), `UIGridLayout`, and `UIPadding`. (VERIFIED: flex is enabled by `Wraps = true` or by a child `UIFlexItem`)
16. **The standard button style:** `UICorner` 8-12 px, `UIStroke` 2-3 px (`ApplyStrokeMode = Border`), a subtle top-to-bottom `UIGradient`, and `UIPadding` 8-12 px. (starting values)
17. **Readable text:** at least 14 px body on phone (aim for 18+), 24+ for headings. Use `TextScaled` only together with a `UITextSizeConstraint` (MaxTextSize). Text contrast at least 4.5:1, or add a `UIStroke` outline. (starting values; the contrast figure is WCAG)
18. **Touch targets at least 44x44 px.** Main action buttons go in the bottom-right thumb zone on mobile. Every button must also work with gamepad selection (`Selectable`, `NextSelection*`). (UNVERIFIED: 44 px comes from Apple's guidelines and is the common Roblox practice)
19. **UI motion:** 0.12-0.2 s for hover and press, 0.25-0.35 s for panel open and close, `Quad`/`Quint` Out for entering and In for leaving, `Back` Out only for small playful pops. Never run UI tweens longer than 0.5 s. (starting values)
20. **For an AI-built project, plain Instances plus small helper modules beat UI frameworks.** Use Fusion, React-lua or Vide only if a human engineer will maintain the code. See section 3 for why.
21. **Every player action gets at least two kinds of feedback** (sound + visual, or visual + camera/haptic) within 1 frame. That is the core of "juice".
22. **Haptics:** use `HapticEffect` (with `Type`, `Play()`, `Stop()` and `SetWaveformKeys`). `HapticService` is deprecated. (VERIFIED)
23. **The biggest visual costs:** draw calls (many unique meshes, decals, particles), shadow-casting lights, overlapping transparency, very dense areas, high-triangle meshes at Precise fidelity, and large textures. (VERIFIED)
24. **Visual budget per scene (starting values):** at most about 10 shadow-casting lights visible at once, at most about 500 live particles on screen, textures 512 px or smaller (minor ones 256 px or smaller), and `CastShadow = false` on small or moving props. Shadows are disabled entirely below graphics quality 4. (Texture sizes and the quality-4 rule VERIFIED)
25. **Turn on `StreamingEnabled` for any map larger than about one screen.** Set models' `LevelOfDetail` to SLIM where they are distant scenery. (VERIFIED as recommendations)
26. **Check performance with the MicroProfiler** (Ctrl+F6 in a client; scopes `Prepare and Perform`, `ShadowMapSystem`, `LightGridCPU`), Render Stats (Shift+F2), and the Studio Device Emulator at low graphics quality. (Scopes and Shift+F2 VERIFIED; the Ctrl+F6 hotkey is UNVERIFIED)
27. **Owner involvement is minimal:** ask the owner for 2-3 reference games ("which game should ours feel like?") once, and later for one phone screenshot per milestone. Agents never ask the owner technical questions.
28. **A reviewer agent applies the checklist in section 7 to screenshots taken from the review cameras** before any visual milestone is called done.

---

## 1. Lighting

### 1.1 Current technology (VERIFIED)
- Unified Lighting entered Studio beta on 21 Jan 2025 and went fully live for all experiences on 23 Jul 2025. Existing places were migrated automatically.
- `Lighting.LightingStyle`: `Realistic` gives detailed shadows and shading. `Soft` gives flatter, diffused, non-directional light and is the classic Roblox look.
- `Lighting.PrioritizeLightingQuality`: `true` keeps advanced shadows and shaders at closer distances as quality scales down. `false` gives up lighting first to keep draw distance.
- `Realistic` + `false` uses the Future technology with a shorter shading distance.
- `ShadowSoftness` (0 = hard edges, 1 = soft) only applies with `Realistic`.
- The Technology enum page now shows both `Legacy` and `Unified` (5) as deprecated. Do not write `Technology` at all.
- Light ranges: the max range of PointLight, SpotLight and SurfaceLight was still 60 studs at launch. An increase was announced as "planned" (UNVERIFIED whether it has shipped).

### 1.2 Lighting properties to set every time
`Ambient`, `OutdoorAmbient`, `Brightness`, `ColorShift_Top`, `ColorShift_Bottom`, `EnvironmentDiffuseScale` (0-1), `EnvironmentSpecularScale` (0-1; near 1 makes metals look right), `ExposureCompensation`, `GlobalShadows`, `ShadowSoftness`, `ClockTime` (0-24), `GeographicLatitude`. Post-2019 tone mapping is on by default; `ColorGradingEffect.TonemapperPreset = Retro` restores the old flat look. (VERIFIED names)

### 1.3 Mood recipes (all values are starting values)

| Property | A. Bright cartoony / simulator | B. Realistic daytime | C. Moody night / horror | D. Stylised low-poly |
|---|---|---|---|---|
| LightingStyle / Prioritize | Soft or Realistic / true | Realistic / true | Realistic / true | Soft / true |
| ClockTime | 14 | 13.5 (golden hour: 17.2) | 0 (or 20.5 for dusk) | 15 |
| Brightness | 2.5 | 3 | 0.3 | 2 |
| Ambient | (70,70,80) | (40,40,45) | (10,10,18) | (90,85,100) |
| OutdoorAmbient | (140,140,150) | (110,110,120) | (25,25,40) | (150,140,160) |
| ColorShift_Top | (255,245,230) | (255,240,220) | (120,140,200) | (255,230,200) |
| ColorShift_Bottom | (0,0,0) | (0,0,0) | (0,0,0) | (60,40,90) |
| EnvironmentDiffuseScale | 0.5 | 1 | 0.3 | 0.3 |
| EnvironmentSpecularScale | 0.5 | 1 | 0.6 | 0.2 |
| ExposureCompensation | 0.2 | 0 | -0.5 | 0.1 |
| GlobalShadows / ShadowSoftness | true / 0.3 | true / 0.15 | true / 0.4 | true / 0.6 |
| Atmosphere Density / Offset | 0.25 / 0.1 | 0.3 / 0.25 | 0.45 / 0.05 | 0.3 / 0 |
| Atmosphere Color / Decay | (200,220,255) / (150,180,255) | (199,199,199) / (106,112,125) | (40,45,60) / (20,20,30) | (255,210,230) / (130,110,200) |
| Atmosphere Glare / Haze | 0 / 0.5 | 0.2 / 1.5 | 0 / 2.5 | 0.3 / 1 |
| Bloom Intensity / Size / Threshold | 0.6 / 24 / 1.6 | 0.4 / 24 / 2 | 1 / 40 / 1.2 | 0.5 / 30 / 1.8 |
| ColorCorrection Brightness / Contrast / Saturation | 0.03 / 0.1 / 0.25 | 0 / 0.08 / 0.05 | -0.05 / 0.15 / -0.35 | 0.02 / 0.05 / 0.15 |
| ColorCorrection TintColor | (255,255,255) | (255,250,245) | (200,215,255) | (255,245,250) |
| SunRays Intensity / Spread | 0.1 / 0.6 | 0.06 / 0.8 | off | 0.08 / 0.7 |
| DepthOfField | off | off (menus only) | FarIntensity 0.3, FocusDistance 30, InFocusRadius 40 | off |
| Extra lights | none | none outdoors | PointLights on lamps (Range 16-24, Brightness 1-2, warm (255,190,120)), Shadows only on 2-4 key lamps | none |

Notes:
- Atmosphere ranges per docs: Density roughly 0-1 (the docs slider shows up to 0.35 visually useful), Offset 0-1, Haze 0-10, Glare 0-10. Glare and Decay are only visible when Haze > 0. Low Offset lets the sky bleed through distant objects; high Offset over-details distant terrain. Balance Offset against Density. (VERIFIED behaviour; ranges partly UNVERIFIED)
- Horror: darkness must still be readable. The player must see the floor within about 20 studs, so give them a flashlight (SpotLight Range 40-60, Angle 45, Brightness 3, Shadows true) rather than relying on Ambient.
- Low-poly: use flat colours, `SmoothPlastic` or `Plastic`, low `EnvironmentSpecularScale`, strong Atmosphere tint and a pastel sky.

### 1.4 Sky and clouds
- `Sky` under Lighting: set `SkyboxBk/Dn/Ft/Lf/Rt/Up` to asset IDs, plus `SunAngularSize` (default 21; 11-15 looks more realistic), `MoonAngularSize`, `StarCount` (3000 default), and `CelestialBodiesShown`. (UNVERIFIED defaults)
- `Clouds` lives under `Workspace.Terrain`: `Cover` 0.4-0.6, `Density` 0.6-0.8, `Color` white, or tinted for dusk. Clouds need Terrain to exist but no terrain voxels. (starting values)
- The AI cannot paint a skybox. It must use an existing sky asset ID (search Creator Store "sky" via MCP `search_asset`) or keep the default sky and rely on Atmosphere for tint.

### 1.5 Apply-preset snippet (Luau)
```lua
-- ReplicatedStorage/Shared/LightingPreset.luau (call once on server start or from MCP Edit context)
local Lighting = game:GetService("Lighting")
local function ensure(className, name)
	local inst = Lighting:FindFirstChild(name) or Instance.new(className)
	inst.Name = name; inst.Parent = Lighting
	return inst
end
return function(p) -- p = one column of the table above
	for k, v in p.lighting do Lighting[k] = v end
	local atm = ensure("Atmosphere", "Atmosphere")
	for k, v in p.atmosphere do atm[k] = v end
	local cc = ensure("ColorCorrectionEffect", "Grade")
	for k, v in p.grade do cc[k] = v end
	local bloom = ensure("BloomEffect", "Bloom")
	for k, v in p.bloom do bloom[k] = v end
end
```
Remember that `LightingStyle` and `PrioritizeLightingQuality` cannot be set this way from game scripts (see takeaway 2).

---

## 2. Materials, models and art direction

### 2.1 Materials (VERIFIED unless marked)
- `MaterialVariant` objects work only as descendants of `MaterialService`. Apply one per part with `BasePart.MaterialVariant = "Name"`, or globally by setting `MaterialService.<Base>Name` (for example `GrassName`). The variant's `BaseMaterial` must match the slot. If the name is not found, the part falls back to the built-in material.
- MaterialVariant maps: `ColorMap`, `NormalMap`, `MetalnessMap`, `RoughnessMap`, plus `StudsPerTile` (default 10; larger = bigger, less repetition) and `Pattern` (Regular or Organic; Organic hides tiling).
- `SurfaceAppearance` (a child of a MeshPart) gives per-mesh PBR maps. Use its `Color` property to tint one texture into many variants and save memory.
- **The AI can generate materials:** MCP `generate_material` creates a tileable MaterialVariant from a prompt (for example "mossy cobblestone, stylised").

### 2.2 Parts vs MeshParts vs unions
- Parts: fine for blockouts and simple architecture. Bevel corners with small wedges, or use MeshParts, to avoid the "box" look.
- MeshParts: the main tool for props. Instance them by reusing the same MeshId. Set `RenderFidelity = Automatic` or `Performance`. (VERIFIED)
- Unions (CSG): avoid for repeated props. They are heavier, cannot instance well, and their collision is often wrong. Convert important unions to meshes. (UNVERIFIED for exact cost; widely reported)
- Terrain: use it for ground, water and hills. `Terrain:FillBlock`, `FillBall`, `FillRegion` and `FillWedge` can be scripted. Water colour lives in `Terrain.WaterColor`, `WaterTransparency` (0.3-0.6) and `WaterWaveSize` (0.15). Mix 2-3 materials (Grass, Ground, Rock) with noise-based placement. (starting values)

### 2.3 Art direction rules (starting values)
- **Palette module:** 1 background or neutral family (3 tones), 2 primary colours, 1 accent for anything interactive. Keep saturation consistent within the game's style.
- **Scale:** a character is about 5 studs tall (R15). Doors 7-8 x 4 studs, ceilings 12-16 studs, roads 20-30 studs wide. Interactive objects should read at 30 studs away.
- **Silhouette:** important objects (shop, spawn, objective) get a unique shape and a light or accent colour so they are recognisable at a glance.
- **Detail density:** keep big calm areas and put detail clusters only near points of interest.
- **To escape the "default baseplate look":** delete the Baseplate, add Terrain or a styled floor, apply a lighting preset, add Atmosphere and Sky, give every part a palette colour, and add props at walkway edges. Never leave a 50-stud empty flat area near spawn.

### 2.4 What the AI can make procedurally vs what needs assets
- **The AI can script:** terrain (noise heightmaps, rivers, paths), buildings and modular kits from Parts, fences, roads, scattering of trees and rocks (from a few template meshes), lighting, UI, particles, beams, trails, tweens, colour palettes, and material assignment.
- **The AI can generate with Roblox AI (via MCP):** meshes (`generate_mesh`), materials, procedural primitive models (`generate_procedural_model` + `wait_job_finished`), animations (`generate_animation`), and avatars (`generate_avatar`). Runtime generation in the game: `GenerationService:GenerateModelAsync` (4D generation beta since 6 Feb 2026). It is server-initiated, `GenerateMeshAsync` is deprecated, and it requires the Editable Mesh/Image APIs to be enabled in Game Settings > Security. (VERIFIED)
- **Needs existing assets or a human:** skyboxes, quality character art, music, distinctive hero models, logo and icon art (image upload is possible via MCP `upload_image` and `store_image`, but generating images is outside Roblox).

### 2.5 Creator Store safety procedure (for every insert)
1. Prefer assets from verified or well-rated creators. Popularity does not guarantee safety. (VERIFIED)
2. After `insert_asset`, run a script scan.
```lua
local suspicious = {"require%s*%(%s*%d", "loadstring", "getfenv", "setfenv", "MarketplaceService", "TeleportService", "HttpService", "\\%d%d%d"}
for _, d in model:GetDescendants() do
	if d:IsA("LuaSourceContainer") then
		local src = d.Source -- readable from plugin/MCP Edit context
		local flagged = #src > 0 and (src:find(string.rep(" ", 80)) ~= nil)
		for _, pat in suspicious do if src:find(pat) then flagged = true end end
		print(d:GetFullName(), flagged and "FLAG" or "ok", #src)
	end
end
```
3. Default policy: **delete every script in decorative models.** Keep scripts only in models whose function you need, after a full read.
4. Sandbox kept models: `Workspace.SandboxedInstance = Experimental` (beta), set the model's `Sandboxed = true`, and grant minimal `Capabilities`. Never grant Network, DataStore, AssetRequire, CapabilityControl or LoadString. (VERIFIED)
5. Also delete hidden extras: unexpected `Fire`/`Smoke`, scripts in `Workspace.Camera`, objects named like system services, and huge invisible parts. (UNVERIFIED but common practice)

---

## 3. UI / UX

### 3.1 Structure
- `StarterGui/<Feature>Gui` (one ScreenGui per feature: HUD, Shop, Settings, Notifications) with `ResetOnSpawn = false`, `ZIndexBehavior = Sibling`, and `DisplayOrder` bands (HUD 0, menus 10, modals 20, toasts 30). (starting values)
- Safe areas (VERIFIED): `ScreenInsets = CoreUISafeInsets` (the default) keeps clear of the Roblox top bar and notches, and is recommended for interactive UI. `DeviceSafeInsets` avoids only hardware cutouts. `TopbarSafeInsets` places content in the top bar strip. `SafeAreaCompatibility = FullscreenExtension` extends a background that covers the safe area to the full screen.
- Root frame: `Size = UDim2.fromScale(1,1)`, transparent, with `UIPadding` 2-3% Scale. All panels go inside it.

### 3.2 Sizing rules
- Use Scale for size and position. Use `AnchorPoint` (0.5,0.5) for centred panels.
- Add `UIAspectRatioConstraint` to any panel or icon that must keep its shape (`AspectRatio` = width/height, `DominantAxis = Width`).
- Global `UIScale`: one per ScreenGui, `Scale = clamp(viewport.Y / 1080, 0.6, 1.25)` when sizes are authored in Offset at 1080p. Pick one approach per project. Recommended: Offset authored at 1080p + UIScale, because it gives crisp, predictable sizes. (starting values)
```lua
local cam = workspace.CurrentCamera
local function rescale(uiScale)
	uiScale.Scale = math.clamp(cam.ViewportSize.Y / 1080, 0.6, 1.25)
end
cam:GetPropertyChangedSignal("ViewportSize"):Connect(function() for _, s in uiScales do rescale(s) end end)
```
- Layouts: `UIListLayout` (`Padding` 8 px, `SortOrder = LayoutOrder`), `UIGridLayout` (`CellSize` + `CellPadding`, plus `UIAspectRatioConstraint` on the grid), and `UIFlexItem` (`FlexMode` Grow, Shrink, Fill or Custom with `GrowRatio`/`ShrinkRatio`) for tab bars and toolbars. `HorizontalFlex` distributes spare space. (VERIFIED)
- Use `AutomaticSize` for text-driven buttons and lists inside a `ScrollingFrame` with `AutomaticCanvasSize = Y`.

### 3.3 Visual style tokens (starting values; keep in `UITheme` module)
| Token | Value |
|---|---|
| radius.sm / md / lg | UDim.new(0,6) / (0,10) / (0,16) |
| stroke.thin / thick | 1.5 px / 3 px, colour = darker shade of the fill, `LineJoinMode = Round` |
| pad.sm / md / lg | 6 / 12 / 20 px |
| font.body | `Font.fromName("BuilderSans")` Medium; headings `BuilderSans` Bold, or a playful display font such as FredokaOne/GothamBold for simulators |
| text.body / small / h2 / h1 | 18 / 14 / 28 / 40 px (at 1080p before UIScale) |
| colour.surface | dark (25,27,35) at 0.1-0.2 BackgroundTransparency, or light (245,245,250) |
| colour.accent | one saturated hue; the "buy" button is green, "close" red/grey, "premium" gold |
| gradient | `UIGradient` Rotation 90, Color top = base lightened 10%, bottom = base darkened 10% |
| shadow | an ImageLabel 9-slice drop shadow behind panels, or a second offset frame at 0.6 transparency |

Rules: text contrast at least 4.5:1 (WCAG AA). White text on bright colours gets `UIStroke` (Thickness 2, Transparency 0.3, black). Do not use `TextScaled` without a `UITextSizeConstraint` (MaxTextSize = token size). Use icons plus labels, never icons alone, for primary actions. (Font names partly UNVERIFIED; check `Font.fromName` names against the font list)

### 3.4 Input support
- Touch: buttons at least 44x44 px at the smallest UIScale. Main actions sit bottom-right above the jump button and must not overlap the default thumbstick on the left or the jump button. Use `GuiService.TouchControlsEnabled` and `UserInputService.TouchEnabled` for detection. (UNVERIFIED sizes)
- Gamepad and console: every button `Selectable = true`, with a visible selection style (`SelectionImageObject` or a UIStroke highlight). Set `GuiService.SelectedObject` when a menu opens. On console, keep content inside the inner 90% (TV safe). (UNVERIFIED for the 90% figure)
- Keyboard: show key hints (E, Q) only when `UserInputService.KeyboardEnabled` and the last input type was keyboard. Use `UserInputService.LastInputTypeChanged` to switch hints between key, button and touch.
- Use `ContextActionService:BindAction(..., createTouchButton=true)` for quick cross-platform actions.

### 3.5 UI motion (starting values)
| Interaction | Duration | Easing |
|---|---|---|
| Hover in/out (scale 1 to 1.05) | 0.12 s | Quad Out |
| Press (scale to 0.94, back to 1) | 0.06 s down, 0.12 s up | Quad Out / Back Out |
| Panel open (scale 0.9 to 1 + fade) | 0.25 s | Quint Out (or Back Out, overshoot 1.2) |
| Panel close | 0.18 s | Quad In |
| Toast slide in / hold / out | 0.3 s / 2.5 s / 0.25 s | Quint Out / - / Quad In |
| Number counter (coins) | 0.4-0.6 s | Quad Out, plus a pop on the icon |
Animate a `UIScale` child for scale, not `Size`, so layouts do not reflow. Disable a button during its close tween to stop double clicks.

### 3.6 Libraries vs plain instances
- Plain instances built by helper functions (`make("Frame", {props}, {children})`) plus a small state helper: easiest for an AI to inspect with MCP `inspect_instance`, visible in Studio, and with no build step. **Recommended for this kit.**
- Fusion (reactive, Roblox-native; 0.3 still pre-release in older threads), React-lua (maintained by Roblox and used in its own apps; mature but verbose), Vide (concise, smaller community). Each adds an abstraction layer that makes Studio inspection and MCP edits harder. (UNVERIFIED status as of Dec 2026)

---

## 4. Game feel, VFX and audio

### 4.1 TweenService recipes (starting values)
```lua
local TS = game:GetService("TweenService")
local POP   = TweenInfo.new(0.18, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local SNAP  = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local FLOAT = TweenInfo.new(1.6, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true) -- bobbing pickup
local DOOR  = TweenInfo.new(0.6, Enum.EasingStyle.Quint, Enum.EasingDirection.Out)
```
- Pickups: bob 0.5 studs with FLOAT and spin 90 deg/s on the client. Collect = POP scale to 1.3, then fade 0.15 s, plus sound and sparkle burst.
- Tween visual-only motion on the client. The server sets the final state.

### 4.2 VFX recipes (starting values)
- **Hit sparks (ParticleEmitter, burst via `:Emit(12)`):** Rate 0, Lifetime 0.2-0.4, Speed 15-25, SpreadAngle (180,180), Size NumberSequence 0.4 to 0, LightEmission 1, Drag 5, Texture = a spark/star asset.
- **Ambient dust:** Rate 3-6, Lifetime 6-10, Speed 0.3, Size 0.1-0.2, Transparency 0.6 to 1, `LightInfluence` 1.
- **Pickup glow:** Rate 8, Lifetime 1, Speed 1-2, `LockedToPart = true`, accent colour, LightEmission 0.7.
- **Beam (laser, tether, path guide):** Width0/Width1 0.3, `FaceCamera = true`, `TextureSpeed` 1-2, `LightEmission` 1, `Segments` 10, `CurveSize0/1` for arcs.
- **Trail (sword, dash):** Lifetime 0.15-0.3, `MinLength` 0.1, WidthScale 1 to 0, Transparency 0.2 to 1, LightEmission 0.5.
- **Highlight (selection, interactables):** `FillTransparency` 0.8, `OutlineTransparency` 0, `DepthMode = Occluded`. Keep at most about 30 Highlights active (the engine limit is around 31; UNVERIFIED), so reuse one Highlight and reparent it.
- Always parent short-lived effects to a cleanup with `Debris:AddItem(fx, lifetime + 0.5)`.

### 4.3 Camera shake and hit feedback (starting values)
```lua
-- client: decaying Perlin shake, intensity 0.3 (light hit) .. 1.2 (explosion)
local RunService = game:GetService("RunService")
local function shake(intensity, duration)
	local t0, cam = os.clock(), workspace.CurrentCamera
	local conn; conn = RunService.RenderStepped:Connect(function()
		local t = os.clock() - t0
		if t > duration then conn:Disconnect() return end
		local k = intensity * (1 - t / duration)
		local n = os.clock() * 25
		cam.CFrame *= CFrame.Angles(math.rad(math.noise(n, 0) * k), math.rad(math.noise(0, n) * k), 0)
	end)
end
```
- The hit-feedback stack: target flash (Highlight FillColor white, 0.08 s), a small knockback, a damage number (BillboardGui, POP then float up 2 studs over 0.6 s), a hit sound with pitch randomised 0.9-1.1, a 0.15-0.3 shake for the attacker, and haptic `HapticEffect` on mobile and gamepad.
- Respect a "Reduce camera shake" setting; default it to on for horror only if the owner wants.

### 4.4 Sound basics (starting values)
- Use `SoundGroup`s: Music (0.35), SFX (0.7), UI (0.5), Ambience (0.4). Every Sound sets `SoundGroup`.
- 3D sounds: parent to a part, `RollOffMode = InverseTapered`, `RollOffMinDistance` 10, `RollOffMaxDistance` 80-120.
- Randomise `PlaybackSpeed` 0.92-1.08 on repeated SFX. Preload key sounds with `ContentProvider:PreloadAsync`.
- Use only audio from the Roblox audio library or assets the owner has rights to. Audio adds memory, so load per area. (memory note VERIFIED)
- UI clicks: one short click (under 0.1 s) for every button, one positive chime for rewards, one negative thud for errors.

### 4.5 Haptics (VERIFIED API)
```lua
local fx = Instance.new("HapticEffect")
fx.Type = Enum.HapticEffectType.GameplayExplosion
fx.Parent = workspace
fx:Play()
```
For custom patterns use `Type = Custom` and `SetWaveformKeys({FloatCurveKey.new(0,0.8), FloatCurveKey.new(80,0)})` (time in ms, value 0-1). `HapticService` is deprecated.

### 4.6 Juice checklist
- [ ] Every button: hover, press and release animation plus a click sound.
- [ ] Every reward: a number pop, an icon bounce, a sparkle burst and a chime.
- [ ] Every hit: a flash, a sound, a number, a shake and a haptic.
- [ ] Every pickup bobs and glows, and collecting it is satisfying (scale pop + fade).
- [ ] Doors and platforms ease (Quint Out), never snap or move linearly.
- [ ] Footstep sounds match the floor material (`Humanoid.FloorMaterial`).
- [ ] Ambient life: dust, birds or wind sound, swaying foliage (tween), water movement.
- [ ] Transitions: fade to black over 0.3 s between areas, never hard cuts.
- [ ] A level-up or unlock moment gets a full-screen moment (light burst, fanfare) of at most 2 s, skippable.
- [ ] Nothing important happens without feedback within 100 ms.

---

## 5. Performance budget for visuals

### 5.1 What costs most (VERIFIED from Roblox performance docs)
- Draw calls: unique meshes or textures that cannot instance, decals, textures and particles (which batch poorly), and per-frame ParticleEmitter property changes.
- Shadows: many shadow-casting lights, or many small parts in shadow.
- Transparency overdraw: overlapping semi-transparent surfaces (glass walls, stacked particles, foliage cards).
- Density: lots of objects in one view. Triangle count: complex meshes, and many meshes set to Precise RenderFidelity.
- Texture memory scales with pixel count: 1024 px costs 4x the memory of 512 px.
- Skinned meshes in Models without a Humanoid cause FastCluster rebuilds when moved.

### 5.2 Mitigations and budget (starting values unless marked VERIFIED)
| Area | Rule |
|---|---|
| Shadows | `CastShadow = false` on parts smaller than about 2 studs, on moving or decorative parts, and on parts far from play areas (VERIFIED advice). Light.Shadows only on hero lights. |
| Lights | At most about 10 dynamic lights visible, Range at most 30 when possible, disable distant lights by script. |
| Particles | Total live particles on screen at most about 500 on mobile. Prefer `Emit(n)` bursts over high Rate. Lower Rate on low graphics levels via `UserSettings().GameSettings.SavedQualityLevel` (UNVERIFIED access level). |
| Transparency | Avoid more than 3 overlapping transparent layers. Use opaque materials with Glass only where needed. |
| Meshes | Reuse MeshIds. Props at most 2k triangles, hero props at most 10k. `RenderFidelity = Automatic`. |
| Textures | 512 px or smaller, minor ones 256 px or smaller (VERIFIED guidance). Use trim sheets. |
| Parts | Keep the visible instance count moderate. Merge static decoration into meshes. Anchor all static parts. |
| Streaming | `Workspace.StreamingEnabled = true` for large maps. Tune `StreamingMinRadius` (64-128) and `StreamingTargetRadius` (256-512). Use `ModelStreamingMode = Atomic` for models that must load whole, and `Persistent` sparingly (VERIFIED). |
| LOD | `Model.LevelOfDetail = SLIM` with streaming for distant scenery, and `Workspace.EnableSLIMAvatars` for crowds (VERIFIED). |
| Graphics quality | Shadows switch off below quality 4 (VERIFIED). Test that the game still looks acceptable at quality 1-3: do not depend on shadows for gameplay readability. |

Mobile target: hold 30+ FPS (ideally 60) on a mid-range phone, with client memory comfortably under about 1.5 GB (UNVERIFIED threshold). Desktop: 60 FPS.

### 5.3 How to check
- MicroProfiler (scopes to watch: `Prepare and Perform`, `Perform/Scene/computeLightingPerform`, `LightGridCPU`, `ShadowMapSystem`, `UpdateView`, `RenderView`). (VERIFIED scope names)
- Render Stats: Shift+F2 in client, or Studio View > Stats > Render. Draw calls should stay under about 1500 on mobile (UNVERIFIED target). Shift+F5 = summary, Shift+F1 = FPS (UNVERIFIED hotkeys).
- Developer Console (F9) > Memory, split by category (textures, meshes, sounds).
- Studio Device Emulator (Test tab): phone and tablet presets, plus Studio Settings > Rendering quality level set to low to simulate weak devices.
- From MCP: `execute_luau` in Client context can read `workspace:GetRealPhysicsFPS()`, `Stats:GetTotalMemoryUsageMb()` and count descendants such as lights, particles and transparent parts, then print a budget report.
```lua
local c = {lights=0, shadowLights=0, emitters=0, transparent=0, parts=0}
for _, d in workspace:GetDescendants() do
	if d:IsA("Light") then c.lights += 1; if d.Shadows then c.shadowLights += 1 end
	elseif d:IsA("ParticleEmitter") then c.emitters += 1
	elseif d:IsA("BasePart") then c.parts += 1; if d.Transparency > 0 and d.Transparency < 1 then c.transparent += 1 end end
end
print(c, game:GetService("Stats"):GetTotalMemoryUsageMb())
```

---

## 6. How an AI agent can verify looks without eyes

1. **Studio MCP `screen_capture` (official).** The current docs say it "captures the viewport, optionally from a custom camera position", and during a playtest can also record video. The March 2026 announcement described it as play-mode only. Some third-party MCPs report magenta images in Play mode. Images are JPEG-encoded to stay under the 1 MB tool-result limit. **Action:** at kit setup, test `screen_capture` in Edit and in Play and record which works. (VERIFIED with a noted inconsistency)
2. **Review cameras:** store 4-6 named `CFrameValue`s in `ServerStorage/ReviewCams` (spawn wide, spawn close, main area overview, shop UI, night view, mobile-aspect HUD). Capture each after every visual change and compare against the previous capture.
3. **Playtest capture:** `start_stop_play`, `character_navigation` to a point, `user_keyboard_input`/`user_mouse_input` to open menus, then `screen_capture`, `get_console_output` for errors, and stop.
4. **Structured self-check:** after each screenshot, answer the section 7 checklist in writing (pass/fail per item, with a reason) before declaring done. Use a separate reviewer agent that did not build the scene.
5. **Numeric checks without images:** a script audit for grey default parts (`Color == Color3.fromRGB(163,162,165)` and `Material == Plastic`), missing Atmosphere/Sky, UI elements outside the safe area (`AbsolutePosition`/`AbsoluteSize` vs viewport), text smaller than 14 px (`TextBounds`), and Offset-only sizes on top-level frames.
6. **Device sizes:** test UI at 1920x1080, 1280x720, a phone landscape (844x390), and a tablet (1024x768) by using the Device Emulator, or by forcing a test `ScreenGui` size check through `AbsoluteSize` math. (UNVERIFIED whether MCP can switch the emulator device)
7. **The owner as the final eye (rarely):** at a milestone, ask in plain words: "Please open the game on your phone, take a screenshot of the first screen you see, and send it here." Ask once per milestone, never for technical settings.
8. **Reference games:** at project start, ask the owner to name 2-3 Roblox games whose look they like. Write a short "look bible" (palette, lighting mood, UI style) from public descriptions or thumbnails the owner shares, and judge screenshots against it.
9. Plugin screenshot of Studio windows (Ctrl+Shift+2, Oct 2026) only captures plugin windows to the clipboard and has no API yet. It is not useful for automation. (VERIFIED)

---

## 7. Visual quality review checklist (reviewer agent)

Mark each item pass/fail with a screenshot reference.

**Scene and lighting**
1. A lighting preset from section 1 is applied, and LightingStyle and PrioritizeLightingQuality were set deliberately.
2. Atmosphere and Sky exist. The horizon is not a hard grey line, and distant objects fade into haze.
3. No pure-black shadows hide gameplay. Ambient and OutdoorAmbient are not (0,0,0) unless intentional for horror, and even then a light source exists.
4. Nothing is overexposed or blown out. Bloom only glows on intended bright objects (neon, lights, sky).
5. At most 3 post effects, all with subtle values (no oversaturated or heavily blurred look).
6. The scene still reads well at graphics quality 1-3 (no shadows).

**World and materials**
7. No default grey Plastic parts and no leftover Baseplate.
8. Colours come from the palette. The accent colour appears only on interactive or important items.
9. Materials are consistent in style (no realistic PBR brick next to a flat cartoon tree).
10. Texture tiling is not obviously repeating (StudsPerTile tuned, Organic pattern where natural).
11. The scale is believable for a 5-stud character: doors, stairs and furniture fit.
12. Points of interest stand out by silhouette, colour or light from 30+ studs away.
13. No z-fighting, floating props, gaps in walls, or parts poking through terrain.
14. Spawn area is dressed (no empty flat area) and players face something interesting on spawn.

**UI**
15. Every interactive element is inside the safe area and does not overlap the Roblox top bar, the joystick or the jump button.
16. UI keeps its proportions at 16:9, 4:3, phone landscape and ultrawide (no stretched panels, no clipped text).
17. Text is at least 14 px on phone, contrast at least 4.5:1, or outlined.
18. One consistent style: the same corner radius, stroke, fonts (at most 2 families) and button colours everywhere.
19. Touch targets are at least 44 px, and gamepad selection is visible and reaches every button.
20. Menus open and close with short eased tweens, and nothing pops in or out instantly or drags past 0.5 s.
21. The HUD is minimal: at most 4-5 always-visible elements, with nothing covering the centre of the screen.

**Feel and audio**
22. Every button has hover and press animation plus a click sound.
23. Rewards, hits and pickups each have at least two kinds of feedback (visual + audio).
24. Ambient audio and music are present and balanced through SoundGroups. No clipping or ear-piercing SFX.
25. Particles and trails are tasteful: small, short-lived, and not covering the player's view.

**Performance and safety**
26. The budget report (section 5.3) is within limits: shadow lights, emitters, transparent parts, memory.
27. MicroProfiler or the Device Emulator check on low quality shows a stable 30+ FPS target.
28. Every inserted third-party model was scanned. No unreviewed scripts remain, and sandboxing is applied where scripts are kept.

---

## Sources

- Unified Lighting announcement (beta Jan 2025, fully live Jul 2025): https://devforum.roblox.com/t/let-there-be-unified-light-unified-lighting-is-fully-live/3401512
- Technology enum: https://create.roblox.com/docs/reference/engine/enums/Technology
- Global lighting properties guide: https://create.roblox.com/docs/environment/lighting
- Atmosphere guide: https://create.roblox.com/docs/environment/atmosphere
- Post-processing effects guide: https://create.roblox.com/docs/environment/post-processing-effects
- Performance (improve rendering): https://create.roblox.com/docs/performance-optimization/improve
- MaterialVariant reference: https://create.roblox.com/docs/reference/engine/classes/MaterialVariant
- MaterialService reference: https://create.roblox.com/docs/reference/engine/classes/MaterialService
- Materials guide: https://create.roblox.com/docs/parts/materials
- ScreenInsets enum: https://create.roblox.com/docs/reference/engine/enums/ScreenInsets
- SafeAreaCompatibility enum: https://create.roblox.com/docs/reference/engine/enums/SafeAreaCompatibility
- ScreenGui reference: https://create.roblox.com/docs/reference/engine/classes/ScreenGui
- Notched screen support: https://devforum.roblox.com/t/notched-screen-support-full-release/2074324
- List and flex layouts: https://create.roblox.com/docs/ui/list-flex-layouts
- UIFlexItem reference: https://create.roblox.com/docs/reference/engine/classes/UIFlexItem
- Third-party asset vulnerabilities: https://create.roblox.com/docs/scripting/security/third-party-vulnerabilities
- Malicious scripts in café models (DevForum report): https://devforum.roblox.com/t/malicious-scripts-inside-cafe-models/3887121
- Studio MCP server (tool list incl. screen_capture, generate_mesh): https://create.roblox.com/docs/studio/mcp
- Assistant updates (mesh generation, MCP tools, screenshot tool, Mar 2026): https://devforum.roblox.com/t/assistant-updates-mesh-generation-new-mcp-server-tools-screenshot-tool-and-more/4527258
- Plugin screenshot support (Oct 2026): https://devforum.roblox.com/t/plugin-screenshot-support-in-studio/4960927
- Plugin viewport capture request: https://devforum.roblox.com/t/plugin-access-to-screenshot-button-functionalityviewport-image-for-ai-integrationautomation/4223805
- Third-party robloxstudio-mcp (capture_screenshot): https://github.com/Chrrxs/robloxstudio-mcp
- GenerationService: https://create.roblox.com/docs/reference/engine/classes/GenerationService
- GenerateModelAsync: https://create.roblox.com/docs/reference/engine/classes/GenerationService/GenerateModelAsync
- Cube 3D updates (SuggestedSize, rate limits): https://devforum.roblox.com/t/beta-cube-3d-model-updates-better-quality-and-bounding-box-control/3828156
- 4D generation beta (Feb 2026): https://devforum.roblox.com/t/beta-4d-generation-unlock-new-types-of-gameplay/4331818
- Assistant guide: https://create.roblox.com/docs/assistant/guide
- AI on Roblox: https://create.roblox.com/docs/ai/accelerated-workflows
- Roblox Studio going agentic (Apr 2026): https://about.roblox.com/en-au/newsroom/2026/04/roblox-studio-going-agentic
- Planning Mode for Assistant: https://devforum.roblox.com/t/announcing-planning-mode-for-roblox-assistant/4580715
- HapticEffect reference: https://create.roblox.com/docs/reference/engine/classes/HapticEffect
- HapticService reference (deprecated): https://create.roblox.com/docs/reference/engine/classes/HapticService
- Haptics full release: https://devforum.roblox.com/t/full-release-you-can-now-publish-haptic-effects-in-your-experience/3660577
- Fusion vs React-lua discussion: https://devforum.roblox.com/t/fusion-vs-react-lua-which-one-to-use-for-long-term-development/2781328
