
import sys
from pathlib import Path

mod = Path("modules/silly_billy.lua").read_text(encoding="utf-8")

i = mod.find("-- >>> SBRun >>>")
j = mod.find("-- <<< SBCrouch <<<")
if i < 0 or j < 0:
    sys.exit("SBRun/SBCrouch block missing")
move_code = mod[i:j + len("-- <<< SBCrouch <<<")]

checks = [
    ("run: RUN_SPEED is 29", "local RUN_SPEED = 29" in mod),
    ("crouch: CROUCH_SPEED is 8", "local CROUCH_SPEED = 8" in mod),
    ("assets: run slot", 'run    = "run.anim"' in mod),
    ("assets: crouch slots", 'crouch = "crouch.anim"' in mod and 'crouchidle = "crouch idle.anim"' in mod and 'crouchwalk = "crouch walk.anim"' in mod),
    ("loose keys: run + crouch + crouch idle/walk", "run    = { run = true" in mod and "crouch = { crouch = true" in mod and "crouchidle = { crouchidle = true" in mod and "crouchwalk = { crouchwalk = true" in mod),
    ("loose files: run + crouch + crouch idle/walk", "run    = { ASSETS.run" in mod and "crouch = { ASSETS.crouch" in mod and "crouchidle = { ASSETS.crouchidle" in mod and "crouchwalk = { ASSETS.crouchwalk" in mod),
    ("init: run + crouch anims loaded", 'animRun = findBoxAnim("run")' in mod and 'animCrouch = findBoxAnim("crouch")' in mod and 'animCrouchIdle = findBoxAnim("crouchidle")' in mod and 'animCrouchWalk = findBoxAnim("crouchwalk")' in mod),
    ("allAnims: run + crouch anims", "animDodge, animDodge2, animRun," in mod and "animCrouch, animCrouchIdle, animCrouchWalk," in mod),
    ("gui: Run and Crouch buttons", 'Run: OFF' in mod and 'Run: ON' in mod and 'Crouch: OFF' in mod and 'Crouch: ON' in mod and "setRunMode(not runMode)" in mod and "setCrouchMode(not crouchMode)" in mod),
    ("update: crouch speed reapplied each frame", "if runMode or crouchMode or cfg.allowWalk then applyRunSpeed(figure) end" in mod),
    ("update: crouch + run anim calls", "updateCrouchAnim(figure)" in mod and "updateRunAnim(figure)" in mod),
    ("exclusive toggles: run clears crouch, crouch clears run", "if runMode then crouchMode = false end" in mod and "if crouchMode then runMode = false end" in mod),
    ("crouch enter/idle/walk anim selection", "crouchenter" in mod and 'animCrouchIdle, "crouchidle"' in mod and 'animCrouchWalk, "crouchwalk"' in mod),
    ("syncCrouchUI hook assigned", "syncCrouchUI = function() updateCrouchBtn() end" in mod),
    ("destroy: run + crouch reset", "runMode = false; runBtn = nil\n\tcrouchMode = false; crouchBtn = nil; crouchEnterUntil = 0" in mod and "animDodge = nil; animDodge2 = nil; animRun = nil\n\tanimCrouch = nil; animCrouchIdle = nil; animCrouchWalk = nil" in mod),
    ("only one Run button and one Crouch button", mod.count('runButton.Text                   = "Run: OFF"') == 1 and mod.count('crouchButton.Text                   = "Crouch: OFF"') == 1),
]

out = []
out.append("local passed, failed = 0, 0\n")
out.append('local function ok(cond, msg)\n    if cond then passed = passed + 1; print("ok   " .. msg)\n    else failed = failed + 1; print("FAIL " .. msg) end\nend\n')
for name, val in checks:
    out.append('ok(%s, "%s")\n' % ("true" if val else "false", name.replace("\\", "\\\\").replace('"', '\\"')))
