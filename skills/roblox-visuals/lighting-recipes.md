# Lighting recipes

Contents: 1. Properties to set every time. 2. Four mood recipes. 3. Mood notes. 4. Sky and
clouds. 5. The `LightingPreset` module. 6. Applying the two style settings.

Every number here is a starting value, chosen to give a good first look. They are not values
published by Roblox. Apply one recipe, take a screenshot, and tune from there.

## 1. Properties to set every time

On `Lighting`: `Ambient`, `OutdoorAmbient`, `Brightness`, `ColorShift_Top`, `ColorShift_Bottom`,
`EnvironmentDiffuseScale` (0-1), `EnvironmentSpecularScale` (0-1; near 1 makes metals look right),
`ExposureCompensation`, `GlobalShadows`, `ShadowSoftness`, `ClockTime` (0-24),
`GeographicLatitude`.

Tone mapping is on by default. `ColorGradingEffect.TonemapperPreset = Retro` restores the old flat
look if the art direction wants it.

Never write `Lighting.Technology`; it is deprecated.

## 2. Mood recipes (starting values)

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

Colours in brackets are RGB for `Color3.fromRGB`.

## 3. Mood notes

- Atmosphere: Glare and Decay only show when Haze is above 0. Low Offset lets the sky bleed
  through distant objects; high Offset over-details distant terrain. Balance Offset against
  Density. Exact useful ranges are not fully confirmed: tune by screenshot.
- Horror: darkness must still be readable. The player should see the floor within about 20 studs.
  Give them a flashlight (SpotLight Range 40-60, Angle 45, Brightness 3, Shadows true) rather than
  raising Ambient.
- Low-poly: flat colours, `SmoothPlastic` or `Plastic`, low `EnvironmentSpecularScale`, a strong
  Atmosphere tint and a pastel sky.
- Light ranges: PointLight, SpotLight and SurfaceLight range was capped at 60 studs at the Unified
  Lighting launch. A higher cap was announced as planned; check this first before relying on more.
- Keep at most three post effects. More than that usually looks muddy and costs frame time.

## 4. Sky and clouds

- `Sky` under `Lighting`: set `SkyboxBk`, `SkyboxDn`, `SkyboxFt`, `SkyboxLf`, `SkyboxRt`,
  `SkyboxUp` to asset IDs. `SunAngularSize`, `MoonAngularSize`, `StarCount` and
  `CelestialBodiesShown` also exist; their defaults are not confirmed, so read them in Studio
  before changing. A smaller `SunAngularSize` (11-15) tends to look more realistic.
- You cannot paint a skybox. Find an existing one with `search_asset` ("sky") through the Studio
  connection and run the Creator Store safety procedure from materials-and-models.md on it, or
  keep the default sky and let Atmosphere tint it.
- `Clouds` goes under `Workspace.Terrain`: `Cover` 0.4-0.6, `Density` 0.6-0.8, `Color` white, or
  tinted for dusk (starting values). Clouds need a Terrain object but no terrain voxels.

## 5. The `LightingPreset` module

Keep the chosen mood in one ModuleScript, for example
`ReplicatedStorage/Shared/LightingPreset.luau`, and call it once on server start or from the
Studio connection in Edit context. Each preset is one column of the table above.

```lua
local Lighting = game:GetService("Lighting")

local function ensure(className, name)
	local inst = Lighting:FindFirstChild(name) or Instance.new(className)
	inst.Name = name
	inst.Parent = Lighting
	return inst
end

return function(p) -- p = one column of the recipe table
	for k, v in p.lighting do Lighting[k] = v end
	local atm = ensure("Atmosphere", "Atmosphere")
	for k, v in p.atmosphere do atm[k] = v end
	local cc = ensure("ColorCorrectionEffect", "Grade")
	for k, v in p.grade do cc[k] = v end
	local bloom = ensure("BloomEffect", "Bloom")
	for k, v in p.bloom do bloom[k] = v end
end
```

Example preset table (recipe A, bright cartoony):

```lua
return {
	lighting = {
		ClockTime = 14, Brightness = 2.5,
		Ambient = Color3.fromRGB(70, 70, 80), OutdoorAmbient = Color3.fromRGB(140, 140, 150),
		ColorShift_Top = Color3.fromRGB(255, 245, 230), ColorShift_Bottom = Color3.fromRGB(0, 0, 0),
		EnvironmentDiffuseScale = 0.5, EnvironmentSpecularScale = 0.5,
		ExposureCompensation = 0.2, GlobalShadows = true, ShadowSoftness = 0.3,
	},
	atmosphere = {
		Density = 0.25, Offset = 0.1, Glare = 0, Haze = 0.5,
		Color = Color3.fromRGB(200, 220, 255), Decay = Color3.fromRGB(150, 180, 255),
	},
	grade = { Brightness = 0.03, Contrast = 0.1, Saturation = 0.25, TintColor = Color3.fromRGB(255, 255, 255) },
	bloom = { Intensity = 0.6, Size = 24, Threshold = 1.6 },
}
```

Add a `SunRaysEffect` the same way when the recipe uses sun rays. This module never sets
`LightingStyle` or `PrioritizeLightingQuality`: game scripts cannot set them.

## 6. Applying the two style settings

`LightingStyle` and `PrioritizeLightingQuality` need a separate step:
1. Rojo project file, if the project manages Lighting properties there.
2. Otherwise the Studio connection in Edit context. Check this first: try one write with
   `execute_luau` in Edit context, then read both values back. Record the result through
   `roblox-kit:lessons` so the next session does not repeat the test.
3. If both fail, give the owner the click-by-click step in SKILL.md section 2, then read the values
   back to confirm.
