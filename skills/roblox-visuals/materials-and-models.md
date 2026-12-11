# Materials, models and world building

Contents: 1. Art direction rules. 2. Materials. 3. Parts, MeshParts, unions. 4. Terrain.
5. Escaping the default baseplate look. 6. What you can make and what needs assets.
7. Creator Store safety procedure.

Numbers are starting values unless marked otherwise.

## 1. Art direction rules

- Palette module: one `Palette` ModuleScript with 1 neutral family (3 tones), 2 primary colours and
  1 accent for anything interactive. Keep saturation consistent within the game's style. Code never
  contains raw `Color3` literals outside this module, so a palette change is one edit.
- Scale: a character is about 5 studs tall (R15). Doors 7-8 by 4 studs, ceilings 12-16 studs,
  roads 20-30 studs wide. Interactive objects should read at 30 studs away.
- Silhouette: important objects (shop, spawn, objective) get a unique shape and a light or accent
  colour so they are recognisable at a glance.
- Detail density: keep big calm areas and put detail clusters only near points of interest. Detail
  everywhere looks noisy and costs performance.

## 2. Materials

- Every part gets a palette colour and a deliberate Material. Grey SmoothPlastic is the default
  look the player has seen a thousand times.
- One material style for the whole game: flat (SmoothPlastic, Plastic) or textured. A realistic
  brick wall next to a flat cartoon tree reads as a mistake.
- `MaterialVariant` objects work only as descendants of `MaterialService`. Apply one per part with
  `BasePart.MaterialVariant = "Name"`, or game-wide by setting the matching slot on
  `MaterialService` (for example `GrassName`). The variant's `BaseMaterial` must match the slot. If
  the name is not found, the part falls back to the built-in material.
- MaterialVariant maps: `ColorMap`, `NormalMap`, `MetalnessMap`, `RoughnessMap`, plus
  `StudsPerTile` (default 10; larger means bigger and less repetition) and `Pattern` (`Regular` or
  `Organic`; Organic hides tiling, use it for natural surfaces).
- `SurfaceAppearance` (a child of a MeshPart) gives per-mesh PBR maps. Its `Color` property tints
  one texture into many variants, which saves memory.
- You can generate a tileable MaterialVariant with `generate_material` through the Studio connection
  (prompt example: "mossy cobblestone, stylised").

## 3. Parts, MeshParts, unions

- Parts: fine for blockouts and simple architecture. Bevel corners with small wedges, or use
  MeshParts, to avoid the box look.
- MeshParts: the main tool for props. Reuse the same MeshId (upload once, duplicate) so the engine
  can instance it. Set `RenderFidelity = Automatic` (or `Performance`). For small props set
  `CollisionFidelity = Box`.
- Unions (CSG): avoid for repeated props. They are reported to be heavier, instance poorly and often
  have wrong collision. Convert important unions to meshes.
- Mesh triangle budget: props at most about 2k triangles, hero props at most about 10k. Generated
  meshes default to a 10k budget; ask for hundreds to 1k for simple props.

## 4. Terrain

- Use Terrain for ground, water and hills. `Terrain:FillBlock`, `FillBall`, `FillRegion` and
  `FillWedge` can be scripted.
- Mix 2-3 materials (Grass, Ground, Rock) with noise-based placement so the ground does not look
  like one flat sheet.
- Water: `Terrain.WaterColor`, `WaterTransparency` (0.3-0.6), `WaterWaveSize` (0.15).

## 5. Escaping the default baseplate look

Do all of these for any playable area:
1. Delete the Baseplate.
2. Add Terrain or a styled floor.
3. Apply the `LightingPreset` with Atmosphere and Sky (lighting-recipes.md).
4. Give every part a palette colour and deliberate material.
5. Add props at walkway edges.
6. Never leave a 50-stud empty flat area near spawn. Players should face something interesting when
   they spawn.

Numeric check for leftovers (run through the Studio connection):

```lua
local grey = Color3.fromRGB(163, 162, 165)
local found = {}
for _, d in workspace:GetDescendants() do
	if d:IsA("BasePart") and d.Color == grey and d.Material == Enum.Material.Plastic then
		table.insert(found, d:GetFullName())
	end
end
local L = game:GetService("Lighting")
print(#found, "default grey parts", found)
print("Atmosphere:", L:FindFirstChildOfClass("Atmosphere") ~= nil, "Sky:", L:FindFirstChildOfClass("Sky") ~= nil)
print("Baseplate left:", workspace:FindFirstChild("Baseplate") ~= nil)
```

## 6. What you can make and what needs assets

You can script: terrain (noise heightmaps, rivers, paths), buildings and modular kits from Parts,
fences, roads, scattering of trees and rocks from a few template meshes, lighting, UI, particles,
beams, trails, tweens, colour palettes and material assignment.

You can generate through the Studio connection (Roblox AI tools; verified Dec 2026, re-check the
Studio MCP docs page for the current tool list):
- `generate_mesh` for meshes.
- `generate_material` for MaterialVariants.
- `generate_procedural_model` plus `wait_job_finished` for primitive-based models.
- `generate_animation` and `generate_avatar`.
- `search_asset` and `insert_asset` for Creator Store assets (always run section 7 after).
- `upload_image` and `store_image` to upload images the owner provides. Generating images happens
  outside Roblox.

Runtime generation inside a live game: `GenerationService:GenerateModelAsync` (beta since Feb 2026).
It is server-initiated, `GenerateMeshAsync` is deprecated, and it needs the Editable Mesh and Image
APIs enabled in Game Settings > Security. Treat beta features as check-this-first and tell the owner
in one line if a feature depends on one.

Needs existing assets or a human: skyboxes, quality character art, music, distinctive hero models,
logo and icon art. Say so plainly and offer the best existing asset or a placeholder.

## 7. Creator Store safety procedure (every insert)

Third-party models are untrusted code. Malicious scripts in free models are a known, documented
risk (backdoors through `require`, hidden whitespace, obfuscation).

1. Prefer assets from verified or well-rated creators. Popularity does not guarantee safety.
2. After `insert_asset`, scan every script in the model (Edit context through the Studio
   connection, where `Source` is readable):

```lua
local suspicious = {"require%s*%(%s*%d", "loadstring", "getfenv", "setfenv",
	"MarketplaceService", "TeleportService", "HttpService", "\\%d%d%d"}
for _, d in model:GetDescendants() do
	if d:IsA("LuaSourceContainer") then
		local src = d.Source
		local flagged = #src > 0 and (src:find(string.rep(" ", 80)) ~= nil)
		for _, pat in suspicious do
			if src:find(pat) then flagged = true end
		end
		print(d:GetFullName(), flagged and "FLAG" or "ok", #src)
	end
end
```

3. Default policy: delete every script in decorative models. Keep scripts only in models whose
   function you need, and only after reading them in full.
4. Sandbox kept models: `Workspace.SandboxedInstance = Experimental` (beta), set the model's
   `Sandboxed = true`, and grant minimal `Capabilities`. Never grant Network, DataStore,
   AssetRequire, CapabilityControl or LoadString.
5. Also look for hidden extras and remove them: unexpected `Fire` or `Smoke`, scripts inside
   `Workspace.Camera`, objects named like system services, and huge invisible parts.
6. Note the asset ID and what you removed in `docs/game/changelog.md` through `roblox-kit:remember`.