out.append("do\n")
out.append(r"""
local nowClock = 0
local os = { clock = function() return nowClock end }
local _G = {}
local Color3 = { fromRGB = function(r, g, b) return { r = r, g = g, b = b } end }
local state = "idle"
local botPlay = false
local locked = false
local cfg = { allowWalk = false }
local log = {}
local function startFresh(a)
    a.started = (a.started or 0) + 1
    a.weight = 1
end
local function setOnly(a, oneShot)
    log[#log + 1] = "only:" .. tostring(a and a.name or "nil")
    if a then
        a.weight = 1
        if oneShot then startFresh(a) end
    end
end
local function setState(s)
    state = s
    log[#log + 1] = "state:" .. s
end
local function fakeFig(moving)
    local hum = { WalkSpeed = 16, JumpPower = 50, AutoRotate = true, MoveDirection = { Magnitude = moving and 1 or 0 } }
    local fig = { FindFirstChildOfClass = function(self, cls) if cls == "Humanoid" then return hum end return nil end }
    return fig, hum
end
""")
out.append(move_code + "\n")
out.append(r"""
-- helpers available after the extracted SBRun/SBCrouch block
local function setupAnims()
    animRun = { name = "run", looped = false, track = { Time = 0.5 } }
    animCrouch = { name = "crouch", looped = false, track = { Time = 0.2 } }
    animCrouchIdle = { name = "crouchidle", looped = true, track = { Time = 1 } }
    animCrouchWalk = { name = "crouchwalk", looped = true, track = { Time = 1 } }
    runBtn = { Text = "Run: OFF", BackgroundTransparency = 0.7 }
    crouchBtn = { Text = "Crouch: OFF", BackgroundTransparency = 0.7 }
end
setupAnims()
cfg.allowWalk = false
state = "idle"

-- run on: speed 29 + button
local fig, hum = fakeFig(false)
_G._SBFigure = fig
setRunMode(true)
ok(runMode == true and crouchMode == false, "run on: runMode true, crouchMode false")
ok(hum.WalkSpeed == 29 and hum.JumpPower == 50 and hum.AutoRotate == true, "run on: WalkSpeed 29, JumpPower 50, AutoRotate true")
ok(runBtn.Text == "Run: ON" and crouchBtn.Text == "Crouch: OFF", "run on: Run button ON")

-- run anim only while moving
updateRunAnim(fig)
ok(state == "idle" and animRun.weight ~= 1, "run anim: still -> stays idle")
fig, hum = fakeFig(true)
_G._SBFigure = fig
updateRunAnim(fig)
ok(state == "run" and animRun.looped == true and animRun.weight == 1 and animRun.started == 1, "run anim: moving -> looped run anim")
updateRunAnim(fig)
ok(animRun.started == 1, "run anim: no restart while already running")
fig, hum = fakeFig(false)
_G._SBFigure = fig
updateRunAnim(fig)
ok(state == "idle", "run anim: stopped -> idle")

-- run off falls back to lock / allow walking
setRunMode(false)
ok(runMode == false and hum.WalkSpeed == 0 and hum.JumpPower == 0 and runBtn.Text == "Run: OFF", "run off: lock when allow walking is off")
cfg.allowWalk = true
setRunMode(false)
ok(hum.WalkSpeed == 16 and hum.JumpPower == 50, "run off: falls back to Allow walking 16")
setRunMode(true)
ok(hum.WalkSpeed == 29 and runBtn.Text == "Run: ON", "run on: 29 even with Allow walking on")
cfg.allowWalk = false
setRunMode(false)
ok(hum.WalkSpeed == 0, "run off: lock again")

-- crouch on: enter anim -> crouch idle -> crouch walk
setupAnims()
cfg.allowWalk = false
state = "idle"
nowClock = 0
fig, hum = fakeFig(false)
_G._SBFigure = fig
setCrouchMode(true)
ok(crouchMode == true and runMode == false, "crouch on: crouchMode true, runMode false")
ok(hum.WalkSpeed == 8 and hum.JumpPower == 0 and hum.AutoRotate == true, "crouch on: WalkSpeed 8, JumpPower 0, AutoRotate true")
ok(state == "crouchenter" and animCrouch.looped == false and animCrouch.weight == 1, "crouch on: enter anim plays one-shot")
ok(crouchBtn.Text == "Crouch: ON" and runBtn.Text == "Run: OFF", "crouch on: Crouch button ON")

updateCrouchAnim(fig)
ok(state == "crouchenter", "crouch enter: holds while enter anim is still playing")

nowClock = 5
updateCrouchAnim(fig)
ok(state == "crouchidle" and animCrouchIdle.looped == true and animCrouchIdle.weight == 1, "crouch still: loops crouch idle")

fig, hum = fakeFig(true)
_G._SBFigure = fig
applyRunSpeed(fig)
updateCrouchAnim(fig)
ok(state == "crouchwalk" and animCrouchWalk.looped == true and animCrouchWalk.weight == 1, "crouch moving: loops crouch walk")
ok(hum.WalkSpeed == 8, "crouch moving: WalkSpeed stays 8")

fig, hum = fakeFig(false)
_G._SBFigure = fig
updateCrouchAnim(fig)
ok(state == "crouchidle" and animCrouchIdle.weight == 1, "crouch stops: back to crouch idle")

setCrouchMode(false)
ok(crouchMode == false and state == "idle" and crouchBtn.Text == "Crouch: OFF", "crouch off: idle + button OFF")
ok(hum.WalkSpeed == 0, "crouch off: lock when allow walking is off")

-- only crouch.anim: loops as the crouch pose
setupAnims()
animCrouchIdle = nil
animCrouchWalk = nil
state = "idle"
fig, hum = fakeFig(false)
_G._SBFigure = fig
setCrouchMode(true)
ok(state == "crouch" and animCrouch.looped == true and animCrouch.weight == 1, "crouch only: crouch.anim loops as crouch pose")
fig, hum = fakeFig(true)
_G._SBFigure = fig
updateCrouchAnim(fig)
ok(state == "crouch", "crouch only: moving keeps crouch pose")
setCrouchMode(false)

-- only crouch idle/walk (no enter anim): picks immediately
setupAnims()
animCrouch = nil
state = "idle"
fig, hum = fakeFig(false)
_G._SBFigure = fig
setCrouchMode(true)
ok(state == "crouchidle" and animCrouchIdle.weight == 1, "no enter file: starts in crouch idle")
fig, hum = fakeFig(true)
_G._SBFigure = fig
updateCrouchAnim(fig)
ok(state == "crouchwalk" and animCrouchWalk.weight == 1, "no enter file: moving switches to crouch walk")
setCrouchMode(false)

-- mutual exclusion: Run then Crouch then Run
setupAnims()
state = "idle"
fig, hum = fakeFig(false)
_G._SBFigure = fig
setRunMode(true)
setCrouchMode(true)
ok(crouchMode == true and runMode == false and hum.WalkSpeed == 8, "crouch wins: run clears, speed 8")
ok(crouchBtn.Text == "Crouch: ON" and runBtn.Text == "Run: OFF", "crouch wins: buttons sync")
setRunMode(true)
ok(runMode == true and crouchMode == false and hum.WalkSpeed == 29, "run wins: crouch clears, speed 29")
ok(runBtn.Text == "Run: ON" and crouchBtn.Text == "Crouch: OFF", "run wins: buttons sync")
setRunMode(false)

-- crouch with no anim files: still moves at crouch speed and does not error
animCrouch = nil; animCrouchIdle = nil; animCrouchWalk = nil
state = "idle"
fig, hum = fakeFig(false)
_G._SBFigure = fig
local okCall = pcall(function() setCrouchMode(true) end)
ok(okCall and crouchMode == true and hum.WalkSpeed == 8, "crouch no anims: safe, still crouch speed")
local okAnim = pcall(function() updateCrouchAnim(fig) end)
ok(okAnim, "crouch no anims: updateCrouchAnim safe")
setCrouchMode(false)

cfg.allowWalk = true
crouchMode = true
applyRunSpeed(fig)
ok(hum.WalkSpeed == 8 and hum.JumpPower == 0, "crouch speed beats Allow walking while crouched")
crouchMode = false
cfg.allowWalk = false

print(string.format("run + crouch tests: %d passed, %d failed", passed, failed))
if failed > 0 then error("run + crouch tests failed") end
end
""")
Path(".build").mkdir(exist_ok=True)
Path(".build/test_move.lua").write_text("".join(out), encoding="utf-8")
print("wrote .build/test_move.lua", len("".join(out)), "chars")
