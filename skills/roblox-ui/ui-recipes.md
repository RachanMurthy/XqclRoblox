# UI recipes

Contents: 1. UITheme tokens. 2. Build helper. 3. Global UIScale. 4. Standard button.
5. Motion table. 6. Input details. 7. UI audit script. 8. Device sizes.

Values are starting values unless marked verified.

## 1. UITheme tokens

| Token | Value |
|---|---|
| radius.sm / md / lg | `UDim.new(0, 6)` / `UDim.new(0, 10)` / `UDim.new(0, 16)` |
| stroke.thin / thick | 1.5 px / 3 px, colour = a darker shade of the fill, `LineJoinMode = Round` |
| pad.sm / md / lg | 6 / 12 / 20 px |
| font.body | `Font.fromName("BuilderSans")` Medium; headings BuilderSans Bold, or a playful display font for simulators (FredokaOne and GothamBold are common picks) |
| text.body / small / h2 / h1 | 18 / 14 / 28 / 40 px at 1080p, before UIScale |
| colour.surface | dark (25,27,35) at 0.1-0.2 BackgroundTransparency, or light (245,245,250) |
| colour.accent | one saturated hue from the Palette module; buy = green, close = red or grey, premium = gold |
| gradient | `UIGradient` Rotation 90, top = base lightened 10%, bottom = base darkened 10% |
| shadow | a 9-slice ImageLabel drop shadow behind panels, or a second offset frame at 0.6 transparency |

Font names are not all confirmed: check each `Font.fromName` name against the Roblox font list
first, and fall back to BuilderSans.

Shape of the module:

```lua
-- ReplicatedStorage/Shared/UITheme.luau
local Palette = require(script.Parent.Palette)
return {
	radius = { sm = UDim.new(0, 6), md = UDim.new(0, 10), lg = UDim.new(0, 16) },
	stroke = { thin = 1.5, thick = 3 },
	pad = { sm = 6, md = 12, lg = 20 },
	text = { small = 14, body = 18, h2 = 28, h1 = 40 },
	font = {
		body = Font.fromName("BuilderSans", Enum.FontWeight.Medium),
		heading = Font.fromName("BuilderSans", Enum.FontWeight.Bold),
	},
	colour = {
		surface = Palette.surface, text = Palette.text, accent = Palette.accent,
		buy = Palette.buy, close = Palette.close, premium = Palette.premium,
	},
}
```

The colour names on the right are whatever the project's `Palette` module defines; add any missing
ones there, not here.

## 2. Build helper

Plain Instances through one small function keep the UI readable in Studio and through the Studio
connection.

```lua
local function make(className, props, children)
	local inst = Instance.new(className)
	for k, v in props or {} do
		if k ~= "Parent" then inst[k] = v end
	end
	for _, child in children or {} do child.Parent = inst end
	if props and props.Parent then inst.Parent = props.Parent end
	return inst
end
```

Setting `Parent` last avoids extra work while properties are applied.

## 3. Global UIScale

One `UIScale` per ScreenGui, sized from the viewport height, when inner sizes are authored at
1080p:

```lua
local cam = workspace.CurrentCamera
local uiScales = {} -- add each ScreenGui's UIScale here
local function rescale(uiScale)
	uiScale.Scale = math.clamp(cam.ViewportSize.Y / 1080, 0.6, 1.25)
end
cam:GetPropertyChangedSignal("ViewportSize"):Connect(function()
	for _, s in uiScales do rescale(s) end
end)
```

Call `rescale` once for each new UIScale too. A size-effect tween goes on a separate `UIScale`
inside the button or panel, not on this global one.

## 4. Standard button

- `UICorner` radius.md (8-12 px).
- `UIStroke` 2-3 px, `ApplyStrokeMode = Border`, colour a darker shade of the fill.
- `UIGradient` top-to-bottom as in the token table.
- `UIPadding` 8-12 px.
- Text from the theme, with `UIStroke` outline if white on a bright fill.
- A child `UIScale` for hover and press motion.
- `Selectable = true` and a visible selection style for gamepad.
- An icon plus a label for primary actions.
- A click sound in the UI SoundGroup.

## 5. Motion table

| Interaction | Duration | Easing |
|---|---|---|
| Hover in/out (scale 1 to 1.05) | 0.12 s | Quad Out |
| Press (scale to 0.94, back to 1) | 0.06 s down, 0.12 s up | Quad Out / Back Out |
| Panel open (scale 0.9 to 1 plus fade) | 0.25 s | Quint Out (or Back Out for a playful style) |
| Panel close | 0.18 s | Quad In |
| Toast slide in / hold / out | 0.3 s / 2.5 s / 0.25 s | Quint Out / none / Quad In |
| Number counter (coins) | 0.4-0.6 s | Quad Out, plus a pop on the icon |

