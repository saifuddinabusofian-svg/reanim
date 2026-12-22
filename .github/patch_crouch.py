
import sys
from pathlib import Path

p = Path(sys.argv[1] if len(sys.argv) > 1 else "modules/silly_billy.lua")
out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else p
src = p.read_text(encoding="utf-8")

if ">>> SBCrouch >>>" in src:
    print("crouch patch already applied")
    if out_path != p:
        out_path.write_text(src, encoding="utf-8")
    sys.exit(0)

if ">>> SBRun >>>" not in src:
    sys.exit("crouch patch needs patch_run.py first (SBRun block missing)")

changed = []


def swap(name, old, new):
    global src
    n = src.count(old)
    if n != 1:
        sys.exit("crouch anchor %s: expected 1 occurrence, found %d" % (name, n))
    src = src.replace(old, new, 1)
    changed.append(name)


# 1. asset slots + loose match names for crouch, crouch idle, crouch walk
swap("assets crouch",
     '\trun    = "run.anim", -- free run animation (Run button)\n',
     '\trun    = "run.anim", -- free run animation (Run button)\n'
     '\tcrouch = "crouch.anim", -- crouch enter animation (Crouch button)\n'
     '\tcrouchidle = "crouch idle.anim", -- looped while crouched and still\n'
     '\tcrouchwalk = "crouch walk.anim", -- looped while crouched and moving\n')

swap("keys crouch",
     '\trun    = { run = true, running = true, boyrun = true, boyrunning = true,\n'
     '\t\tbfrun = true, boyfriendrun = true, boyfriendrunning = true, reanimatedrun = true },\n'
     '}\n',
     '\trun    = { run = true, running = true, boyrun = true, boyrunning = true,\n'
     '\t\tbfrun = true, boyfriendrun = true, boyfriendrunning = true, reanimatedrun = true },\n'
     '\tcrouch = { crouch = true, crouching = true, boycrouch = true, bfcrouch = true,\n'
     '\t\tboycrouching = true, bfcrouching = true, reanimatedcrouch = true },\n'
     '\tcrouchidle = { crouchidle = true, idlecrouch = true, boycrouchidle = true,\n'
     '\t\tbfcrouchidle = true, reanimatedcrouchidle = true },\n'
     '\tcrouchwalk = { crouchwalk = true, walkcrouch = true, crouchwalking = true,\n'
     '\t\tboycrouchwalk = true, bfcrouchwalk = true, reanimatedcrouchwalk = true },\n'
     '}\n')

swap("files crouch",
     '\trun    = { ASSETS.run, "boy run.anim", "bf run.anim", "boyfriend run.anim", "reanimated run.anim" },\n'
     '}\n',
     '\trun    = { ASSETS.run, "boy run.anim", "bf run.anim", "boyfriend run.anim", "reanimated run.anim" },\n'
     '\tcrouch = { ASSETS.crouch, "boy crouch.anim", "bf crouch.anim", "crouching.anim" },\n'
     '\tcrouchidle = { ASSETS.crouchidle, "boy crouch idle.anim", "bf crouch idle.anim", "idle crouch.anim" },\n'
     '\tcrouchwalk = { ASSETS.crouchwalk, "boy crouch walk.anim", "bf crouch walk.anim", "walk crouch.anim" },\n'
     '}\n')

# 2. SBRun state: forward declare crouch state + speed and make run/crouch exclusive
swap("run state crouch",
     'local RUN_SPEED = 29\n'
     'local runMode = false\n'
     'local runBtn = nil\n'
     'local animRun = nil\n',
     'local RUN_SPEED = 29\n'
     'local CROUCH_SPEED = 8\n'
     'local runMode = false\n'
     'local crouchMode = false\n'
     'local runBtn = nil\n'
     'local crouchBtn = nil\n'
     'local animRun = nil\n'
     'local syncCrouchUI = nil -- set in the SBCrouch block below\n')

