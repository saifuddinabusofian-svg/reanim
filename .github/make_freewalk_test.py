
import sys
from pathlib import Path

NL = chr(10)

mod = Path("modules/silly_billy.lua").read_text(encoding="utf-8")

i = mod.find("-- >>> SBFreeWalk >>>")
j = mod.find("-- <<< SBFreeWalk <<<")
if i < 0 or j < 0:
    sys.exit("SBFreeWalk block missing")
free_code = mod[i:j + len("-- <<< SBFreeWalk <<<")]

ri = mod.find("local function runMoving(figure)")
rj = mod.find("local function applyRunSpeed", ri)
if ri < 0 or rj < 0:
    sys.exit("runMoving helper missing")
runmoving_code = mod[ri:rj].rstrip()

checks = [
    ("free walk block present", "-- >>> SBFreeWalk >>>" in mod and "-- <<< SBFreeWalk <<<" in mod),
    ("FREE_IDLE_ALT_CHANCE is 0.5", "local FREE_IDLE_ALT_CHANCE = 0.5" in mod),
    ("loose keys: walk / idle / idle alt",
     "freewalk = { walk = true" in mod and "freeidle = { idle = true }" in mod and "freeidlealt = { idlealt = true" in mod),
    ("loose files: walk.anim / idle.anim / idle alt.anim",
     '"walk.anim"' in mod and '"idle.anim"' in mod and '"idle alt.anim"' in mod and '"idle-alt.anim"' in mod),
    ("init: free walk anims loaded",
     'animFreeWalk = findBoxAnim("freewalk")' in mod and 'animFreeIdle = findBoxAnim("freeidle")' in mod
     and 'animFreeIdleAlt = findBoxAnim("freeidlealt")' in mod),
    ("init: free walk anims looped",
     "if animFreeWalk then animFreeWalk.looped = true end" in mod
     and "if animFreeIdle then animFreeIdle.looped = true end" in mod
     and "if animFreeIdleAlt then animFreeIdleAlt.looped = true end" in mod),
    ("allAnims: free walk set", "animFreeWalk, animFreeIdle, animFreeIdleAlt," in mod),
    ("update: updateFreeWalkAnim called after run anim",
     "updateFreeWalkAnim(figure)" in mod
     and mod.find("updateRunAnim(figure)") < mod.find("updateFreeWalkAnim(figure)")),
    ("input: direction buttons only walk while Allow walking is on",
     'if not botPlay and not cfg.allowWalk then setState("right")' in mod
     and 'if not botPlay and not cfg.allowWalk then setState("down")' in mod
     and 'if not botPlay and not cfg.allowWalk then setState("up")' in mod
     and 'if not botPlay and not cfg.allowWalk then setState("left")' in mod),
    ("input: no ungated direction setState left",
     'if not botPlay then setState("right")' not in mod and 'if not botPlay then setState("down")' not in mod
     and 'if not botPlay then setState("up")' not in mod and 'if not botPlay then setState("left")' not in mod),
    ("init: reset free walk state",
     'crouchMode = false; crouchBtn = nil; crouchEnterUntil = 0\n\tfreeState = "none"; freeAnim = nil\n\n\tplayMusic' in mod),
    ("destroy: free walk anims + state reset",
     "animFreeWalk = nil; animFreeIdle = nil; animFreeIdleAlt = nil" in mod
     and mod.count('freeState = "none"; freeAnim = nil') == 2),
    ("only one free walk block", mod.count("-- >>> SBFreeWalk >>>") == 1),
]

out = []
out.append("local passed, failed = 0, 0" + NL)
out.append("local function ok(cond, msg)" + NL)
out.append('    if cond then passed = passed + 1; print("ok   " .. msg)' + NL)
out.append('    else failed = failed + 1; print("FAIL " .. msg) end' + NL)
out.append("end" + NL)
for name, val in checks:
    out.append('ok(%s, "%s")' % ("true" if val else "false", name) + NL)

