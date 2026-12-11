# Visual performance budget

Contents: 1. What costs most. 2. Budget table. 3. Targets. 4. How to check. 5. Budget report script.

Many players are on phones. A beautiful scene that drops below 30 FPS on a mid-range phone
is worse than a plainer one that runs smoothly.

## 1. What costs most (verified from the Roblox performance docs, Dec 2026)

- Draw calls: unique meshes or textures that cannot instance, decals, textures and particles
  (which batch poorly), and ParticleEmitter properties changed every frame.
- Shadows: many shadow-casting lights, or many small parts in shadow.
- Transparency overdraw: overlapping semi-transparent surfaces (glass walls, stacked particles,
  foliage cards).
- Density: many objects in one view.
- Triangles: complex meshes, and many meshes set to Precise RenderFidelity.
- Texture memory scales with pixel count: 1024 px costs four times the memory of 512 px.
- Skinned meshes in Models without a Humanoid cause expensive rebuilds when moved.

## 2. Budget table (starting values unless marked verified)

| Area | Rule |
|---|---|
| Shadows | `CastShadow = false` on parts smaller than about 2 studs, on moving or decorative parts, and on parts far from play areas (verified advice). `Light.Shadows` only on hero lights. |
| Lights | At most about 10 shadow-casting lights visible at once. Range at most 30 when possible. Disable distant lights by script. |
| Particles | At most about 500 live particles on screen on mobile. Prefer `Emit(n)` bursts over a high Rate. |
| Transparency | No more than 3 overlapping transparent layers. Opaque materials, with Glass only where needed. |
| Meshes | Reuse MeshIds. Props at most about 2k triangles, hero props at most about 10k. `RenderFidelity = Automatic`. |
| Textures | 512 px or smaller, minor ones 256 px or smaller (verified guidance). Use trim sheets. |
| Parts | Keep the visible instance count moderate. Merge static decoration into meshes. Anchor all static parts. |
| Streaming | `Workspace.StreamingEnabled = true` for any map larger than about one screen. Tune `StreamingMinRadius` (64-128) and `StreamingTargetRadius` (256-512). `ModelStreamingMode = Atomic` for models that must load whole; `Persistent` sparingly (verified). |
| Level of detail | `Model.LevelOfDetail = SLIM` with streaming for distant scenery, and `Workspace.EnableSLIMAvatars` for crowds (verified). |
| Graphics quality | Shadows switch off below quality 4 (verified). The game must still look acceptable and play clearly at quality 1-3. |

Lowering particle Rate on low graphics levels through
`UserSettings().GameSettings.SavedQualityLevel` may not be readable from game scripts: check this
first before building on it.

## 3. Targets

- Phone: hold 30+ FPS (ideally 60) on a mid-range phone. A client memory ceiling of about 1.5 GB is
  commonly quoted but not confirmed; treat it as a rough warning line.
- Desktop: 60 FPS.

## 4. How to check

- Budget report: run the script in section 5 through the Studio connection with `execute_luau` in
  Client context during a playtest. Compare the counts with the table above.
- MicroProfiler: watch the scopes `Prepare and Perform`, `Perform/Scene/computeLightingPerform`,
  `LightGridCPU`, `ShadowMapSystem`, `UpdateView`, `RenderView` (verified names). The opening
  hotkey is commonly given as Ctrl+F6; check this first.
- Render Stats: Shift+F2 in a client (verified), or View > Stats > Render in Studio. A draw-call
  target of about 1500 on mobile is commonly quoted but not confirmed.
- Developer Console (F9) > Memory, split by category (textures, meshes, sounds).
- Studio Device Emulator (Test tab): phone and tablet presets, plus the Studio rendering quality
  level set low to simulate weak devices. Whether the Studio connection can switch the emulator is
  not confirmed; if it cannot and the check matters, give the owner a click-by-click step.

When numbers are over budget, fix the biggest cost first (usually shadow lights, particles or
transparency), then re-run the report.

## 5. Budget report script

```lua
local c = {lights = 0, shadowLights = 0, emitters = 0, transparent = 0, parts = 0}
for _, d in workspace:GetDescendants() do
	if d:IsA("Light") then
		c.lights += 1
		if d.Shadows then c.shadowLights += 1 end
	elseif d:IsA("ParticleEmitter") then
		c.emitters += 1
	elseif d:IsA("BasePart") then
		c.parts += 1
		if d.Transparency > 0 and d.Transparency < 1 then c.transparent += 1 end
	end
end
print(c, "memory MB:", game:GetService("Stats"):GetTotalMemoryUsageMb(),
	"physics FPS:", workspace:GetRealPhysicsFPS())
```

Write the numbers into the review notes you give to `roblox-kit:visual-reviewer`, so it can judge
checklist items 26 and 27.