swap("run speed crouch",
     '\tif runMode then\n'
     '\t\th.WalkSpeed = RUN_SPEED\n'
     '\t\th.JumpPower = 50\n'
     '\t\th.AutoRotate = true\n'
     '\telseif cfg.allowWalk then\n',
     '\tif crouchMode then\n'
     '\t\th.WalkSpeed = CROUCH_SPEED\n'
     '\t\th.JumpPower = 0\n'
     '\t\th.AutoRotate = true\n'
     '\telseif runMode then\n'
     '\t\th.WalkSpeed = RUN_SPEED\n'
     '\t\th.JumpPower = 50\n'
     '\t\th.AutoRotate = true\n'
     '\telseif cfg.allowWalk then\n')

swap("setRunMode crouch off",
     'local function setRunMode(on)\n'
     '\trunMode = on and true or false\n'
     '\tapplyRunSpeed()\n'
     '\tif not runMode and state == "run" then setState("idle") end\n'
     '\tupdateRunBtn()\n'
     'end\n',
     'local function setRunMode(on)\n'
     '\trunMode = on and true or false\n'
     '\tif runMode then crouchMode = false end\n'
     '\tapplyRunSpeed()\n'
     '\tif not runMode and state == "run" then setState("idle") end\n'
     '\tupdateRunBtn()\n'
     '\tif syncCrouchUI then syncCrouchUI() end\n'
     'end\n')

# 3. SBCrouch block right after SBRun
crouch_block = '''
-- >>> SBCrouch >>>
-- "Crouch" button (on-screen toggle): slow crouch movement at CROUCH_SPEED.
-- Crouch files (optional, loose names): crouch.anim plays on entering the
-- crouch (or loops as the crouch pose if there is no idle/walk file), then
-- crouch idle.anim loops while still and crouch walk.anim loops while moving.
local animCrouch = nil
local animCrouchIdle = nil
local animCrouchWalk = nil
local crouchEnterUntil = 0

local function updateCrouchBtn()
	if not crouchBtn then return end
	if crouchMode then
		crouchBtn.Text                   = "Crouch: ON"
		crouchBtn.BackgroundColor3       = Color3.fromRGB(30, 110, 50)
		crouchBtn.BackgroundTransparency = 0.35
	else
		crouchBtn.Text                   = "Crouch: OFF"
		crouchBtn.BackgroundColor3       = Color3.fromRGB(20, 20, 20)
		crouchBtn.BackgroundTransparency = 0.7
	end
end

local function updateCrouchAnim(figure)
	if botPlay or locked then return end
	local isCrouchState = state == "crouch" or state == "crouchenter"
		or state == "crouchidle" or state == "crouchwalk"
	if not crouchMode then
		if isCrouchState then setState("idle") end
		return
	end
	if not isCrouchState and state ~= "idle" and state ~= "run" then return end
	if state == "crouchenter" and os.clock() < crouchEnterUntil then return end

	local moving = runMoving(figure)
	local target, targetState = nil, nil
	if moving then
		if animCrouchWalk then target, targetState = animCrouchWalk, "crouchwalk"
		elseif animCrouchIdle then target, targetState = animCrouchIdle, "crouchidle"
		elseif animCrouch then target, targetState = animCrouch, "crouch" end
	else
		if animCrouchIdle then target, targetState = animCrouchIdle, "crouchidle"
		elseif animCrouch then target, targetState = animCrouch, "crouch"
		elseif animCrouchWalk then target, targetState = animCrouchWalk, "crouchwalk" end
	end
	if not target then return end
	if targetState ~= state then
		state = targetState
		target.looped = true
		startFresh(target)
		setOnly(target, false)
	end
end

local function setCrouchMode(on)
	crouchMode = on and true or false
	if crouchMode then runMode = false end
	crouchEnterUntil = 0
	applyRunSpeed()
	if crouchMode then
		if animCrouch and (animCrouchIdle or animCrouchWalk) and not locked and not botPlay then
			state = "crouchenter"
			animCrouch.looped = false
			setOnly(animCrouch, true)
			local dur = 0.3
			local okLen, len = pcall(function()
				local tr = animCrouch.track
				return tr and (tr.Time or tr.Duration or tr.time)
			end)
			if okLen and type(len) == "number" and len > 0 then
				dur = math.clamp(len, 0.05, 1.2)
			end
			crouchEnterUntil = os.clock() + dur
		elseif animCrouch and not locked and not botPlay then
			state = "crouch"
			animCrouch.looped = true
			startFresh(animCrouch)
			setOnly(animCrouch, false)
		elseif not locked and not botPlay then
			updateCrouchAnim(_G._SBFigure)
		end
	else
		if state == "crouch" or state == "crouchenter" or state == "crouchidle" or state == "crouchwalk" then
			setState("idle")
		end
	end
	updateRunBtn()
	updateCrouchBtn()
end
syncCrouchUI = function() updateCrouchBtn() end
-- <<< SBCrouch <<<
'''
swap("insert crouch block",
     '-- <<< SBRun <<<\n\n',
     '-- <<< SBRun <<<\n' + crouch_block + '\n')

