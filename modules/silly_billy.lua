-- SillyBillyMoveset.lua (boy / reanimated chance version)

local modules = {}

table.insert(modules, function()
local m = {}

m.ModuleType   = "MOVESET"
m.Name         = "bf from Fnf"
m.Description  = "bf is cool \u{1F60E}"
m.InternalName = "boy Fnf"

-- ── ASSET NAMES ──────────────────────────────────────────────────────────
-- swap these strings once the new animation files are in
local ASSETS = {
	idle  = "boy idle.anim",
	right = "boy right.anim",
	left  = "boy left.anim",
	up    = "boy up.anim",
	down  = "boy down.anim",
	dodge = "dodge.anim", -- Bot Play dodge anim
	dodge2 = "dodge_2.anim", -- Bot Play second dodge anim (50% pick)
	run    = "run.anim", -- free run animation (Run button)
	crouch = "crouch.anim", -- crouch enter animation (Crouch button)
	crouchidle = "crouch idle.anim", -- looped while crouched and still
	crouchwalk = "crouch walk.anim", -- looped while crouched and moving
	attack = "attack.anim", -- Bot Play attack anim (punch notes)
	parry = "parry.anim", -- Bot Play parry anim (5-key centre lane ParryNote; falls back to attack.anim)
	boxattack = "box attack.anim", -- Bot Play attack anim while a box song is on
	block = "box block.anim", -- Bot Play opponent block anims (box songs)
	box = {
		idle  = "idle box.anim",
		up    = "box UP.anim",
		down  = "box Down.anim",
		left  = "box Left.anim",
		right = "box Right.anim",
	},

	-- the 4 reanimated variants, one per direction
	reanimated = {
		right = "reanimated right.anim",
		left  = "reanimated left.anim",
		up    = "reanimated up.anim",
		down  = "reanimated down.anim",
	},
}

-- dodge anim files: first one found in Anims/ wins per slot
local DODGE_ANIMS = { ASSETS.dodge, "boy dodge.anim" }
local DODGE_ANIMS_2 = { ASSETS.dodge2, "boy dodge 2.anim" }

-- attack + box anims: files are matched loosely in Anims/ - case, spaces
-- and underscores do not matter ("box UP.anim", "box_up.anim" and
-- "boxup.anim" all hit the same slot)
-- >>> SBBox >>>
local BOX_ANIM_KEYS = {
	attack = { attack = true, boyattack = true },
	parry = { parry = true, boyparry = true, bfparry = true, parrynote = true, boyparrynote = true },
	boxattack = { boxattack = true },
	block  = { block = true, boxblock = true, boyboxblock = true },
	block1 = { block1 = true, boxblock1 = true },
	block2 = { block2 = true, boxblock2 = true },
	block3 = { block3 = true, boxblock3 = true },
	idle   = { idlebox = true, boxidle = true },
	up     = { boxup = true },
	down   = { boxdown = true },
	left   = { boxleft = true },
	right  = { boxright = true },
	run    = { run = true, running = true, boyrun = true, boyrunning = true,
		bfrun = true, boyfriendrun = true, boyfriendrunning = true, reanimatedrun = true },
	crouch = { crouch = true, crouching = true, boycrouch = true, bfcrouch = true,
		boycrouching = true, bfcrouching = true, reanimatedcrouch = true },
	crouchidle = { crouchidle = true, idlecrouch = true, boycrouchidle = true,
		bfcrouchidle = true, reanimatedcrouchidle = true },
	crouchwalk = { crouchwalk = true, walkcrouch = true, crouchwalking = true,
		boycrouchwalk = true, bfcrouchwalk = true, reanimatedcrouchwalk = true },
	freewalk = { walk = true, walking = true, boywalk = true, bfwalk = true,
		boywalking = true, bfwalking = true, boyfriendwalk = true, reanimatedwalk = true },
	freeidle = { idle = true },
	freeidlealt = { idlealt = true, altidle = true, boyidlealt = true, bfidlealt = true,
		boyaltidle = true, bfaltidle = true },
}
local BOX_ANIM_FILES = {
	attack = { ASSETS.attack, "boy attack.anim" },
	parry = { ASSETS.parry, "boy parry.anim", "bf parry.anim", "parrynote.anim" },
	boxattack = { ASSETS.boxattack, "boy box attack.anim" },
	block  = { ASSETS.block, "boy box block.anim", "block.anim" },
	block1 = { "box block 1.anim", "block 1.anim" },
	block2 = { "box block 2.anim", "block 2.anim" },
	block3 = { "box block 3.anim", "block 3.anim" },
	idle   = { ASSETS.box.idle, "box idle.anim" },
	up     = { ASSETS.box.up },
	down   = { ASSETS.box.down },
	left   = { ASSETS.box.left },
	right  = { ASSETS.box.right },
	run    = { ASSETS.run, "boy run.anim", "bf run.anim", "boyfriend run.anim", "reanimated run.anim" },
	crouch = { ASSETS.crouch, "boy crouch.anim", "bf crouch.anim", "crouching.anim" },
	crouchidle = { ASSETS.crouchidle, "boy crouch idle.anim", "bf crouch idle.anim", "idle crouch.anim" },
	crouchwalk = { ASSETS.crouchwalk, "boy crouch walk.anim", "bf crouch walk.anim", "walk crouch.anim" },
	freewalk = { "walk.anim", "boy walk.anim", "bf walk.anim", "walking.anim" },
	freeidle = { "idle.anim" },
	freeidlealt = { "idle alt.anim", "idle-alt.anim", "idle_alt.anim", "alt idle.anim",
		"boy idle alt.anim", "bf idle alt.anim" },
}
-- songs whose directional + idle anims come from the box set instead of
-- the boy / reanimated anims (chart names, lowercase, no .json)
local BOX_SONGS = {
	["im-boxing-match-man"] = true,
	["im-ballin-bro"] = true,
	["sporting-hard-reanim"] = true,
	["immortal-voiid"] = true,
	["king hit-voiid"] = true,
}
-- <<< SBBox <<<

-- song drop-down: display name -> file name + FNF chart json (file names stay out of the GUI)
local SONGS = {
	{ label = "huggy Wu Ugg's song", file = "huggy music.mp3",         chart = "huggy_music.json" },
	{ label = "Fpe song",            file = "mathismath.mp3",          chart = "mathismath.json" },
	{ label = "ballin",              file = "Im-ballin-bro.mp3",       chart = "im-ballin-bro.json" },
	{ label = "boxing match",        file = "Im-boxing-match-man.mp3", chart = "im-boxing-match-man.json" },
	{ label = "obliterated", file = "obliterated.mp3", chart = "obliterated-chart-erect.json" },
	{ label = "ruckus", file = "ruckus.mp3", chart = "ruckus-hard.json" },
	{ label = "sporting", file = "sporting.mp3", chart = "sporting-hard.json" },
	{ label = "target practice", file = "target-practice.mp3", chart = "target-practice-hard.json" },
	{ label = "glitcher", file = "glitcher.mp3", chart = "glitcher-hard.json" },
	{ label = "sporting reanim", file = "sporting reanim.mp3", chart = "sporting-hard-reanim.json" },
	{ label = "bad time", file = "bad-time.mp3", chart = "bad-time-chart.json" },
	{ label = "burning in hell", file = "burning-in-hell.mp3", chart = "burning-in-hell-chart.json" },
	{ label = "devil's gambit", file = "devils-gambit.mp3", chart = "devils-gambit-chart.json" },
	{ label = "knockout", file = "knockout.mp3", chart = "knockout-chart.json" },
	{ label = "nightmare run", file = "nightmare-run.mp3", chart = "nightmare-run-chart.json" },
	{ label = "immortal", file = "immortal.mp3", chart = "Immortal-Voiid.json" },
	{ label = "king hit", file = "king hit.mp3", chart = "King Hit-Voiid.json" },
}
local currentSong = 1

-- either/or roll on every direction press: 0 = always boy, 1 = always reanimated
local CHANCE_REANIMATED = 0.4

-- hold a direction this long to lock the rolled anim and loop it until release
local LONG_PRESS_TIME = 0.35

-- FNF chart note data (0-3) -> moveset direction
local NOTE_DIRS = { "left", "down", "up", "right" }

-- Charts are in m.Assets: reanim.lua downloads .json charts from this repo's
-- content/ folder into UhhhhhhReanim/Content/Anims/ (AnimLib.Chart.Find), and
-- a missing .json no longer blocks AssetEnsure.
m.Assets = {
	ASSETS.idle, ASSETS.right, ASSETS.left, ASSETS.up, ASSETS.down,
	ASSETS.reanimated.right, ASSETS.reanimated.left,
	ASSETS.reanimated.up, ASSETS.reanimated.down,
}
for _, s in ipairs(SONGS) do
	table.insert(m.Assets, s.file)
	if s.chart then table.insert(m.Assets, s.chart) end
end

-- >>> SBWalk >>>
-- settings (saved): "Allow walking" keeps the humanoid's normal movement
-- while the moveset is active (same switch as the Boyfriend module)
local cfg = { allowWalk = false }

local function applyWalkLock(figure)
	figure = figure or _G._SBFigure
	local h = figure and figure:FindFirstChildOfClass("Humanoid")
	if not h then return end
	if cfg.allowWalk then
		h.WalkSpeed = 16
		h.JumpPower = 50
		h.AutoRotate = true
	else
		h.WalkSpeed = 0
		h.JumpPower = 0
		h.AutoRotate = false
	end
end
-- <<< SBWalk <<<

m.Config = function(parent)
	Util_CreateText(parent, "bf from Fnf", 20, Enum.TextXAlignment.Center)
	Util_CreateSeparator(parent)
	Util_CreateText(parent,
		"Teclas:\n  Right = D\n  Up = W\n  Down = S\n  Left = A"
			.. "\n  Reanimated chance = " .. math.floor(CHANCE_REANIMATED * 100) .. "%"
			.. "\n  Long press = loops anim"
			.. "\n  Dodge (Bot Play) = dodge.anim / dodge_2.anim (50/50)"
			.. "\n  Bot Play = plays the song's .json chart"
			.. "\n  Charts go in UhhhhhhReanim/Content/Anims/",
		14, Enum.TextXAlignment.Left)
	local sw = Util_CreateSwitch(parent, "Allow walking", cfg.allowWalk)
	if sw and sw.Changed then
		sw.Changed:Connect(function(v)
			cfg.allowWalk = v
			applyWalkLock()
		end)
	end
end
m.SaveConfig = function() return { allowWalk = cfg.allowWalk } end
m.LoadConfig  = function(save)
	if type(save) == "table" and type(save.allowWalk) == "boolean" then cfg.allowWalk = save.allowWalk end
end

-- ── SERVICES ─────────────────────────────────────────────────────────────
local Players              = game:GetService("Players")
local ContextActionService = game:GetService("ContextActionService")

-- ── ANIMS ────────────────────────────────────────────────────────────────
local animIdle, animRight, animLeft, animUp, animDown
local animDodge = nil
local animDodge2 = nil
local animAttack = nil
local animParry = nil
local animBoxAttack = nil
local animBlock = {}
local animBox = { idle = nil, up = nil, down = nil, left = nil, right = nil }
local animReanim = {}

-- ── SOUNDS ───────────────────────────────────────────────────────────────
local bgMusic = nil

-- ── STATE ────────────────────────────────────────────────────────────────
local allAnims  = {}
local animStart = {}
local state     = "none"
local destroyed = false

local idleTimer   = 0
local IDLE_DELAY  = 1.0
local waitingIdle = false

-- long-press lock: the roll happens once at press, then sticks while held
local pressDir, pressTime, pressAnim = nil, 0, nil
local heldDir    = nil
local locked     = false
local lockedAnim = nil
local lockedPrio = 0 -- priority of the anim holding the lock (0 = none)

-- bot play: auto-plays the current song's FNF chart (chart only runs while this is on)
local botPlay      = false
local botLanes     = 4
local botNotes     = nil
local botIndex     = 1
local botHoldUntil = nil
local botLastMs    = 0
local botBtn       = nil
local botStatusLabel   = nil
local botStatusClearAt = 0

-- dodge (Bot Play only): times come from dodge notes/events in the chart, or
-- from DODGE_SCHEDULES for songs whose dodge lives in the song script
local botDodges     = nil
local botDodgeIndex = 1
local dodgeHoldMs   = 400
local dodgeHoldMs2  = 400
local botBlocks     = nil
local botBlockIndex = 1

-- ── GUI ──────────────────────────────────────────────────────────────────
local guiRef = nil

-- ── HELPERS ──────────────────────────────────────────────────────────────
local function startFresh(anim)
	animStart[anim] = os.clock()
	anim.weight     = 1
end

local function setOnly(anim, oneShot)
	for _, a in ipairs(allAnims) do a.weight = 0 end
	if anim then
		if oneShot then startFresh(anim) else anim.weight = 1 end
	end
end

-- the box set is used only while one of the BOX_SONGS is selected
local function boxSongActive()
	local song = SONGS[currentSong]
	if not song then return false end
	local key = tostring(song.chart or ""):lower():gsub("%.json$", "")
	return BOX_SONGS[key] == true
end

local function normalAnim(dir)
	if boxSongActive() then
		local b = animBox[dir]
		if b then return b end
	end
	if dir == "right" then return animRight
	elseif dir == "left"  then return animLeft
	elseif dir == "up"    then return animUp
	elseif dir == "down"  then return animDown
	end
	return nil
end

-- FNF-style either/or: roll against CHANCE_REANIMATED, fall back to boy
-- (box songs use the box set directly - there is no reanimated box anim)
local function pickAnim(dir)
	if boxSongActive() then
		local b = animBox[dir]
		if b then return b end
	end
	local variant = animReanim[dir]
	if variant and CHANCE_REANIMATED > 0 and math.random() < CHANCE_REANIMATED then
		return variant
	end
	return normalAnim(dir)
end

local function forcePlay(anim, oneShot)
	setOnly(anim, oneShot)
	waitingIdle = true
	idleTimer   = 0
end

local function setState(newState)
	if locked then return end
	if newState == "idle" then
		state = "idle"
		-- >>> SBBoxIdle >>>
		-- idle anims have to loop and restart from their first frame: idle box
		-- loads as a one-shot (looped = false), so with the load-time clock
		-- saved in m.Init Animator:Step saw t past the last keyframe and
		-- froze on the final pose instead of playing the idle
		local idleAnim = animIdle
		if boxSongActive() and animBox.idle then idleAnim = animBox.idle end
		if idleAnim then
			idleAnim.looped = true
			startFresh(idleAnim)
		end
		setOnly(idleAnim, false)
		-- <<< SBBoxIdle <<<
		waitingIdle = false
		idleTimer   = 0
	elseif newState == "right" or newState == "left"
		or newState == "up" or newState == "down" then
		state      = newState
		local anim = pickAnim(newState)
		pressDir   = newState
		pressTime  = os.clock()
		pressAnim  = anim
		heldDir    = newState
		forcePlay(anim, true)
	end
end

local function releaseDir(dir)
	if botPlay then return end
	if heldDir ~= dir then return end
	heldDir = nil
	if locked then
		locked = false
		if lockedAnim then lockedAnim.looped = false end
		lockedAnim = nil
		pressAnim  = nil
		pressDir   = nil
		setState("idle")
	end
end

-- >>> SBRun >>>
-- "Run" button (on-screen toggle): free run at RUN_SPEED with the run anim
-- looped while the humanoid is moving; off falls back to Allow walking (16)
-- or the normal lock (0). The run anim is optional and matched loosely.
local RUN_SPEED = 29
local CROUCH_SPEED = 8
local runMode = false
local crouchMode = false
local runBtn = nil
local crouchBtn = nil
local animRun = nil
local syncCrouchUI = nil -- set in the SBCrouch block below

local function runMoving(figure)
	local h = figure and figure:FindFirstChildOfClass("Humanoid")
	if not h then return false end
	local md = h.MoveDirection
	return md ~= nil and md.Magnitude ~= nil and md.Magnitude > 0.05
end

local function applyRunSpeed(figure)
	figure = figure or _G._SBFigure
	local h = figure and figure:FindFirstChildOfClass("Humanoid")
	if not h then return end
	if crouchMode then
		h.WalkSpeed = CROUCH_SPEED
		h.JumpPower = 0
		h.AutoRotate = true
	elseif runMode then
		h.WalkSpeed = RUN_SPEED
		h.JumpPower = 50
		h.AutoRotate = true
	elseif cfg.allowWalk then
		h.WalkSpeed = 16
		h.JumpPower = 50
		h.AutoRotate = true
	else
		h.WalkSpeed = 0
		h.JumpPower = 0
		h.AutoRotate = false
	end
end

local function updateRunBtn()
	if not runBtn then return end
	if runMode then
		runBtn.Text                   = "Run: ON"
		runBtn.BackgroundColor3       = Color3.fromRGB(30, 110, 50)
		runBtn.BackgroundTransparency = 0.35
	else
		runBtn.Text                   = "Run: OFF"
		runBtn.BackgroundColor3       = Color3.fromRGB(20, 20, 20)
		runBtn.BackgroundTransparency = 0.7
	end
end

local function setRunMode(on)
	runMode = on and true or false
	if runMode then crouchMode = false end
	applyRunSpeed()
	if not runMode and state == "run" then setState("idle") end
	updateRunBtn()
	if syncCrouchUI then syncCrouchUI() end
end

local function updateRunAnim(figure)
	if botPlay or locked or not animRun then return end
	if state ~= "idle" and state ~= "run" then return end
	if runMode and runMoving(figure) then
		if state ~= "run" then
			state = "run"
			animRun.looped = true
			startFresh(animRun)
			setOnly(animRun, false)
		end
	elseif state == "run" then
		setState("idle")
	end
end
-- <<< SBRun <<<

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

-- >>> SBFreeWalk >>>
-- "Allow walking" (free walk): while the switch is on and Bot Play / Run /
-- Crouch are not driving, the FNF moveset anims stop and the free-walk set
-- plays instead: walk.anim loops while the humanoid is moving, idle.anim
-- loops while standing still, and idle alt.anim is the alternate idle
-- (50% roll when the idle starts). Files are optional, matched loosely in
-- UhhhhhhReanim/Content/Anims/; a missing one only falls back.
local FREE_IDLE_ALT_CHANCE = 0.5
local animFreeWalk = nil
local animFreeIdle = nil
local animFreeIdleAlt = nil
local freeState = "none" -- none | walk | idle | idlealt
local freeAnim = nil

local function updateFreeWalkAnim(figure)
	if botPlay or locked then return end
	if not cfg.allowWalk or crouchMode or runMode then
		if freeState ~= "none" then
			freeState = "none"
			freeAnim = nil
			if state == "idle" then setState("idle") end
		end
		return
	end
	local moving = runMoving(figure)
	local wantState, wantAnim = nil, nil
	if moving then
		if animFreeWalk then
			wantState, wantAnim = "walk", animFreeWalk
		elseif animFreeIdle then
			wantState, wantAnim = "idle", animFreeIdle
		elseif animFreeIdleAlt then
			wantState, wantAnim = "idlealt", animFreeIdleAlt
		end
	elseif freeState == "idle" and animFreeIdle then
		wantState, wantAnim = "idle", animFreeIdle
	elseif freeState == "idlealt" and animFreeIdleAlt then
		wantState, wantAnim = "idlealt", animFreeIdleAlt
	elseif animFreeIdleAlt and (not animFreeIdle or math.random() < FREE_IDLE_ALT_CHANCE) then
		wantState, wantAnim = "idlealt", animFreeIdleAlt
	elseif animFreeIdle then
		wantState, wantAnim = "idle", animFreeIdle
	elseif animFreeIdleAlt then
		wantState, wantAnim = "idlealt", animFreeIdleAlt
	end
	if not wantAnim then
		if freeState ~= "none" then
			freeState = "none"
			freeAnim = nil
			setState("idle")
		end
		return
	end
	if freeAnim ~= wantAnim or freeState ~= wantState then
		freeState = wantState
		freeAnim = wantAnim
		wantAnim.looped = true
		startFresh(wantAnim)
	end
	setOnly(wantAnim, false)
end
-- <<< SBFreeWalk <<<

-- ── CHART (FNF .json) ────────────────────────────────────
-- Parsing is built into reanim.lua (AnimLib.Chart): Psych flat charts
-- (notes.normal: {t, d, l, k}) and legacy section charts. Charts are listed
-- in m.Assets, so reanim.lua downloads them into UhhhhhhReanim/Content/Anims/.
local function loadChart(song)
	if not song then return nil, "no song selected" end
	if not (AnimLib and AnimLib.Chart) then
		return nil, "reanim.lua has no AnimLib.Chart - load the updated reanim.lua"
	end
	local names, seen = {}, {}
	local function addName(n)
		if type(n) ~= "string" or n == "" then return end
		local key = n:lower()
		if seen[key] then return end
		seen[key] = true
		table.insert(names, n)
	end
	addName(song.chart)
	local fileBase = tostring(song.file or ""):gsub("%.[%w]+$", "")
	for _, b in ipairs({fileBase, song.label}) do
		if type(b) == "string" and b ~= "" then
			addName(b .. ".json")
			addName((b:gsub(" ", "_")) .. ".json")
		end
	end
	local lastErr = nil
	for _, name in ipairs(names) do
		local chart, info = AnimLib.Chart.Find(name)
		if chart then return chart.notes, info, chart.events, chart.marks, chart.opps end
		lastErr = info
	end
	return nil, lastErr or "chart not found"
end

-- ── MUSIC ─────────────────────────────────────────────────
-- ── DODGE (Bot Play only) ─────────────────────────────────────
-- Songs whose dodge mechanic lives in the song script instead of a chart
-- field: chart name (lowercase, no .json) -> dodge times in ms.
-- ballin: the 15 SPACE dodge steps from the original Ballin song script
-- (steps 200..3626), converted to ms with the song's BPM changes
-- (150 -> 300 -> 160 -> 300 bpm).
-- >>> SBDodge >>>
local DODGE_CHANCE = 0.5 -- chance a dodge plays dodge_2.anim instead of dodge.anim
local DODGE_SCHEDULES = {
	["im-ballin-bro"] = {
		20000, 20600, 21200, 22100, 27800, 28500, 79300, 85600,
		187625, 191281.25, 192312.5, 200656.25, 221000, 236843.75, 251937.5,
	},
}

local function chartDodgeKey(song)
	return (tostring((song and song.chart) or ""):lower():gsub("%.json$", ""))
end

-- dodge cues: a note/event whose kind contains "dodge", or an opponent-side
-- typed note: the ballin chart puts its dodge cues on the opponent side (d 4-7)
-- with kind "left" / "right". plain "normal" opponent kinds are ignored.
local function hasDodgeWord(k)
	return tostring(k or ""):lower():find("dodge", 1, true) ~= nil
end

local function markIsDodge(k)
	local s = tostring(k or ""):lower()
	if s == "" or s == "normal" then return false end
	return s == "left" or s == "right" or s:find("dodge", 1, true) ~= nil
end

-- QT: Rewired sawblade attack (chart event "sawKB"): the dodge lands when the
-- saw hits - 2 beats after the event; num_sawblades 2 strikes twice (2 and 3
-- beats), 3 twice more (4 and 5 beats). Beat lengths come from the chart's
-- metadata: obliterated is 152 bpm, then 160 bpm from 131052.63 ms.
local SAW_BPM_CHANGES = {
	["obliterated-chart-erect"] = { { 0, 152 }, { 131052.63, 160 } },
}

local function sawIsDodge(k)
	return tostring(k or ""):lower() == "sawkb"
end

local function sawCount(v)
	local n = v
	if type(v) == "table" then
		n = v.num_sawblades or v.numSawblades or v.count or v[1]
	end
	if type(n) == "string" then
		local s = n:lower()
		if s == "single" then return 1 end
		if s == "double" then return 2 end
		if s == "triple" then return 3 end
		n = tonumber(n)
	end
	n = tonumber(n)
	if not n then return 1 end
	return math.floor(n)
end

local function sawBeatMs(key, t)
	local changes = SAW_BPM_CHANGES[key]
	if not changes then return nil end
	local bpm = changes[1][2]
	for _, c in ipairs(changes) do
		if t >= c[1] then bpm = c[2] end
	end
	if not bpm or bpm <= 0 then return nil end
	return 60000 / bpm
end

local function sawDodgeTimes(song, ev)
	local out = {}
	local t = tonumber(ev and ev.time)
	if not t then return out end
	local beat = sawBeatMs(chartDodgeKey(song), t)
	if not beat then return out end
	local n = sawCount(ev.value)
	local beats
	if n >= 3 then
		beats = { 4, 5 }
	elseif n == 2 then
		beats = { 2, 3 }
	else
		beats = { 2 }
	end
	for _, b in ipairs(beats) do
		out[#out + 1] = t + b * beat
	end
	return out
end

local function buildDodgeTimes(song, notes, events, marks)
	local times = {}
	for _, n in ipairs(notes or {}) do
		if type(n) == "table" and hasDodgeWord(n.kind) then
			table.insert(times, n.time)
		end
	end
	for _, m in ipairs(marks or {}) do
		if type(m) == "table" and markIsDodge(m.kind) then
			table.insert(times, m.time)
		end
	end
	for _, ev in ipairs(events or {}) do
		if type(ev) == "table" then
			if hasDodgeWord(ev.name) then
				table.insert(times, ev.time)
			elseif sawIsDodge(ev.name) then
				for _, st in ipairs(sawDodgeTimes(song, ev)) do
					table.insert(times, st)
				end
			end
		end
	end
	if #times == 0 then
		local sched = DODGE_SCHEDULES[chartDodgeKey(song)]
		if sched then
			for _, t in ipairs(sched) do table.insert(times, t) end
		end
	end
	table.sort(times, function(a, b) return a < b end)
	-- one dodge per timestamp (two marks can share a time)
	local out = {}
	for _, t in ipairs(times) do
		if #out == 0 or out[#out] ~= t then out[#out + 1] = t end
	end
	return out
end

-- at each dodge time: dodge.anim plays, with a 50% roll of dodge_2.anim instead
-- returns the anim to play and its hold length (ms)
local function pickDodgeAnim()
	if animDodge and animDodge2 then
		if math.random() < DODGE_CHANCE then return animDodge2, dodgeHoldMs2 end
		return animDodge, dodgeHoldMs
	end
	if animDodge then return animDodge, dodgeHoldMs end
	if animDodge2 then return animDodge2, dodgeHoldMs2 end
	return nil, 0
end
-- <<< SBDodge <<<

-- >>> SBAttack >>>
-- box songs' punch notes (chart kinds: "Blue Serious Punch",
-- "Orange Normal Punch", "Kill Blue", "Fake Kill Blue", ...): Bot Play
-- plays attack.anim instead of the direction pose
local function attackKind(k)
	local s = tostring(k or ""):lower()
	if s == "" then return false end
	return s:find("punch", 1, true) ~= nil or s:find("kill", 1, true) ~= nil
end
local function parryKind(k)
	local s = tostring(k or ""):lower()
	if s == "" then return false end
	return s:find("parry", 1, true) ~= nil
end
-- <<< SBAttack <<<

-- >>> SBBlock >>>
-- opponent block (box songs): every opponent-side chart note makes the
-- player play a block anim by the opponent note's direction:
--   up -> box block.anim, down -> box block 1.anim,
--   left -> box block 2.anim, right -> box block 3.anim
-- same timestamp priority (5 ms):
-- dodge > attack / parry > alt note > box note / block
local function altKind(k)
	local s = tostring(k or ""):lower()
	if s == "" then return false end
	return s:find("alt", 1, true) ~= nil
end

-- attack + parry notes sit right below dodge: any punch/kill/parry kind,
-- or the centre lane (col 2) of a 5-key chart
local function highKind(n, lanes)
	if type(n) ~= "table" then return false end
	if attackKind(n.kind) or parryKind(n.kind) then return true end
	return lanes == 5 and type(n.col) == "number" and math.floor(n.col) == 2
end

local function laneCount(notes)
	for _, n in ipairs(notes or {}) do
		if type(n) == "table" and type(n.col) == "number" and n.col >= 4 then return 5 end
	end
	return 4
end

local BLOCK_SLOTS = {
	{ slot = "block",  dir = "up" },
	{ slot = "block1", dir = "down" },
	{ slot = "block2", dir = "left" },
	{ slot = "block3", dir = "right" },
}

local function blockAnimCount(blocks)
	local n = 0
	if type(blocks) ~= "table" then return n end
	for _, e in ipairs(BLOCK_SLOTS) do
		if blocks[e.dir] then n = n + 1 end
	end
	return n
end

local function pickBlockAnim(blocks, dir)
	if type(blocks) ~= "table" then return nil end
	if dir and blocks[dir] then return blocks[dir] end
	if blocks.up then return blocks.up end
	for _, e in ipairs(BLOCK_SLOTS) do
		local a = blocks[e.dir]
		if a then return a end
	end
	return nil
end

local function buildBlockTimes(notes, opps)
	local lanes = laneCount(notes)
	local altTimes = {}
	local highTimes = {}
	for _, n in ipairs(notes or {}) do
		if type(n) == "table" and type(n.time) == "number" then
			if altKind(n.kind) then
				altTimes[#altTimes + 1] = n.time
			end
			if highKind(n, lanes) then
				highTimes[#highTimes + 1] = n.time
			end
		end
	end
	table.sort(altTimes)
	table.sort(highTimes)
	local function near(times, t)
		for _, at in ipairs(times) do
			if math.abs(at - t) <= 5 then return true end
			if at > t + 5 then break end
		end
		return false
	end
	local raw = {}
	for _, m in ipairs(opps or {}) do
		if type(m) == "table" and type(m.time) == "number" then
			if not (hasDodgeWord(m.kind) or markIsDodge(m.kind)) then
				raw[#raw + 1] = m
			end
		end
	end
	table.sort(raw, function(a, b)
		if a.time == b.time then return a.col < b.col end
		return a.time < b.time
	end)
	local out = {}
	for _, m in ipairs(raw) do
		local t = m.time
		if not near(altTimes, t) and not near(highTimes, t) then
			local last = out[#out]
			if last and last.time == t then
				if altKind(m.kind) then
					last.kind = m.kind
					last.col = m.col
				end
			else
				out[#out + 1] = { time = t, col = m.col, kind = m.kind }
			end
		end
	end
	return out
end

-- player alt notes lose to an attack / parry note at the same timestamp
-- (5 ms), the same way block cues do; returns a new list
local function dropAltNearHigh(notes)
	local lanes = laneCount(notes)
	local high = {}
	for _, n in ipairs(notes or {}) do
		if highKind(n, lanes) and type(n.time) == "number" then
			high[#high + 1] = n.time
		end
	end
	table.sort(high)
	local function nearHigh(t)
		for _, ht in ipairs(high) do
			if math.abs(ht - t) <= 5 then return true end
			if ht > t + 5 then break end
		end
		return false
	end
	local out = {}
	for _, n in ipairs(notes or {}) do
		if type(n) == "table" and altKind(n.kind) and type(n.time) == "number" and nearHigh(n.time) then
			-- dropped: attack / parry wins at this timestamp
		else
			out[#out + 1] = n
		end
	end
	return out
end

-- anim override (Bot Play): a cue that starts an anim keeps it on screen for
-- the anim's full track length. while that anim runs, a cue with a higher
-- priority overrides it; the same or lower priority is skipped. block cues
-- sit on the box-note rung (PRIO_NOTE): a block and a box note cut each
-- other, so a block plays like a box note; only alt note / attack / parry /
-- dodge override them.
-- ladder: dodge > attack / parry > alt note > box note / block
local PRIO_NOTE   = 2
local PRIO_ALT    = 3
local PRIO_ATTACK = 4
local PRIO_DODGE  = 5

-- full length of an anim's track in ms (nil when it has no track)
local function animLenMs(anim)
	local ok, len = pcall(function()
		local tr = anim and anim.track
		return tr and (tr.Time or tr.Duration or tr.time)
	end)
	if ok and type(len) == "number" and len > 0 then return len * 1000 end
	return nil
end

-- can a cue of priority p play now? a higher priority cuts the locked anim
-- short; a block hold / plain sustain gives way to any box note or higher
local function canOverride(p)
	if not locked then return true end
	if (lockedPrio or 0) <= PRIO_NOTE then return p >= PRIO_NOTE end
	return p > lockedPrio
end
-- <<< SBBlock <<<

-- >>> SBClick >>>
-- chart note kinds the player does not click (ghost notes): Bot Play skips
-- them entirely — no anim, no press, no interrupt of a held note.
-- no:   bluebone, fire, ink, blackdeath, tunnelink, tunneldeath
-- click: orangebone, parry, tunnelnormal (and every kind not listed above)
local NO_CLICK_KINDS = {
	bluebone = true,
	fire = true,
	ink = true,
	blackdeath = true,
	tunnelink = true,
	tunneldeath = true,
}

local function noClickKind(k)
	local s = tostring(k or ""):lower():gsub("[%s_%-]", "")
	if s == "" then return false end
	return NO_CLICK_KINDS[s] == true
end
-- <<< SBClick <<<

local function playMusic(fileName)
	if not fileName or fileName == "" then return false end
	local ok, err = pcall(function()
		if bgMusic then
			bgMusic:Stop()
			bgMusic:Destroy()
		end
		bgMusic        = Instance.new("Sound")
		bgMusic.SoundId = AssetGetContentId(fileName)
		bgMusic.Volume  = 0.6
		bgMusic.Looped  = true
		bgMusic.Parent  = workspace.CurrentCamera or workspace
		bgMusic:Play()
	end)
	if not ok then
		warn("[SillyBilly] could not play music '" .. tostring(fileName) .. "': " .. tostring(err))
	end
	return ok
end

-- ── BOT PLAY ─────────────────────────────────────────────────────────────
local function updateBotBtn()
	if not botBtn then return end
	if botPlay then
		botBtn.Text                   = "Bot Play: ON"
		botBtn.BackgroundColor3       = Color3.fromRGB(30, 110, 50)
		botBtn.BackgroundTransparency = 0.35
	else
		botBtn.Text                   = "Bot Play: OFF"
		botBtn.BackgroundColor3       = Color3.fromRGB(20, 20, 20)
		botBtn.BackgroundTransparency = 0.7
	end
end

local function botRelease()
	if locked then
		locked = false
		if lockedAnim then lockedAnim.looped = false end
		lockedAnim = nil
	end
	lockedPrio = 0
	pressAnim = nil
	pressDir = nil
	heldDir = nil
	botHoldUntil = nil
end

local function botStart()
	botNotes = nil
	botIndex = 1
	botHoldUntil = nil
	botLastMs = 0
	botDodges = nil
	botDodgeIndex = 1
	botRelease()
	setState("idle")
	botBlocks = nil
	botBlockIndex = 1
	botLanes = 4
	local song = SONGS[currentSong]
	local notes, info, events, marks, opps = loadChart(song)
	if not notes then
		warn("[SillyBilly] bot play: " .. tostring(info))
		return nil, info
	end
	if type(AssetGetContentId) == "function" and AssetGetContentId(song.file) == "" then
		info = "audio missing: " .. tostring(song.file)
		warn("[SillyBilly] bot play: " .. info)
		return nil, info
	end
	botDodges = buildDodgeTimes(song, notes, events, marks)
	botBlocks = nil
	botBlockIndex = 1
	if boxSongActive() then
		botBlocks = buildBlockTimes(notes, opps)
	end
	local clicked, skipped = {}, 0
	for _, n in ipairs(notes) do
		if type(n) == "table" and noClickKind(n.kind) then
			skipped = skipped + 1
		else
			clicked[#clicked + 1] = n
		end
	end
	notes = dropAltNearHigh(clicked)
	botNotes = notes
	local maxCol = 0
	for _, n in ipairs(notes) do
		if type(n) == "table" and type(n.col) == "number" and n.col > maxCol then maxCol = n.col end
	end
	if maxCol >= 4 then botLanes = 5 else botLanes = 4 end
	local parries = 0
	for _, n in ipairs(notes) do
		if type(n) == "table" and botLanes == 5 and (n.col == 2 or parryKind(n.kind)) then
			parries = parries + 1
		end
	end
	botDodgeIndex = 1
	local dodgeCount = #botDodges
	if skipped > 0 then
		info = tostring(info) .. " - " .. skipped .. " no-click"
	end
	if dodgeCount > 0 then
		if animDodge or animDodge2 then
			local which
			if animDodge and animDodge2 then
				which = ASSETS.dodge .. " / " .. ASSETS.dodge2 .. " 50/50"
			elseif animDodge then
				which = ASSETS.dodge
			else
				which = ASSETS.dodge2
			end
			info = tostring(info) .. " + " .. dodgeCount .. " dodges (" .. which .. ")"
		else
			info = tostring(info) .. " (dodge anim missing: " .. ASSETS.dodge .. " / " .. ASSETS.dodge2 .. ")"
			warn("[SillyBilly] dodge anim not found (" .. ASSETS.dodge .. " / " .. ASSETS.dodge2 .. ")")
		end
	end
	if parries > 0 then
		if animParry then
			info = tostring(info) .. " + " .. parries .. " parries (" .. ASSETS.parry .. ")"
		elseif animAttack then
			info = tostring(info) .. " + " .. parries .. " parries (parry anim missing: " .. ASSETS.parry .. " -> " .. ASSETS.attack .. ")"
			warn("[SillyBilly] parry anim not found (" .. ASSETS.parry .. "); using " .. ASSETS.attack)
		else
			info = tostring(info) .. " + " .. parries .. " parries (parry anim missing: " .. ASSETS.parry .. ")"
			warn("[SillyBilly] parry anim not found (" .. ASSETS.parry .. ")")
		end
	end
	if boxSongActive() then
		local haveBox = animBox.idle or animBox.up or animBox.down or animBox.left or animBox.right
		if haveBox then
			info = tostring(info) .. " + box anims"
		else
			info = tostring(info) .. " (box anims missing: " .. ASSETS.box.idle .. " / box UP/Down/Left/Right)"
			warn("[SillyBilly] box anims not found (" .. ASSETS.box.idle .. " / box UP.anim / box Down.anim / box Left.anim / box Right.anim)")
		end
	end
	if botBlocks and #botBlocks > 0 then
		local nBlockAnims = blockAnimCount(animBlock)
		if nBlockAnims > 0 then
			info = tostring(info) .. " + " .. #botBlocks .. " blocks (" .. nBlockAnims .. " anims)"
		else
			info = tostring(info) .. " (block anim missing: " .. ASSETS.block .. " / box block 1-3.anim)"
			warn("[SillyBilly] block anims not found (" .. ASSETS.block .. " / box block 1-3.anim)")
		end
	end
	playMusic(song.file)
	return notes, info
end

local function setBotStatus(text, isError)
	if not botStatusLabel then return end
	botStatusLabel.Text = text or ""
	botStatusLabel.TextColor3 = isError and Color3.fromRGB(255, 130, 130) or Color3.fromRGB(150, 255, 170)
	botStatusClearAt = (text and text ~= "") and (os.clock() + 6) or 0
end

local function setBotPlay(on)
	if on then
		local ok, notes, info = pcall(botStart)
		if not ok then
			notes, info = nil, "chart error: " .. tostring(notes)
		end
		if not notes then
			botPlay = false
			updateBotBtn()
			setBotStatus("Bot Play off: " .. tostring(info), true)
			return
		end
		botPlay = true
		setBotStatus("Bot Play ON: " .. tostring(info) .. " (" .. #notes .. " notes)", false)
	else
		botPlay = false
		botRelease()
		botDodges = nil
		botDodgeIndex = 1
		setState("idle")
		botBlocks = nil
		botBlockIndex = 1
		botLanes = 4
		setBotStatus("", false)
	end
	updateBotBtn()
end

-- ── BUTTON helper (style copied from boyfriend_moveset) ──────────────────
local function makeBtn(parent, label, w, h, posX, posY, onDown, onUp)
	local btn = Instance.new("TextButton")
	btn.Size                   = UDim2.new(0, w, 0, h)
	btn.Position               = UDim2.new(0, posX, 0, posY)
	btn.BackgroundColor3       = Color3.fromRGB(20, 20, 20)
	btn.BackgroundTransparency = 0.7
	btn.BorderSizePixel        = 0
	btn.Text                   = label
	btn.TextColor3             = Color3.new(1, 1, 1)
	btn.TextSize               = 13
	btn.Font                   = Enum.Font.GothamBold
	btn.TextWrapped            = true
	btn.TextStrokeTransparency = 0.5
	btn.AutoButtonColor        = false
	btn.Parent                 = parent

	local stroke = Instance.new("UIStroke")
	stroke.Color        = Color3.new(1, 1, 1)
	stroke.Transparency = 0.6
	stroke.Thickness    = 1
	stroke.Parent       = btn

	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 6)
	corner.Parent       = btn

	btn.InputBegan:Connect(function(input)
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then
			btn.BackgroundTransparency = 0.4
			if onDown then onDown() end
		end
	end)
	btn.InputEnded:Connect(function(input)
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then
			btn.BackgroundTransparency = 0.7
			if onUp then onUp() end
		end
	end)
	return btn
end

-- ── INIT ─────────────────────────────────────────────────────────────────
m.Init = function(figure)
	destroyed = false
	_G._SBFigure = figure

	-- nil-safe: a missing/renamed file warns instead of breaking the moveset
	local function load(file, looped)
		if not file or file == "" then return nil end
		local ok, result = pcall(function()
			local a      = AnimLib.Animator.new()
			a.rig        = figure
			a.track      = AnimLib.Track.fromfile(AssetGetPathFromFilename(file))
			a.looped     = looped or false
			a.speed      = 1
			a.weight     = 0
			animStart[a] = os.clock()
			return a
		end)
		if ok then return result end
		warn("[SillyBilly] could not load '" .. tostring(file) .. "': " .. tostring(result))
		return nil
	end

	animIdle  = load(ASSETS.idle,  true)
	-- right/left files play crossed in-game, so they load swizzled here
	-- (if your renamed files stop being crossed, load them straight again)
	animRight = load(ASSETS.left,  false)
	animLeft  = load(ASSETS.right, false)
	animUp    = load(ASSETS.up,    false)
	animDown  = load(ASSETS.down,  false)

	animReanim = {
		right = load(ASSETS.reanimated.left,  false),
		left  = load(ASSETS.reanimated.right, false),
		up    = load(ASSETS.reanimated.up,    false),
		down  = load(ASSETS.reanimated.down,  false),
	}

	animDodge = nil
	for _, f in ipairs(DODGE_ANIMS) do
		local a = load(f, false)
		if a and a.track then
			animDodge = a
			break
		end
	end
	animDodge2 = nil
	for _, f in ipairs(DODGE_ANIMS_2) do
		local a = load(f, false)
		if a and a.track then
			animDodge2 = a
			break
		end
	end

	-- attack + box anims: optional, a missing file only warns
	local function findBoxAnim(slotName)
		local keys = BOX_ANIM_KEYS[slotName] or {}
		if type(isfile) == "function" then
			for _, n in ipairs(BOX_ANIM_FILES[slotName] or {}) do
				local sOk, exists = pcall(isfile, "UhhhhhhReanim/Content/Anims/" .. n)
				if sOk and exists then
					local a = load(n, false)
					if a and a.track then return a end
				end
			end
		end
		if type(listfiles) == "function" then
			local lOk, items = pcall(listfiles, "UhhhhhhReanim/Content/Anims")
			if lOk and type(items) == "table" then
				for _, item in ipairs(items) do
					local itemPath = tostring(item)
					local name = itemPath:match("([^/]+)$")
					if name and name:lower():sub(-5, -1) == ".anim" then
						local key = name:lower():gsub("%.anim$", ""):gsub("[^%w]", "")
						if keys[key] then
							local a = load(name, false)
							if a and a.track then return a end
						end
					end
				end
			end
		end
		return nil
	end
	animAttack = findBoxAnim("attack")
	animParry = findBoxAnim("parry")
	animBoxAttack = findBoxAnim("boxattack")
	animBlock = {}
	for _, e in ipairs(BLOCK_SLOTS) do
		local a = findBoxAnim(e.slot)
		if a and a.track then
			animBlock[e.dir] = a
		end
	end
	animBox.idle  = findBoxAnim("idle")
	if animBox.idle then animBox.idle.looped = true end
	animBox.up    = findBoxAnim("up")
	animBox.down  = findBoxAnim("down")
	animBox.left  = findBoxAnim("left")
	animBox.right = findBoxAnim("right")
	animRun = findBoxAnim("run")
	if animRun then animRun.looped = true end
	animCrouch = findBoxAnim("crouch")
	animCrouchIdle = findBoxAnim("crouchidle")
	animCrouchWalk = findBoxAnim("crouchwalk")
	if animCrouch then animCrouch.looped = true end
	if animCrouchIdle then animCrouchIdle.looped = true end
	if animCrouchWalk then animCrouchWalk.looped = true end
	animFreeWalk = findBoxAnim("freewalk")
	animFreeIdle = findBoxAnim("freeidle")
	animFreeIdleAlt = findBoxAnim("freeidlealt")
	if animFreeWalk then animFreeWalk.looped = true end
	if animFreeIdle then animFreeIdle.looped = true end
	if animFreeIdleAlt then animFreeIdleAlt.looped = true end
	if cfg.allowWalk and not (animFreeWalk or animFreeIdle or animFreeIdleAlt) then
		warn("[SillyBilly] Allow walking is on but no free walk anims found (walk.anim / idle.anim / idle alt.anim)")
	end

	allAnims = {}
	for _, a in ipairs({
		animIdle, animRight, animLeft, animUp, animDown,
		animReanim.right, animReanim.left, animReanim.up, animReanim.down,
		animDodge, animDodge2, animRun,
		animCrouch, animCrouchIdle, animCrouchWalk,
		animFreeWalk, animFreeIdle, animFreeIdleAlt,
		animAttack, animBox.idle, animBox.up, animBox.down, animBox.left, animBox.right, animBoxAttack,
		animParry,
	}) do
		if a then table.insert(allAnims, a) end
	end
	for _, e in ipairs(BLOCK_SLOTS) do
		local a = animBlock[e.dir]
		if a then table.insert(allAnims, a) end
	end

	local h = figure:FindFirstChildOfClass("Humanoid")
	if h then applyWalkLock(figure) end

	dodgeHoldMs = animLenMs(animDodge) or 400
	dodgeHoldMs2 = animLenMs(animDodge2) or 400

	waitingIdle = false; idleTimer = 0
	pressDir = nil; pressAnim = nil; heldDir = nil
	locked = false; lockedAnim = nil
	botPlay = false; botNotes = nil; botIndex = 1; botHoldUntil = nil; botLastMs = 0; botLanes = 4
	botDodges = nil; botDodgeIndex = 1
	botBlocks = nil; botBlockIndex = 1
	runMode = false; runBtn = nil
	crouchMode = false; crouchBtn = nil; crouchEnterUntil = 0
	freeState = "none"; freeAnim = nil

	playMusic(SONGS[currentSong].file)

	local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
	local sg = Instance.new("ScreenGui")
	sg.Name           = "SBGui"
	sg.ResetOnSpawn   = false
	sg.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	sg.Parent         = playerGui
	guiRef            = sg

	local BTN_W    = 90
	local BTN_H    = 90
	local BTN_GAP  = 8
	local TOTAL_W  = BTN_W * 4 + BTN_GAP * 3

	local mainContainer = Instance.new("Frame")
	mainContainer.Name                  = "MainBtns"
	mainContainer.Size                  = UDim2.new(0, TOTAL_W, 0, BTN_H)
	mainContainer.Position              = UDim2.new(0.5, -TOTAL_W/2, 1, -(BTN_H + 10))
	mainContainer.BackgroundTransparency = 1
	mainContainer.Parent                = sg

	local btnDefs = {
		{ label = "Right", dir = "right", key = Enum.KeyCode.D, fn = function() if not botPlay and not cfg.allowWalk then setState("right") end end },
		{ label = "Down",  dir = "down",  key = Enum.KeyCode.S, fn = function() if not botPlay and not cfg.allowWalk then setState("down")  end end },
		{ label = "Up",    dir = "up",    key = Enum.KeyCode.W, fn = function() if not botPlay and not cfg.allowWalk then setState("up")    end end },
		{ label = "Left",  dir = "left",  key = Enum.KeyCode.A, fn = function() if not botPlay and not cfg.allowWalk then setState("left")  end end },
	}

	for i, d in ipairs(btnDefs) do
		local x = (i - 1) * (BTN_W + BTN_GAP)
		makeBtn(mainContainer, d.label, BTN_W, BTN_H, x, 0,
			d.fn,
			function() releaseDir(d.dir) end)
		ContextActionService:BindAction("SB_Btn_" .. i, function(_, is, _)
			if is == Enum.UserInputState.Begin then d.fn() end
			if is == Enum.UserInputState.End or is == Enum.UserInputState.Cancel then releaseDir(d.dir) end
		end, false, d.key)
	end

	-- ── CHANGE MUSIC (top: pick a song from the drop-down) ───────────────
	local MUSIC_W = TOTAL_W
	local MUSIC_H = 34
	local musicFrame = Instance.new("Frame")
	musicFrame.Size                  = UDim2.new(0, MUSIC_W, 0, MUSIC_H)
	musicFrame.Position              = UDim2.new(0.5, -MUSIC_W/2, 1, -(BTN_H + MUSIC_H + 26))
	musicFrame.BackgroundColor3      = Color3.fromRGB(40, 40, 40)
	musicFrame.BackgroundTransparency = 0.2
	musicFrame.Parent                = sg

	local mCorner = Instance.new("UICorner")
	mCorner.CornerRadius = UDim.new(0, 6)
	mCorner.Parent       = musicFrame

	local mLabel = Instance.new("TextLabel")
	mLabel.Size                   = UDim2.new(0, 90, 1, 0)
	mLabel.Position               = UDim2.new(0, 6, 0, 0)
	mLabel.BackgroundTransparency = 1
	mLabel.Text                   = "Change Music:"
	mLabel.TextColor3             = Color3.new(1, 1, 1)
	mLabel.TextSize               = 13
	mLabel.Font                   = Enum.Font.GothamBold
	mLabel.TextXAlignment         = Enum.TextXAlignment.Left
	mLabel.Parent                 = musicFrame

	local songBox = Instance.new("TextButton")
	songBox.Size                   = UDim2.new(1, -(90 + 6 + 60 + 18), 1, -8)
	songBox.Position               = UDim2.new(0, 96, 0, 4)
	songBox.BackgroundColor3       = Color3.fromRGB(25, 25, 25)
	songBox.BorderSizePixel        = 0
	songBox.Text                   = SONGS[currentSong].label
	songBox.TextColor3             = Color3.new(1, 1, 1)
	songBox.TextSize               = 13
	songBox.Font                   = Enum.Font.Gotham
	songBox.TextTruncate           = Enum.TextTruncate.AtEnd
	songBox.AutoButtonColor        = false
	songBox.Parent                 = musicFrame

	local sbCorner = Instance.new("UICorner")
	sbCorner.CornerRadius = UDim.new(0, 4)
	sbCorner.Parent       = songBox

	local sbStroke = Instance.new("UIStroke")
	sbStroke.Color        = Color3.new(1, 1, 1)
	sbStroke.Transparency = 0.6
	sbStroke.Thickness    = 1
	sbStroke.Parent       = songBox

	local arrow = Instance.new("TextLabel")
	arrow.Size                   = UDim2.new(0, 16, 1, 0)
	arrow.Position               = UDim2.new(1, -16, 0, 0)
	arrow.BackgroundTransparency = 1
	arrow.Text                   = "v"
	arrow.TextColor3             = Color3.new(1, 1, 1)
	arrow.TextSize               = 12
	arrow.Font                   = Enum.Font.GothamBold
	arrow.Parent                 = songBox

	-- ── BOT PLAY toggle (above the song bar) ─────────────────────────────
	local BOT_W = 130
	local BOT_H = 30
	local botButton = Instance.new("TextButton")
	botButton.Size                   = UDim2.new(0, BOT_W, 0, BOT_H)
	botButton.Position               = UDim2.new(0.5, -MUSIC_W/2, 1, -(BTN_H + MUSIC_H + 26 + BOT_H + 8))
	botButton.BackgroundColor3       = Color3.fromRGB(20, 20, 20)
	botButton.BackgroundTransparency = 0.7
	botButton.BorderSizePixel        = 0
	botButton.Text                   = "Bot Play: OFF"
	botButton.TextColor3             = Color3.new(1, 1, 1)
	botButton.TextSize               = 13
	botButton.Font                   = Enum.Font.GothamBold
	botButton.TextStrokeTransparency = 0.5
	botButton.AutoButtonColor        = false
	botButton.Parent                 = sg

	local botStroke = Instance.new("UIStroke")
	botStroke.Color        = Color3.new(1, 1, 1)
	botStroke.Transparency = 0.6
	botStroke.Thickness    = 1
	botStroke.Parent       = botButton

	local botCorner = Instance.new("UICorner")
	botCorner.CornerRadius = UDim.new(0, 6)
	botCorner.Parent       = botButton

	botBtn = botButton
	updateBotBtn()

	local statusLabel = Instance.new("TextLabel")
	statusLabel.Size                   = UDim2.new(0, MUSIC_W - BOT_W - 8, 0, BOT_H)
	statusLabel.Position               = UDim2.new(0.5, -MUSIC_W/2 + BOT_W + 8, 1, -(BTN_H + MUSIC_H + 26 + BOT_H + 8))
	statusLabel.BackgroundTransparency = 1
	statusLabel.Text                   = ""
	statusLabel.TextColor3             = Color3.fromRGB(150, 255, 170)
	statusLabel.TextSize               = 12
	statusLabel.Font                   = Enum.Font.Gotham
	statusLabel.TextXAlignment         = Enum.TextXAlignment.Left
	statusLabel.TextTruncate           = Enum.TextTruncate.AtEnd
	statusLabel.Parent                 = sg
	botStatusLabel   = statusLabel
	botStatusClearAt = 0

	-- same input path as the direction buttons: mouse AND touch, toggles on press
	botButton.InputBegan:Connect(function(input)
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then
			botButton.BackgroundTransparency = 0.4
			setBotPlay(not botPlay)
		end
	end)
	botButton.InputEnded:Connect(function(input)
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then
			updateBotBtn()
		end
	end)

	-- ── RUN toggle (free run at 29 + run anim) ───────────────────────────
	local RUN_W = 110
	local RUN_H = 30
	local runButton = Instance.new("TextButton")
	runButton.Size                   = UDim2.new(0, RUN_W, 0, RUN_H)
	runButton.Position               = UDim2.new(0.5, -MUSIC_W/2, 1, -(BTN_H + MUSIC_H + 26 + BOT_H + 8 + BOT_H + 8))
	runButton.BackgroundColor3       = Color3.fromRGB(20, 20, 20)
	runButton.BackgroundTransparency = 0.7
	runButton.BorderSizePixel        = 0
	runButton.Text                   = "Run: OFF"
	runButton.TextColor3             = Color3.new(1, 1, 1)
	runButton.TextSize               = 13
	runButton.Font                   = Enum.Font.GothamBold
	runButton.TextStrokeTransparency = 0.5
	runButton.AutoButtonColor        = false
	runButton.Parent                 = sg

	local runStroke = Instance.new("UIStroke")
	runStroke.Color        = Color3.new(1, 1, 1)
	runStroke.Transparency = 0.6
	runStroke.Thickness    = 1
	runStroke.Parent       = runButton

	local runCorner = Instance.new("UICorner")
	runCorner.CornerRadius = UDim.new(0, 6)
	runCorner.Parent       = runButton

	runBtn = runButton
	updateRunBtn()

	runButton.InputBegan:Connect(function(input)
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then
			runButton.BackgroundTransparency = 0.4
			setRunMode(not runMode)
		end
	end)
	runButton.InputEnded:Connect(function(input)
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then
			updateRunBtn()
		end
	end)

	-- ── CROUCH toggle (crouch enter/idle/walk anims + slow crouch move) ──
	local CROUCH_W = 110
	local CROUCH_H = 30
	local crouchButton = Instance.new("TextButton")
	crouchButton.Size                   = UDim2.new(0, CROUCH_W, 0, CROUCH_H)
	crouchButton.Position               = UDim2.new(0.5, -MUSIC_W/2 + RUN_W + 8, 1, -(BTN_H + MUSIC_H + 26 + BOT_H + 8 + BOT_H + 8))
	crouchButton.BackgroundColor3       = Color3.fromRGB(20, 20, 20)
	crouchButton.BackgroundTransparency = 0.7
	crouchButton.BorderSizePixel        = 0
	crouchButton.Text                   = "Crouch: OFF"
	crouchButton.TextColor3             = Color3.new(1, 1, 1)
	crouchButton.TextSize               = 13
	crouchButton.Font                   = Enum.Font.GothamBold
	crouchButton.TextStrokeTransparency = 0.5
	crouchButton.AutoButtonColor        = false
	crouchButton.Parent                 = sg

	local crouchStroke = Instance.new("UIStroke")
	crouchStroke.Color        = Color3.new(1, 1, 1)
	crouchStroke.Transparency = 0.6
	crouchStroke.Thickness    = 1
	crouchStroke.Parent       = crouchButton

	local crouchCorner = Instance.new("UICorner")
	crouchCorner.CornerRadius = UDim.new(0, 6)
	crouchCorner.Parent       = crouchButton

	crouchBtn = crouchButton
	updateCrouchBtn()

	crouchButton.InputBegan:Connect(function(input)
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then
			crouchButton.BackgroundTransparency = 0.4
			setCrouchMode(not crouchMode)
		end
	end)
	crouchButton.InputEnded:Connect(function(input)
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then
			updateCrouchBtn()
		end
	end)

	-- drop-down list, built lazily so it sits above the other GUI bits
	-- ScrollingFrame: the height is capped on short screens (iPhone SE) and
	-- the rest of the songs are reached by scrolling
	local listFrame = nil
	local LIST_ROW_H = 30
	local LIST_MAX_ROWS = 6
	local function closeList()
		if listFrame then listFrame:Destroy(); listFrame = nil end
	end
	local function selectSong(i)
		closeList()
		if i == currentSong then return end
		currentSong = i
		songBox.Text = SONGS[i].label
		if not botPlay then setState("idle") end
		if botPlay then
			local ok, notes, info = pcall(botStart)
			if not ok then notes, info = nil, "chart error: " .. tostring(notes) end
			if not notes then
				botPlay = false
				botRelease()
				updateBotBtn()
				playMusic(SONGS[i].file)
				setBotStatus("Bot Play off: " .. tostring(info), true)
			end
		else
			playMusic(SONGS[i].file)
		end
	end
	local function openList()
		if listFrame then closeList() return end
		local contentH = LIST_ROW_H * #SONGS
		local boxX, boxY = songBox.AbsolutePosition.X, songBox.AbsolutePosition.Y
		local boxW, boxH = songBox.AbsoluteSize.X, songBox.AbsoluteSize.Y
		local viewW = (guiRef and guiRef.AbsoluteSize.X) or 0
		local viewH = (guiRef and guiRef.AbsoluteSize.Y) or 0
		local listW = boxW
		if viewW > 0 then
			listW = math.min(boxW, viewW - 8)
			boxX = math.clamp(boxX, 4, math.max(4, viewW - listW - 4))
		end
		local maxH = math.min(contentH, LIST_ROW_H * LIST_MAX_ROWS)
		local spaceAbove = boxY - 4
		local spaceBelow = (viewH > 0 and (viewH - (boxY + boxH) - 4)) or 0
		local openAbove = true
		if viewH > 0 and spaceAbove < maxH and spaceBelow > spaceAbove then openAbove = false end
		local avail = openAbove and spaceAbove or spaceBelow
		if viewH > 0 and avail < maxH then
			maxH = math.max(LIST_ROW_H, math.min(maxH, avail))
		end
		local listY = openAbove and math.max(4, boxY - maxH - 4) or (boxY + boxH + 4)
		if viewH > 0 then listY = math.clamp(listY, 4, math.max(4, viewH - maxH - 4)) end
		local frame = Instance.new("ScrollingFrame")
		frame.Name                  = "SongList"
		frame.Size                  = UDim2.new(0, listW, 0, maxH)
		frame.Position              = UDim2.new(0, boxX, 0, listY)
		frame.BackgroundColor3      = Color3.fromRGB(25, 25, 25)
		frame.BorderSizePixel       = 0
		frame.ZIndex                = 20
		frame.CanvasSize            = UDim2.new(0, 0, 0, contentH)
		frame.CanvasPosition        = Vector2.new(0, 0)
		frame.ScrollingDirection    = Enum.ScrollingDirection.Y
		frame.ScrollingEnabled      = true
		frame.ScrollBarThickness    = 4
		frame.ScrollBarImageColor3  = Color3.fromRGB(150, 150, 150)
		frame.ElasticBehavior       = Enum.ElasticBehavior.Never
		listFrame = frame
		listFrame.Parent            = sg

		local lCorner = Instance.new("UICorner")
		lCorner.CornerRadius = UDim.new(0, 4)
		lCorner.Parent       = listFrame
		local lStroke = Instance.new("UIStroke")
		lStroke.Color        = Color3.new(1, 1, 1)
		lStroke.Transparency = 0.6
		lStroke.Thickness    = 1
		lStroke.Parent       = listFrame
		local lPad = Instance.new("UIPadding")
		lPad.PaddingRight = UDim.new(0, 6)
		lPad.Parent       = listFrame
		local lLayout = Instance.new("UIListLayout")
		lLayout.FillDirection = Enum.FillDirection.Vertical
		lLayout.SortOrder     = Enum.SortOrder.LayoutOrder
		lLayout.Parent        = listFrame

		for i, s in ipairs(SONGS) do
			local row = Instance.new("TextButton")
			row.Size                   = UDim2.new(1, 0, 0, LIST_ROW_H)
			row.LayoutOrder            = i
			row.BackgroundColor3       = (i == currentSong) and Color3.fromRGB(60, 60, 60) or Color3.fromRGB(25, 25, 25)
			row.BorderSizePixel        = 0
			row.Text                   = s.label
			row.TextColor3             = Color3.new(1, 1, 1)
			row.TextSize               = 13
			row.Font                   = Enum.Font.Gotham
			row.TextXAlignment         = Enum.TextXAlignment.Left
			row.AutoButtonColor        = false
			row.ZIndex                 = 21
			row.Parent                 = listFrame
			local rPad = Instance.new("UIPadding")
			rPad.PaddingLeft = UDim.new(0, 8)
			rPad.Parent      = row
			row.MouseButton1Click:Connect(function() selectSong(i) end)
		end

		-- keep the selected song in view when the list opens
		local visibleRows = math.max(1, math.floor(maxH / LIST_ROW_H))
		if currentSong > visibleRows then
			listFrame.CanvasPosition = Vector2.new(0, (currentSong - 1) * LIST_ROW_H)
		end
	end
	songBox.MouseButton1Click:Connect(openList)

	-- click anywhere else closes the list
	local inputConn = game:GetService("UserInputService").InputBegan:Connect(function(input)
		if not listFrame then return end
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then
			local pos = input.Position
			local insideBox = pos.X >= songBox.AbsolutePosition.X and pos.X <= songBox.AbsolutePosition.X + songBox.AbsoluteSize.X
				and pos.Y >= songBox.AbsolutePosition.Y and pos.Y <= songBox.AbsolutePosition.Y + songBox.AbsoluteSize.Y
			local insideList = listFrame and pos.X >= listFrame.AbsolutePosition.X and pos.X <= listFrame.AbsolutePosition.X + listFrame.AbsoluteSize.X
				and pos.Y >= listFrame.AbsolutePosition.Y and pos.Y <= listFrame.AbsolutePosition.Y + listFrame.AbsoluteSize.Y
			if not insideBox and not insideList then closeList() end
		end
	end)
	if guiRef then
		guiRef.Destroying:Connect(function()
			if inputConn then inputConn:Disconnect() end
		end)
	end

	state = "none"
	setState("idle")
end

-- ── UPDATE ───────────────────────────────────────────────────────────────
m.Update = function(dt, figure)
	if destroyed then return end

	if not cfg.allowWalk then
		local h = figure:FindFirstChildOfClass("Humanoid")
		if h then
			if h.WalkSpeed ~= 0 then h.WalkSpeed = 0 end
			if h.JumpPower  ~= 0 then h.JumpPower  = 0 end
		end
	end

	if botStatusClearAt > 0 and os.clock() >= botStatusClearAt then
		botStatusClearAt = 0
		setBotStatus("", false)
	end

	if runMode or crouchMode or cfg.allowWalk then applyRunSpeed(figure) end

	-- long press detected: freeze the rolled anim and loop it until release
	if not botPlay and heldDir and not locked and pressAnim
		and (os.clock() - pressTime) >= LONG_PRESS_TIME then
		locked = true
		lockedAnim = pressAnim
		lockedAnim.looped = true
	end

	if waitingIdle and not locked then
		idleTimer = idleTimer + dt
		if idleTimer >= IDLE_DELAY then setState("idle") end
	end

	updateCrouchAnim(figure)
	updateRunAnim(figure)
	updateFreeWalkAnim(figure)

	-- bot play: run the current song's chart off the music clock
	if botPlay and botNotes and bgMusic and bgMusic.IsPlaying then
		local nowMs = bgMusic.TimePosition * 1000
		if nowMs + 500 < botLastMs then
			-- song looped back to the start
			botRelease()
			botIndex = 1
			botDodgeIndex = 1
			botBlockIndex = 1
		end
		botLastMs = nowMs

		-- dodge (Bot Play only): at each dodge time play a dodge anim
		-- (dodge.anim, or dodge_2.anim on a 50% roll). top priority: it keeps
		-- the anim for its full length, nothing lower overrides it
		if botDodges then
			local due = false
			while botDodgeIndex <= #botDodges and nowMs >= botDodges[botDodgeIndex] do
				botDodgeIndex = botDodgeIndex + 1
				due = true
			end
			if due and canOverride(PRIO_DODGE) then
				local da, hold = pickDodgeAnim()
				if da then
					if locked then botRelease() end
					forcePlay(da, true)
					locked = true
					lockedAnim = da
					lockedAnim.looped = false
					lockedPrio = PRIO_DODGE
					botHoldUntil = nowMs + hold
				end
			end
		end

		if locked and botHoldUntil and nowMs >= botHoldUntil then
			botRelease()
			setState("idle")
		end

		-- opponent block (box songs): an opponent note makes the player play a
		-- block anim on the box-note rung (PRIO_NOTE) - the next block cue or
		-- box note restarts it like a box note, only alt / attack / parry /
		-- dodge cut it short
		if botBlocks and #botBlocks > 0 then
			local bAlt, bBlock = nil, nil
			while botBlockIndex <= #botBlocks and nowMs >= botBlocks[botBlockIndex].time do
				local e = botBlocks[botBlockIndex]
				botBlockIndex = botBlockIndex + 1
				if altKind(e.kind) then
					bAlt = e
				else
					bBlock = e
				end
			end
			if bAlt or bBlock then
				local ba = nil
				local bPrio = PRIO_NOTE
				if bAlt then
					local bDir = NOTE_DIRS[bAlt.col + 1]
					if bDir and animReanim then ba = animReanim[bDir] end
					if ba then bPrio = PRIO_ALT end
				end
				if not ba then
					local bCue = bBlock or bAlt
					local bDir = nil
					if bCue and type(bCue.col) == "number" then
						bDir = NOTE_DIRS[bCue.col + 1]
					end
					ba = pickBlockAnim(animBlock, bDir)
				end
				if ba and canOverride(bPrio) then
					if locked then botRelease() end
					forcePlay(ba, true)
					locked = true
					lockedAnim = ba
					lockedAnim.looped = false
					lockedPrio = bPrio
					botHoldUntil = nowMs + (animLenMs(ba) or 400)
				end
			end
		end

		while botIndex <= #botNotes and botNotes[botIndex].time <= nowMs do
			local n = botNotes[botIndex]
			botIndex = botIndex + 1
			local atkAnim = animAttack
			if animBoxAttack and boxSongActive() then atkAnim = animBoxAttack end
			local nk = tostring(n.kind or ""):lower()
			local isAttack = atkAnim ~= nil and attackKind(n.kind)
			local isParry = (not isAttack) and botLanes == 5
				and (n.col == 2 or nk:find("parry", 1, true) ~= nil)
			local dir
			if botLanes == 5 then
				if n.col == 0 then dir = "left"
				elseif n.col == 1 then dir = "down"
				elseif n.col == 3 then dir = "up"
				elseif n.col == 4 then dir = "right" end
			else
				dir = NOTE_DIRS[n.col + 1]
			end
			local altAnim = nil
			if dir and nk ~= "" and nk:find("alt", 1, true) ~= nil and animReanim then
				altAnim = animReanim[dir]
			end
			-- cue priority: attack / parry > alt note > plain note
			local prio = PRIO_NOTE
			if isAttack then prio = PRIO_ATTACK
			elseif isParry and (animParry or atkAnim) then prio = PRIO_ATTACK
			elseif altAnim then prio = PRIO_ALT end

			if canOverride(prio) then
				if isAttack then
					-- punch notes play attack.anim once (box attack.anim while a
					-- box song is on), looped while the note is held, instead
					-- of the direction pose; a one-shot keeps its full length
					if locked then botRelease() end
					forcePlay(atkAnim, true)
					locked = true
					lockedAnim = atkAnim
					lockedPrio = PRIO_ATTACK
					if n.sustain > 0 then
						atkAnim.looped = true
						botHoldUntil = n.time + n.sustain
					else
						atkAnim.looped = false
						botHoldUntil = nowMs + (animLenMs(atkAnim) or 400)
					end
				elseif isParry then
					-- 5-key centre lane (ParryNote): parry.anim, falling back to attack.anim
					local pAnim = animParry or atkAnim
					if pAnim then
						if locked then botRelease() end
						forcePlay(pAnim, true)
						locked = true
						lockedAnim = pAnim
						lockedPrio = PRIO_ATTACK
						if n.sustain > 0 then
							pAnim.looped = true
							botHoldUntil = n.time + n.sustain
						else
							pAnim.looped = false
							botHoldUntil = nowMs + (animLenMs(pAnim) or 400)
						end
					end
				elseif dir then
					if locked then botRelease() end
					if altAnim then
						-- alt note: the reanimated boy anim straight (no box / reanimated roll)
						state = dir
						pressDir = dir
						pressTime = os.clock()
						pressAnim = altAnim
						heldDir = dir
						forcePlay(altAnim, true)
						locked = true
						lockedAnim = altAnim
						lockedPrio = PRIO_ALT
						if n.sustain > 0 then
							altAnim.looped = true
							botHoldUntil = n.time + n.sustain
						else
							altAnim.looped = false
							botHoldUntil = nowMs + (animLenMs(altAnim) or 400)
						end
					else
						setState(dir)
						if n.sustain > 0 then
							locked = true
							lockedAnim = pressAnim
							lockedPrio = PRIO_NOTE
							if lockedAnim then lockedAnim.looped = true end
							botHoldUntil = n.time + n.sustain
						end
					end
				end
			end
		end
	end
	local now = os.clock()
	for _, a in ipairs(allAnims) do
		if a and a.weight > 0 then
			a:Step(now - (animStart[a] or now))
		end
	end
end

-- ── DESTROY ──────────────────────────────────────────────────────────────
m.Destroy = function(figure)
	destroyed = true

	if guiRef then guiRef:Destroy(); guiRef = nil end
	if bgMusic then bgMusic:Stop(); bgMusic:Destroy(); bgMusic = nil end

	for _, act in ipairs({"SB_Btn_1", "SB_Btn_2", "SB_Btn_3", "SB_Btn_4"}) do
		ContextActionService:UnbindAction(act)
	end

	for _, a in ipairs(allAnims) do a.weight = 0 end
	table.clear(allAnims)
	table.clear(animStart)

	local h = figure and figure:FindFirstChildOfClass("Humanoid")
	if h then h.WalkSpeed = 16; h.JumpPower = 50; h.AutoRotate = true end

	animIdle = nil; animRight = nil; animLeft = nil; animUp = nil; animDown = nil
	animDodge = nil; animDodge2 = nil; animRun = nil
	animCrouch = nil; animCrouchIdle = nil; animCrouchWalk = nil
	animFreeWalk = nil; animFreeIdle = nil; animFreeIdleAlt = nil
	animAttack = nil
	animBox = { idle = nil, up = nil, down = nil, left = nil, right = nil }
	animBoxAttack = nil
	animParry = nil
	animBlock = {}
	animReanim = {}

	state = "none"; waitingIdle = false; idleTimer = 0
	pressDir = nil; pressTime = 0; pressAnim = nil
	heldDir = nil; locked = false; lockedAnim = nil
	botPlay = false; botNotes = nil; botIndex = 1; botHoldUntil = nil; botLastMs = 0; botLanes = 4
	botBtn = nil; botStatusLabel = nil; botStatusClearAt = 0
	runMode = false; runBtn = nil
	crouchMode = false; crouchBtn = nil; crouchEnterUntil = 0
	freeState = "none"; freeAnim = nil
	botDodges = nil; botDodgeIndex = 1
	botBlocks = nil; botBlockIndex = 1
	_G._SBFigure = nil
end

return m
end)

return modules