out.append("do" + NL)
out.append(r"""
local randomValue = 0.9
local math = { random = function() return randomValue end }
local _G = {}
local cfg = { allowWalk = true }
local botPlay = false
local locked = false
local crouchMode = false
local runMode = false
local state = "idle"
local called = {}
local all = {}
local animIdle = { name = "fnf idle", weight = 1, looped = true }

local function startFresh(a)
	a.started = (a.started or 0) + 1
	a.weight = 1
end
local function setOnly(a, oneShot)
	for _, x in ipairs(all) do x.weight = 0 end
	if a then
		a.weight = 1
		if oneShot then startFresh(a) end
	end
	called[#called + 1] = "only:" .. tostring(a and a.name or "nil")
end
local function setState(s)
	state = s
	called[#called + 1] = "state:" .. s
	if s == "idle" and animIdle then
		for _, x in ipairs(all) do x.weight = 0 end
		animIdle.weight = 1
		startFresh(animIdle)
	end
end
""" + NL)
out.append(runmoving_code + NL)
out.append(free_code + NL)
out.append(r"""
local function figWith(moving)
	local hum = { MoveDirection = { Magnitude = moving and 1 or 0 } }
	return { FindFirstChildOfClass = function(self, cls) if cls == "Humanoid" then return hum end return nil end }
end

local function setup()
	animIdle = { name = "fnf idle", weight = 1, looped = true }
	animFreeWalk = { name = "walk", weight = 0, looped = false }
	animFreeIdle = { name = "idle", weight = 0, looped = false }
	animFreeIdleAlt = { name = "idle alt", weight = 0, looped = false }
	all = { animIdle, animFreeWalk, animFreeIdle, animFreeIdleAlt }
	freeState = "none"
	freeAnim = nil
	state = "idle"
	botPlay = false
	locked = false
	crouchMode = false
	runMode = false
	cfg.allowWalk = true
	randomValue = 0.9
	called = {}
end

local still, moving = figWith(false), figWith(true)

-- allow walking on, standing still: idle.anim loops, FNF idle stopped
setup()
animIdle.weight = 1
updateFreeWalkAnim(still)
ok(animFreeIdle.weight == 1 and animFreeIdle.looped == true and animFreeIdle.started == 1, "still: loops idle.anim from frame 0")
ok(animIdle.weight == 0 and animFreeWalk.weight == 0 and animFreeIdleAlt.weight == 0, "still: FNF idle + other anims stopped")
ok(freeState == "idle", "still: freeState idle")
updateFreeWalkAnim(still)
ok(animFreeIdle.started == 1 and animFreeIdle.weight == 1, "idle keeps looping without a restart")

-- moving: walk.anim loops
updateFreeWalkAnim(moving)
ok(animFreeWalk.weight == 1 and animFreeWalk.looped == true and animFreeWalk.started == 1 and animFreeIdle.weight == 0, "moving: loops walk.anim")
ok(freeState == "walk", "moving: freeState walk")
updateFreeWalkAnim(moving)
ok(animFreeWalk.started == 1, "walk keeps looping without a restart")
ok(state == "idle", "free walk leaves the moveset state on idle")

-- stop moving: 50% roll -> idle alt
randomValue = 0.1
updateFreeWalkAnim(still)
ok(animFreeIdleAlt.weight == 1 and animFreeIdleAlt.looped == true and animFreeIdleAlt.started == 1 and animFreeIdle.weight == 0, "stopped: low roll plays idle alt")
ok(freeState == "idlealt", "stopped: freeState idlealt")
randomValue = 0.9
updateFreeWalkAnim(still)
ok(freeState == "idlealt" and animFreeIdleAlt.weight == 1 and animFreeIdleAlt.started == 1, "idle alt keeps looping, no re-roll while still")

-- stop moving: high roll -> idle
setup()
updateFreeWalkAnim(moving)
randomValue = 0.9
updateFreeWalkAnim(still)
ok(animFreeIdle.weight == 1 and animFreeIdle.started == 1 and animFreeIdleAlt.weight == 0, "stopped: high roll plays idle")
ok(freeState == "idle", "stopped: freeState idle")

-- Allow walking off: FNF idle comes back
setup()
updateFreeWalkAnim(still)
ok(animFreeIdle.weight == 1, "pre: free idle on")
cfg.allowWalk = false
updateFreeWalkAnim(still)
ok(freeState == "none" and animIdle.weight == 1 and animFreeIdle.weight == 0, "allow walking off: FNF idle back")
ok(state == "idle", "allow walking off: state idle")

-- Bot Play: free walk stays out of the way
setup()
botPlay = true
updateFreeWalkAnim(still)
ok(freeState == "none" and animFreeIdle.weight == 0 and animIdle.weight == 1, "bot play: free walk does nothing")

-- locked (long press / bot hold): free walk stays out
setup()
locked = true
updateFreeWalkAnim(still)
ok(freeState == "none" and animFreeIdle.weight == 0 and animIdle.weight == 1, "locked: free walk does nothing")

-- Run mode: free walk stays out and hands the idle back
setup()
updateFreeWalkAnim(still)
ok(freeState == "idle", "pre run: free idle on")
runMode = true
updateFreeWalkAnim(still)
ok(freeState == "none" and animIdle.weight == 1 and animFreeIdle.weight == 0, "run mode: hands idle back to the moveset")

-- Crouch mode: free walk stays out
setup()
updateFreeWalkAnim(still)
crouchMode = true
updateFreeWalkAnim(still)
ok(freeState == "none" and animIdle.weight == 1, "crouch mode: hands idle back to the moveset")

-- an FNF pose left over (state != idle): free walk still takes the anims over
setup()
state = "right"
animIdle.weight = 0
updateFreeWalkAnim(still)
ok(animFreeIdle.weight == 1 and freeState == "idle", "leftover FNF pose: free idle overrides it")

-- only idle alt file: used for idle and while moving
setup()
animFreeWalk = nil
animFreeIdle = nil
all = { animIdle, animFreeIdleAlt }
updateFreeWalkAnim(still)
ok(freeState == "idlealt" and animFreeIdleAlt.weight == 1, "only idle alt: plays idle alt")
updateFreeWalkAnim(moving)
ok(freeState == "idlealt" and animFreeIdleAlt.weight == 1, "only idle alt: keeps it while moving")

-- only idle file (no walk): idle loops while moving, no roll
setup()
animFreeWalk = nil
animFreeIdleAlt = nil
all = { animIdle, animFreeIdle }
randomValue = 0.1
updateFreeWalkAnim(still)
ok(freeState == "idle" and animFreeIdle.weight == 1, "only idle: idle plays")
updateFreeWalkAnim(moving)
ok(freeState == "idle" and animFreeIdle.weight == 1, "only idle: loops idle while moving")

-- no free walk files at all: nothing changes, FNF idle stays
setup()
animFreeWalk = nil
animFreeIdle = nil
animFreeIdleAlt = nil
all = { animIdle }
updateFreeWalkAnim(still)
ok(freeState == "none" and animIdle.weight == 1, "no free files: falls back to the moveset idle")
updateFreeWalkAnim(moving)
ok(freeState == "none" and animIdle.weight == 1, "no free files: moving leaves the moveset idle")

print(string.format("free walk tests: %d passed, %d failed", passed, failed))
if failed > 0 then error("free walk tests failed") end
end
""")
Path(".build").mkdir(parents=True, exist_ok=True)
Path(".build/test_freewalk.lua").write_text("".join(out), encoding="utf-8")
print("wrote .build/test_freewalk.lua")