# 4. m.Init load crouch anims, allAnims, reset state
swap("init load crouch",
     '\tanimRun = findBoxAnim("run")\n'
     '\tif animRun then animRun.looped = true end\n',
     '\tanimRun = findBoxAnim("run")\n'
     '\tif animRun then animRun.looped = true end\n'
     '\tanimCrouch = findBoxAnim("crouch")\n'
     '\tanimCrouchIdle = findBoxAnim("crouchidle")\n'
     '\tanimCrouchWalk = findBoxAnim("crouchwalk")\n'
     '\tif animCrouch then animCrouch.looped = true end\n'
     '\tif animCrouchIdle then animCrouchIdle.looped = true end\n'
     '\tif animCrouchWalk then animCrouchWalk.looped = true end\n')

swap("allAnims crouch",
     '\t\tanimDodge, animDodge2, animRun,\n',
     '\t\tanimDodge, animDodge2, animRun,\n'
     '\t\tanimCrouch, animCrouchIdle, animCrouchWalk,\n')

swap("reset crouch state",
     '\trunMode = false; runBtn = nil\n'
     '\n'
     '\tplayMusic(SONGS[currentSong].file)\n',
     '\trunMode = false; runBtn = nil\n'
     '\tcrouchMode = false; crouchBtn = nil; crouchEnterUntil = 0\n'
     '\n'
     '\tplayMusic(SONGS[currentSong].file)\n')

