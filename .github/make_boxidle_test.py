import sys
from pathlib import Path

NL = chr(10)

mod = Path("modules/silly_billy.lua").read_text(encoding="utf-8")
reanim = Path("source/reanim.lua").read_text(encoding="utf-8")

i = mod.find("local function startFresh(anim)")
j = mod.find("local function releaseDir(dir)", i)
if i < 0 or j < 0:
    sys.exit("state block not found")
state_code = mod[i:j].rstrip()

i = mod.find("local ASSETS = {")
j = mod.find("local SONGS = {", i)
if i < 0 or j < 0:
    sys.exit("ASSETS block not found")
assets = mod[i:j].rstrip()

i = mod.find("local SONGS = {")
j = mod.find(NL, mod.find("local CHANCE_REANIMATED", i))
if i < 0 or j < 0:
    sys.exit("SONGS block not found")
songs = mod[i:j]

idle_pos = mod.find('if newState == "idle" then')
loop_pos = mod.find("idleAnim.looped = true")
fresh_pos = mod.find("startFresh(idleAnim)")
release_pos = mod.find("local function releaseDir(dir)")

checks = [
    ("module: idle anim looped + clock restarted in setState",
     "idleAnim.looped = true" in mod and "startFresh(idleAnim)" in mod),
    ("module: idle loop code sits in the setState idle branch",
     idle_pos >= 0 and idle_pos < loop_pos < fresh_pos < release_pos),
    ("module: idle box loads looped in m.Init",
     'animBox.idle  = findBoxAnim("idle")' in mod
     and "if animBox.idle then animBox.idle.looped = true end" in mod),
    ("module: idle box still picked only for box songs",
     "if boxSongActive() and animBox.idle then idleAnim = animBox.idle end" in mod),
    ("module: botStart refreshes the idle pose for the selected song",
     'botRelease()' + NL + '\tsetState("idle")' + NL + '\tbotBlocks = nil' in mod),
    ("reanim: Animator wraps time only when looped",
     "if looped then" in reanim and "t = t % track.Time" in reanim),
]

out = []
out.append("local passed, failed = 0, 0" + NL)
out.append("local function ok(cond, msg)" + NL)
out.append('    if cond then passed = passed + 1; print("ok   " .. msg)' + NL)
out.append('    else failed = failed + 1; print("FAIL " .. msg) end' + NL)
out.append("end" + NL)
for name, val in checks:
    out.append('ok(%s, "%s")' % ("true" if val else "false", name) + NL)

out.append(assets + NL + songs + NL)

out.append("""
do
local allAnims = {}
local animStart = {}
local waitingIdle = false
local idleTimer = 0
local state = "none"
local locked = false
local pressDir, pressTime, pressAnim = nil, 0, nil
local heldDir = nil
local LONG_PRESS_TIME = 0.35
local animIdle = { name = "Idle", weight = 0, looped = true }
local animRight = { name = "BoyRight", weight = 0 }
local animLeft = { name = "BoyLeft", weight = 0 }
local animUp = { name = "BoyUp", weight = 0 }
local animDown = { name = "BoyDown", weight = 0 }
local animReanim = {
    right = { name = "ReRight", weight = 0 },
    left  = { name = "ReLeft", weight = 0 },
    up    = { name = "ReUp", weight = 0 },
    down  = { name = "ReDown", weight = 0 },
}
local animBox = {
    idle  = { name = "BoxIdle", weight = 0, looped = false },
    up    = { name = "BoxUp", weight = 0 },
    down  = { name = "BoxDown", weight = 0 },
    left  = { name = "BoxLeft", weight = 0 },
    right = { name = "BoxRight", weight = 0 },
}
""")
out.append(state_code + NL)
out.append("""
for _, a in ipairs({ animIdle, animRight, animLeft, animUp, animDown,
    animReanim.right, animReanim.left, animReanim.up, animReanim.down,
    animBox.idle, animBox.up, animBox.down, animBox.left, animBox.right }) do
    table.insert(allAnims, a)
end

local function songIndex(chart)
    for i, s in ipairs(SONGS) do
        if s.chart == chart then return i end
    end
    return nil
end

-- idle box was loaded as a one-shot; entering idle in a box song must loop it
-- and restart its clock from frame 0
currentSong = songIndex("im-boxing-match-man.json")
animStart[animBox.idle] = 1
local before = os.clock()
setState("idle")
ok(animBox.idle.weight == 1 and animIdle.weight == 0, "box song idle -> idle box anim")
ok(animBox.idle.looped == true, "idle box is looped")
ok(animStart[animBox.idle] ~= nil and animStart[animBox.idle] >= before, "idle box clock restarted from frame 0")

-- non-box song: boy idle (looped) also restarts from its first frame
animStart[animIdle] = 1
currentSong = songIndex("mathismath.json")
before = os.clock()
setState("idle")
ok(animIdle.weight == 1 and animBox.idle.weight == 0, "non-box song idle -> boy idle")
ok(animIdle.looped == true and animStart[animIdle] >= before, "boy idle looped + clock restarted")

-- switching box songs restarts the idle box again
animStart[animBox.idle] = 1
currentSong = songIndex("sporting-hard-reanim.json")
before = os.clock()
setState("idle")
ok(animBox.idle.weight == 1 and animStart[animBox.idle] >= before, "sporting reanim idle -> idle box restarted")

-- same wrap the Animator uses: a non-looped anim never wraps, so an elapsed
-- time past the track's length sits on the last keyframe
local function stepTime(looped, elapsed, dur)
    if looped then elapsed = elapsed % dur end
    return elapsed
end
ok(stepTime(false, 30, 0.6) > 0.6, "one-shot idle box: stale clock lands past the last keyframe")
ok(stepTime(true, 30, 0.6) < 0.6, "looped idle box: stale clock wraps back inside the track")

print(string.format("box idle tests: %d passed, %d failed", passed, failed))
if failed > 0 then error("box idle tests failed") end
end
""")

Path(".build").mkdir(exist_ok=True)
Path(".build/test_boxidle.lua").write_text("".join(out), encoding="utf-8")
print("wrote .build/test_boxidle.lua", sum(len(x) for x in out), "chars")
