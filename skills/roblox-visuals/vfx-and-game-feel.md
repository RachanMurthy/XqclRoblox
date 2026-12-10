# VFX and game feel

Contents: 1. The feedback rule. 2. Tween recipes. 3. VFX recipes. 4. Camera shake and hit feedback.
5. Sound. 6. Haptics. 7. Juice checklist.

All numbers are starting values. Tune them by playing and by screenshot.

## 1. The feedback rule

Every player action gets at least two kinds of feedback (sound plus visual, or visual plus camera
or haptic), starting within one frame. Nothing important happens without feedback within 100 ms.
This is most of what players mean by a game that "feels good".

Run visual-only motion on the client. The server sets the final state; the client makes it look
nice. That keeps the game responsive and keeps the real game state in one trusted place.

## 2. Tween recipes

```lua
local TweenService = game:GetService("TweenService")
local POP   = TweenInfo.new(0.18, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local SNAP  = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local FLOAT = TweenInfo.new(1.6, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true) -- bobbing pickup
local DOOR  = TweenInfo.new(0.6, Enum.EasingStyle.Quint, Enum.EasingDirection.Out)
```

- Pickups: bob 0.5 studs with FLOAT and spin 90 degrees per second on the client. On collect: POP
  scale to 1.3, fade over 0.15 s, plus a sound and a sparkle burst.
- Doors and platforms ease with DOOR. Never snap or move them linearly.

## 3. VFX recipes

- Hit sparks (ParticleEmitter, burst with `:Emit(12)`): Rate 0, Lifetime 0.2-0.4, Speed 15-25,
  SpreadAngle (180,180), Size NumberSequence 0.4 to 0, LightEmission 1, Drag 5, Texture = a spark
  or star asset.
- Ambient dust: Rate 3-6, Lifetime 6-10, Speed 0.3, Size 0.1-0.2, Transparency 0.6 to 1,
  `LightInfluence` 1.
- Pickup glow: Rate 8, Lifetime 1, Speed 1-2, `LockedToPart = true`, accent colour,
  LightEmission 0.7.
- Beam (laser, tether, path guide): `Width0`/`Width1` 0.3, `FaceCamera = true`, `TextureSpeed` 1-2,
  `LightEmission` 1, `Segments` 10, `CurveSize0`/`CurveSize1` for arcs.
- Trail (sword, dash): Lifetime 0.15-0.3, `MinLength` 0.1, WidthScale 1 to 0, Transparency 0.2 to
  1, LightEmission 0.5.
- Highlight (selection, interactables): `FillTransparency` 0.8, `OutlineTransparency` 0,
  `DepthMode = Occluded`. The engine limits how many Highlights render at once (reported around
  31; check this first). Reuse one Highlight and reparent it instead of creating many.
- Clean up short-lived effects with `Debris:AddItem(fx, lifetime + 0.5)`.
- Prefer `Emit(n)` bursts over a high Rate, and avoid changing ParticleEmitter properties every
  frame. Both matter for phones (visual-budget.md).

## 4. Camera shake and hit feedback

```lua
-- client: decaying noise shake, intensity 0.3 (light hit) to 1.2 (explosion)
local RunService = game:GetService("RunService")
local function shake(intensity, duration)
	local t0, cam = os.clock(), workspace.CurrentCamera
	local conn
	conn = RunService.RenderStepped:Connect(function()
		local t = os.clock() - t0
		if t > duration then conn:Disconnect() return end
		local k = intensity * (1 - t / duration)
		local n = os.clock() * 25
		cam.CFrame *= CFrame.Angles(math.rad(math.noise(n, 0) * k), math.rad(math.noise(0, n) * k), 0)
	end)
end
```

The hit-feedback stack:
- Target flash: Highlight FillColor white for 0.08 s.
- A small knockback.
- A damage number: BillboardGui, POP, then float up 2 studs over 0.6 s.
- A hit sound with pitch randomised 0.9-1.1.
- A 0.15-0.3 shake for the attacker.
- A `HapticEffect` on mobile and gamepad.

Offer a "Reduce camera shake" setting. Turn shake off by default only if the owner wants that.

## 5. Sound

- SoundGroups with starting volumes: Music 0.35, SFX 0.7, UI 0.5, Ambience 0.4. Every Sound sets
  its `SoundGroup`, so one slider can balance a whole category.
- 3D sounds: parent to a part, `RollOffMode = InverseTapered`, `RollOffMinDistance` 10,
  `RollOffMaxDistance` 80-120.
- Randomise `PlaybackSpeed` 0.92-1.08 on repeated SFX so they do not sound robotic.
- Preload key sounds with `ContentProvider:PreloadAsync`.
- Use only audio from the Roblox audio library or assets the owner has rights to. Audio costs
  memory, so load it per area.
- UI: one short click (under 0.1 s) for every button, one positive chime for rewards, one negative
  thud for errors.
- Footsteps can follow `Humanoid.FloorMaterial` so they match the floor.

## 6. Haptics

`HapticService` is deprecated. Use `HapticEffect` (verified Dec 2026):

```lua
local fx = Instance.new("HapticEffect")
fx.Type = Enum.HapticEffectType.GameplayExplosion
fx.Parent = workspace
fx:Play()
```

For custom patterns set `Type = Custom` and call
`fx:SetWaveformKeys({FloatCurveKey.new(0, 0.8), FloatCurveKey.new(80, 0)})` (time in ms, value
0-1). `Stop()` ends a looping effect. Keep haptics short and tied to real events (hits, rewards,
explosions), not constant.

## 7. Juice checklist

Run this on every feature the player touches. Each unchecked item is a candidate fix.

- [ ] Every button: hover, press and release animation plus a click sound.
- [ ] Every reward: a number pop, an icon bounce, a sparkle burst and a chime.
- [ ] Every hit: a flash, a sound, a number, a shake and a haptic.
- [ ] Every pickup bobs and glows, and collecting it is satisfying (scale pop plus fade).
- [ ] Doors and platforms ease (Quint Out), never snap or move linearly.
- [ ] Footstep sounds match the floor material.
- [ ] Ambient life: dust, birds or wind sound, swaying foliage (tween), water movement.
- [ ] Transitions: fade to black over 0.3 s between areas, never hard cuts.
- [ ] A level-up or unlock gets a full-screen moment (light burst, fanfare) of at most 2 s, and the
      player can skip it.
- [ ] Nothing important happens without feedback within 100 ms.