# 5. GUI crouch button next to Run
crouch_ui = (
    '\t-- ── CROUCH toggle (crouch enter/idle/walk anims + slow crouch move) ──\n'
    '\tlocal CROUCH_W = 110\n'
    '\tlocal CROUCH_H = 30\n'
    '\tlocal crouchButton = Instance.new("TextButton")\n'
    '\tcrouchButton.Size                   = UDim2.new(0, CROUCH_W, 0, CROUCH_H)\n'
    '\tcrouchButton.Position               = UDim2.new(0.5, -MUSIC_W/2 + RUN_W + 8, 1, -(BTN_H + MUSIC_H + 26 + BOT_H + 8 + BOT_H + 8))\n'
    '\tcrouchButton.BackgroundColor3       = Color3.fromRGB(20, 20, 20)\n'
    '\tcrouchButton.BackgroundTransparency = 0.7\n'
    '\tcrouchButton.BorderSizePixel        = 0\n'
    '\tcrouchButton.Text                   = "Crouch: OFF"\n'
    '\tcrouchButton.TextColor3             = Color3.new(1, 1, 1)\n'
    '\tcrouchButton.TextSize               = 13\n'
    '\tcrouchButton.Font                   = Enum.Font.GothamBold\n'
    '\tcrouchButton.TextStrokeTransparency = 0.5\n'
    '\tcrouchButton.AutoButtonColor        = false\n'
    '\tcrouchButton.Parent                 = sg\n'
    '\n'
    '\tlocal crouchStroke = Instance.new("UIStroke")\n'
    '\tcrouchStroke.Color        = Color3.new(1, 1, 1)\n'
    '\tcrouchStroke.Transparency = 0.6\n'
    '\tcrouchStroke.Thickness    = 1\n'
    '\tcrouchStroke.Parent       = crouchButton\n'
    '\n'
    '\tlocal crouchCorner = Instance.new("UICorner")\n'
    '\tcrouchCorner.CornerRadius = UDim.new(0, 6)\n'
    '\tcrouchCorner.Parent       = crouchButton\n'
    '\n'
    '\tcrouchBtn = crouchButton\n'
    '\tupdateCrouchBtn()\n'
    '\n'
    '\tcrouchButton.InputBegan:Connect(function(input)\n'
    '\t\tlocal t = input.UserInputType\n'
    '\t\tif t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then\n'
    '\t\t\tcrouchButton.BackgroundTransparency = 0.4\n'
    '\t\t\tsetCrouchMode(not crouchMode)\n'
    '\t\tend\n'
    '\tend)\n'
    '\tcrouchButton.InputEnded:Connect(function(input)\n'
    '\t\tlocal t = input.UserInputType\n'
    '\t\tif t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then\n'
    '\t\t\tupdateCrouchBtn()\n'
    '\t\tend\n'
    '\tend)\n'
    '\n'
)

swap("crouch button gui",
     '\trunButton.InputEnded:Connect(function(input)\n'
     '\t\tlocal t = input.UserInputType\n'
     '\t\tif t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then\n'
     '\t\t\tupdateRunBtn()\n'
     '\t\tend\n'
     '\tend)\n'
     '\n'
     '\t-- drop-down list',
     '\trunButton.InputEnded:Connect(function(input)\n'
     '\t\tlocal t = input.UserInputType\n'
     '\t\tif t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then\n'
     '\t\t\tupdateRunBtn()\n'
     '\t\tend\n'
     '\tend)\n'
     '\n'
     + crouch_ui +
     '\t-- drop-down list')

# 5b. m.Update re-applies crouch speed as well as run/walk
swap("update crouch speed",
     '\tif runMode or cfg.allowWalk then applyRunSpeed(figure) end\n',
     '\tif runMode or crouchMode or cfg.allowWalk then applyRunSpeed(figure) end\n')

# 6. m.Update run updateCrouchAnim before updateRunAnim
swap("update crouch anim call",
     '\tupdateRunAnim(figure)\n'
     '\n'
     '\t-- bot play: run the current song\'s chart off the music clock\n',
     '\tupdateCrouchAnim(figure)\n'
     '\tupdateRunAnim(figure)\n'
     '\n'
     '\t-- bot play: run the current song\'s chart off the music clock\n')

# 7. m.Destroy resets
swap("destroy crouch state",
     '\tbotBtn = nil; botStatusLabel = nil; botStatusClearAt = 0\n'
     '\trunMode = false; runBtn = nil\n',
     '\tbotBtn = nil; botStatusLabel = nil; botStatusClearAt = 0\n'
     '\trunMode = false; runBtn = nil\n'
     '\tcrouchMode = false; crouchBtn = nil; crouchEnterUntil = 0\n')

swap("destroy animCrouch",
     '\tanimDodge = nil; animDodge2 = nil; animRun = nil\n',
     '\tanimDodge = nil; animDodge2 = nil; animRun = nil\n'
     '\tanimCrouch = nil; animCrouchIdle = nil; animCrouchWalk = nil\n')

out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(src, encoding="utf-8")
print("patched crouch", p, "->", out_path, len(src), "chars;", ", ".join(changed))
