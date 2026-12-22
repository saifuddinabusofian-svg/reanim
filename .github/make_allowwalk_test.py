
import sys
from pathlib import Path

NL = chr(10)
TAB = chr(9)

mod = Path("modules/silly_billy.lua").read_text(encoding="utf-8")


def between(src, a, b, name):
    i = src.find(a)
    if i < 0:
        sys.exit("missing anchor " + a + " (" + name + ")")
    j = src.find(b, i)
    if j < 0:
        sys.exit("missing end anchor " + b + " (" + name + ")")
    return src[i + len(a):j].strip(NL)


walk_code = between(mod, "-- >>> SBWalk >>>", "-- <<< SBWalk <<<", "SBWalk")

i = mod.find("m.Config = function(parent)")
j = mod.find("-- ── SERVICES", i)
if i < 0 or j < 0:
    sys.exit("config block not found")
config_code = mod[i:j].rstrip()

i = mod.find("\tif not cfg.allowWalk then" + NL + '\t\tlocal h = figure:FindFirstChildOfClass("Humanoid")')
j = mod.find("\tif botStatusClearAt", i)
if i < 0 or j < 0:
    sys.exit("update walk guard not found")
update_code = mod[i:j].rstrip()
update_code = NL.join(ln[1:] if ln.startswith(TAB) else ln for ln in update_code.split(NL))

checks = [
    ("module: Allow walking switch in bf from Fnf config",
     'Util_CreateSwitch(parent, "Allow walking", cfg.allowWalk)' in mod),
    ("module: cfg defaults allowWalk to false",
     "local cfg = { allowWalk = false }" in mod),
    ("module: switch flips cfg.allowWalk and applies right away",
     "cfg.allowWalk = v" in mod and "applyWalkLock()" in mod),
    ("module: SaveConfig saves allowWalk",
     "m.SaveConfig = function() return { allowWalk = cfg.allowWalk } end" in mod),
    ("module: LoadConfig reads allowWalk", "m.LoadConfig  = function(save)" in mod
     and 'type(save.allowWalk) == "boolean"' in mod),
    ("module: m.Init locks the humanoid through applyWalkLock",
     "if h then applyWalkLock(figure) end" in mod),
    ("module: m.Update only zeroes speeds while allowWalk is off",
     "if not cfg.allowWalk then" in mod),
    ("module: applyWalkLock restores normal movement when walking is allowed",
     "h.WalkSpeed = 16" in walk_code and "h.JumpPower = 50" in walk_code and "h.AutoRotate = true" in walk_code),
    ("module: applyWalkLock zeroes movement when walking is locked",
     "h.WalkSpeed = 0" in walk_code and "h.JumpPower = 0" in walk_code and "h.AutoRotate = false" in walk_code),
    ("module: m.Destroy still restores 16/50/true",
     "h.WalkSpeed = 16; h.JumpPower = 50; h.AutoRotate = true" in mod),
    ("module: only one Allow walking switch in the file",
     mod.count('Util_CreateSwitch(parent, "Allow walking", cfg.allowWalk)') == 1),
]

out = []
out.append("local passed, failed = 0, 0" + NL)
out.append("local function ok(cond, msg)" + NL)
out.append('    if cond then passed = passed + 1; print("ok   " .. msg)' + NL)
out.append('    else failed = failed + 1; print("FAIL " .. msg) end' + NL)
out.append("end" + NL)
for name, val in checks:
    out.append('ok(%s, "%s")' % ("true" if val else "false", name) + NL)