Rules: animate a `UIScale` child, never `Size`. Nothing pops in or out instantly, and no UI tween
runs past 0.5 s apart from the counter. Disable a button during its close tween.

```lua
local TweenService = game:GetService("TweenService")
local HOVER = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local PRESS = TweenInfo.new(0.06, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local RELEASE = TweenInfo.new(0.12, Enum.EasingStyle.Back, Enum.EasingDirection.Out)

local function wireButton(button, scale) -- scale = the button's own child UIScale
	button.MouseEnter:Connect(function() TweenService:Create(scale, HOVER, {Scale = 1.05}):Play() end)
	button.MouseLeave:Connect(function() TweenService:Create(scale, HOVER, {Scale = 1}):Play() end)
	button.MouseButton1Down:Connect(function() TweenService:Create(scale, PRESS, {Scale = 0.94}):Play() end)
	button.MouseButton1Up:Connect(function() TweenService:Create(scale, RELEASE, {Scale = 1}):Play() end)
end
```

Also show the hover look on gamepad selection (`SelectionGained` / `SelectionLost`), since there
is no mouse on console.

## 6. Input details

- Touch detection: `UserInputService.TouchEnabled`, and `GuiService.TouchControlsEnabled` for
  whether the default touch controls show.
- Touch layout: the default thumbstick sits bottom left and the jump button bottom right. Main
  actions go above the jump button. Touch targets at least 44x44 px at the smallest UIScale (common
  guideline).
- Gamepad: `Selectable = true` on every button, a selection style through `SelectionImageObject` or
  a UIStroke highlight, `NextSelectionUp/Down/Left/Right` where the automatic order is wrong, and
  `GuiService.SelectedObject` set to the first button when a menu opens. Every button must be
  reachable.
- Console TV-safe area: keep content inside roughly the inner 90%; this figure is not confirmed,
  check this first.
- Keyboard hints: show only when `UserInputService.KeyboardEnabled` and the last input was
  keyboard; switch hints between key, button and touch on `UserInputService.LastInputTypeChanged`.
- Shared actions: `ContextActionService:BindAction(name, handler, true, keys...)` creates a touch
  button as well.

## 7. UI audit script

Run during a playtest through the Studio connection with `execute_luau` in Client context.

```lua
local player = game:GetService("Players").LocalPlayer
local vp = workspace.CurrentCamera.ViewportSize
local issues = {}
for _, gui in player.PlayerGui:GetChildren() do
	if gui:IsA("ScreenGui") then
		if not gui:FindFirstChildWhichIsA("UIScale", true) then
			table.insert(issues, gui.Name .. ": no UIScale")
		end
		local gp, gs = gui.AbsolutePosition, gui.AbsoluteSize -- the safe area for this ScreenGui
		for _, d in gui:GetDescendants() do
			if d:IsA("GuiObject") and d.Visible then
				local p, s = d.AbsolutePosition, d.AbsoluteSize
				if d:IsA("GuiButton") and (p.X < gp.X or p.Y < gp.Y or p.X + s.X > gp.X + gs.X or p.Y + s.Y > gp.Y + gs.Y) then
					table.insert(issues, d:GetFullName() .. ": button outside safe area")
				end
				if d:IsA("GuiButton") and (s.X < 44 or s.Y < 44) then
					table.insert(issues, d:GetFullName() .. ": touch target under 44 px")
				end
				if (d:IsA("TextLabel") or d:IsA("TextButton")) and d.Text ~= "" and d.TextBounds.Y > 0 and d.TextBounds.Y < 14 then
					table.insert(issues, d:GetFullName() .. ": text under 14 px")
				end
				if d.Parent == gui and d.Size.X.Scale == 0 and d.Size.Y.Scale == 0 then
					table.insert(issues, d:GetFullName() .. ": top-level frame sized in Offset only")
				end
			end
		end
	end
end
print("viewport", vp, #issues, "issues")
for _, line in issues do print(line) end
```

`TextBounds` is a rough measure of rendered text height; treat borderline results as worth a look,
not as certain failures.

## 8. Device sizes

Test at 1920x1080, 1280x720, phone landscape 844x390 and tablet 1024x768, plus an ultrawide if the
game targets PC. Use the Studio Device Emulator (Test tab). Whether the Studio connection can
switch emulator devices is not confirmed; check this first. If it cannot, run the audit script at
the current size, reason about the others with the Scale and UIScale rules, and at a milestone ask
the owner for one phone screenshot in plain words.