# ---- dynamic: walk helper + m.Config / SaveConfig / LoadConfig -------------
out.append(NL + "do" + NL)
out.append("local m = {}" + NL)
out.append("local CHANCE_REANIMATED = 0.4" + NL)
out.append("local switches = {}" + NL)
out.append("local _G = {}" + NL)
out.append("local texts = {}" + NL)
out.append("Enum = { TextXAlignment = { Center = 0, Left = 0 } }" + NL)
out.append("Util_CreateText = function(parent, text) table.insert(texts, text); return {} end" + NL)
out.append("Util_CreateSeparator = function(parent) end" + NL)
out.append("Util_CreateSwitch = function(parent, text, value)" + NL)
out.append("\tlocal sw = { text = text, value = value, fns = {} }" + NL)
out.append("\tsw.Changed = { Connect = function(self, fn) table.insert(sw.fns, fn); return { Disconnect = function() end } end }" + NL)
out.append("\tsw.flip = function(v) sw.value = v; for _, fn in ipairs(sw.fns) do fn(v) end end" + NL)
out.append("\ttable.insert(switches, sw)" + NL)
out.append("\treturn sw, {}" + NL)
out.append("end" + NL)
out.append(walk_code + NL)
out.append(config_code + NL)
out.append(r"""
local function fakeHum()
	return { WalkSpeed = 16, JumpPower = 50, AutoRotate = true }
end
local hum
local function fakeFig()
	return { FindFirstChildOfClass = function(self, cls) if cls == "Humanoid" then return hum end return nil end }
end

-- applyWalkLock: locked vs unlocked
hum = fakeHum()
_G._SBFigure = fakeFig()
cfg.allowWalk = false
applyWalkLock(_G._SBFigure)
ok(hum.WalkSpeed == 0 and hum.JumpPower == 0 and hum.AutoRotate == false, "walk off: humanoid frozen")

cfg.allowWalk = true
applyWalkLock(_G._SBFigure)
ok(hum.WalkSpeed == 16 and hum.JumpPower == 50 and hum.AutoRotate == true, "walk on: humanoid restored")

-- no arg -> uses _G._SBFigure
hum = fakeHum()
cfg.allowWalk = false
applyWalkLock()
ok(hum.WalkSpeed == 0 and hum.JumpPower == 0 and hum.AutoRotate == false, "no arg: locks _G._SBFigure")

-- nil figure safe
_G._SBFigure = nil
local okCall = pcall(applyWalkLock)
ok(okCall, "nil figure: no error")

-- config page: switch exists, starts off, flips cfg + humanoid live
switches = {}
hum = fakeHum()
_G._SBFigure = fakeFig()
cfg.allowWalk = false
m.Config({})
ok(#switches == 1 and switches[1].text == "Allow walking", "config page adds the Allow walking switch")
ok(#switches == 1 and switches[1].value == false, "switch starts off (default allowWalk false)")
ok(#texts == 2, "config page keeps its info text")

switches[1].flip(true)
ok(cfg.allowWalk == true, "flip on sets cfg.allowWalk")
ok(hum.WalkSpeed == 16 and hum.JumpPower == 50 and hum.AutoRotate == true, "flip on restores walking right away")

switches[1].flip(false)
ok(cfg.allowWalk == false, "flip off clears cfg.allowWalk")
ok(hum.WalkSpeed == 0 and hum.JumpPower == 0 and hum.AutoRotate == false, "flip off locks right away")

-- save / load
cfg.allowWalk = true
local saved = m.SaveConfig()
ok(type(saved) == "table" and saved.allowWalk == true, "SaveConfig stores allowWalk")
cfg.allowWalk = false
m.LoadConfig(saved)
ok(cfg.allowWalk == true, "LoadConfig restores allowWalk")
m.LoadConfig({ allowWalk = "yes" })
ok(cfg.allowWalk == true, "LoadConfig ignores non-boolean")
m.LoadConfig(nil)
ok(cfg.allowWalk == true, "LoadConfig nil safe")
m.LoadConfig({})
ok(cfg.allowWalk == true, "LoadConfig keeps value when key missing")

-- a fresh page reflects the saved value
switches = {}
m.Config({})
ok(#switches == 1 and switches[1].value == true, "config page opens with saved Allow walking state")

-- update guard block: zeroes while off, leaves alone while on
""" + NL)
out.append("local function updateGuard(figure)" + NL)
out.append(update_code + NL)
out.append("end" + NL)
out.append(r"""
cfg.allowWalk = false
hum = fakeHum()
updateGuard(fakeFig())
ok(hum.WalkSpeed == 0 and hum.JumpPower == 0, "update guard locks speeds when Allow walking is off")

cfg.allowWalk = true
hum = fakeHum()
updateGuard(fakeFig())
ok(hum.WalkSpeed == 16 and hum.JumpPower == 50, "update guard leaves walking alone when Allow walking is on")

print(string.format("allow walking tests: %d passed, %d failed", passed, failed))
if failed > 0 then error("allow walking tests failed") end
end
""")

Path(".build").mkdir(exist_ok=True)
Path(".build/test_allowwalk.lua").write_text("".join(out), encoding="utf-8")
print("wrote .build/test_allowwalk.lua", sum(len(x) for x in out), "chars")
