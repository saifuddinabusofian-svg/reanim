import sys
from pathlib import Path

mod = Path("modules/silly_billy.lua").read_text(encoding="utf-8")
reanim = Path("source/reanim.lua").read_text(encoding="utf-8")

# --- slices -----------------------------------------------------------------
i = mod.find("local ASSETS = {")
j = mod.find("local SONGS = {", i)
assert i >= 0 and j >= 0, "ASSETS block"
assets = mod[i:j].rstrip()

i = mod.find("local SONGS = {")
j = mod.find("\n", mod.find("local CHANCE_REANIMATED", i))
assert i >= 0 and j >= 0, "SONGS block"
songs = mod[i:j]

i = mod.find("local function startFresh(anim)")
j = mod.find("local function releaseDir(dir)", i)
assert i >= 0 and j >= 0, "state block"
state_code = mod[i:j].rstrip()

i = mod.find("-- >>> SBAttack >>>")
j = mod.find("-- <<< SBAttack <<<")
assert i >= 0 and j >= 0, "SBAttack block"
attack_code = mod[i + len("-- >>> SBAttack >>>"):j].strip("\n")

i = mod.find("-- >>> SBDodge >>>")
j = mod.find("-- <<< SBDodge <<<")
assert i >= 0 and j >= 0, "SBDodge block"
dodge_code = mod[i + len("-- >>> SBDodge >>>"):j].strip("\n")

# the bot update block (same slice the dodge test uses)
i = mod.find("-- dodge (Bot Play only): at each dodge time")
i = mod.rfind("\n", 0, i) + 1
end_anchor = "\tlocal now = os.clock()\n\tfor _, a in ipairs(allAnims) do"
j = mod.find(end_anchor, i)
assert i >= 0 and j >= 0, "dodge update block"
block = mod[i:j].rstrip().split("\n")
assert block[-1].strip() == "end", "dodge block tail"
block_code = "\n".join(ln[1:] if ln.startswith("\t") else ln for ln in block[:-1])

m_assets = mod[mod.find("m.Assets = {"):mod.find("m.Config = function")]

checks = [
    ("module: attack anim in ASSETS", 'attack = "attack.anim"' in mod),
    ("module: box UP/Down/Left/Right + idle box in ASSETS",
     'idle  = "idle box.anim"' in mod and 'up    = "box UP.anim"' in mod
     and 'down  = "box Down.anim"' in mod and 'left  = "box Left.anim"' in mod
     and 'right = "box Right.anim"' in mod),
    ("module: box songs are boxing match, ballin, sporting reanim",
     '["im-boxing-match-man"] = true' in mod and '["im-ballin-bro"] = true' in mod
     and '["sporting-hard-reanim"] = true' in mod),
    ("module: attack + box anims stay out of m.Assets",
     "attack" not in m_assets.lower() and "box" not in m_assets.lower()),
    ("module: attack + box anims loaded in m.Init",
     'animAttack = findBoxAnim("attack")' in mod
     and 'animBox.idle  = findBoxAnim("idle")' in mod
     and 'animBox.right = findBoxAnim("right")' in mod),
    ("module: attack + box anims in allAnims",
     "animAttack, animBox.idle, animBox.up, animBox.down, animBox.left, animBox.right," in mod),
    ("module: box anims used by normalAnim + pickAnim",
     "local b = animBox[dir]" in mod and mod.count("local b = animBox[dir]") == 2),
    ("module: idle uses idle box in box songs",
     "if boxSongActive() and animBox.idle then idleAnim = animBox.idle end" in mod),
    ("module: punch notes play attack anim in bot play",
     "if animAttack and attackKind(n.kind) then" in mod and "forcePlay(animAttack, true)" in mod),
    ("module: attack anim loops on a held punch note",
     "lockedAnim = animAttack" in mod and "animAttack.looped = true" in mod),
    ("module: destroy clears attack + box anims",
     "animAttack = nil\n\tanimBox = { idle = nil, up = nil, down = nil, left = nil, right = nil }" in mod),
    ("module: song change refreshes the idle pose",
     'if not botPlay then setState("idle") end' in mod),
    ("module: dropdown is a ScrollingFrame",
     'Instance.new("ScrollingFrame")' in mod and "frame.ScrollingEnabled      = true" in mod),
    ("module: dropdown caps height and scrolls the rest",
     "local LIST_MAX_ROWS = 6" in mod and "frame.CanvasSize            = UDim2.new(0, 0, 0, contentH)" in mod),
    ("module: dropdown rows use a UIListLayout",
     'Instance.new("UIListLayout")' in mod and "row.LayoutOrder            = i" in mod),
    ("module: dropdown clamps to the screen width",
     "listW = math.min(boxW, viewW - 8)" in mod),
]

out = []
out.append("""local passed, failed = 0, 0
local function ok(cond, msg)
\tif cond then passed = passed + 1; print("ok   " .. msg)
\telse failed = failed + 1; print("FAIL " .. msg) end
end
local __roll = 0.75
local __math = {}
for k, v in pairs(math) do __math[k] = v end
__math.random = function() return __roll end
local math = __math
local AnimLib = {}
""")
for name, val in checks:
    out.append('ok(%s, %s)\n' % ("true" if val else "false", '"' + name.replace('\\', '\\\\').replace('"', '\\"') + '"'))

out.append(assets + "\n" + songs + "\n")

# ---- part 1: boxSongActive / pickAnim / normalAnim / setState ---------------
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
local animIdle = { name = "Idle", weight = 0 }
local animRight = { name = "BoyRight", weight = 0 }
local animLeft = { name = "BoyLeft", weight = 0 }
local animUp = { name = "BoyUp", weight = 0 }
local animDown = { name = "BoyDown", weight = 0 }
local animReanim = {
\tright = { name = "ReRight", weight = 0 },
\tleft  = { name = "ReLeft", weight = 0 },
\tup    = { name = "ReUp", weight = 0 },
\tdown  = { name = "ReDown", weight = 0 },
}
local animBox = {
\tidle  = { name = "BoxIdle", weight = 0 },
\tup    = { name = "BoxUp", weight = 0 },
\tdown  = { name = "BoxDown", weight = 0 },
\tleft  = { name = "BoxLeft", weight = 0 },
\tright = { name = "BoxRight", weight = 0 },
}
""")
out.append(state_code + "\n")
out.append("""
for _, a in ipairs({ animIdle, animRight, animLeft, animUp, animDown,
\tanimReanim.right, animReanim.left, animReanim.up, animReanim.down,
\tanimBox.idle, animBox.up, animBox.down, animBox.left, animBox.right }) do
\ttable.insert(allAnims, a)
end

local function songIndex(chart)
\tfor i, s in ipairs(SONGS) do
\t\tif s.chart == chart then return i end
\tend
\treturn nil
end

ok(songIndex("im-boxing-match-man.json") ~= nil, "song list has boxing match")
ok(songIndex("im-ballin-bro.json") ~= nil, "song list has ballin")
ok(songIndex("sporting-hard-reanim.json") ~= nil, "song list has sporting reanim")
ok(songIndex("sporting-hard.json") ~= nil, "song list still has plain sporting")

currentSong = songIndex("im-boxing-match-man.json")
ok(boxSongActive() == true, "boxing match -> box set active")
ok(pickAnim("up") == animBox.up, "boxing match: up -> box UP")
ok(pickAnim("down") == animBox.down, "boxing match: down -> box Down")
ok(pickAnim("right") == animBox.right, "boxing match: right -> box Right")
ok(pickAnim("left") == animBox.left, "boxing match: left -> box Left")
__roll = 0.05
ok(pickAnim("up") == animBox.up, "box song: no reanimated roll, box UP stays")
__roll = 0.75

currentSong = songIndex("im-ballin-bro.json")
ok(boxSongActive() == true and pickAnim("down") == animBox.down, "ballin -> box set")
currentSong = songIndex("sporting-hard-reanim.json")
ok(boxSongActive() == true and pickAnim("left") == animBox.left, "sporting reanim -> box set")

currentSong = songIndex("sporting-hard.json")
ok(boxSongActive() == false, "plain sporting -> not a box song")
__roll = 0.05
ok(pickAnim("up") == animReanim.up, "non-box song: still rolls reanimated")
__roll = 0.9
ok(pickAnim("up") == animUp, "non-box song: high roll -> boy up")
__roll = 0.75

currentSong = songIndex("mathismath.json")
ok(boxSongActive() == false and pickAnim("left") == animLeft, "Fpe song -> boy left")

-- one box anim missing: that direction falls back to the boy anim
currentSong = songIndex("im-ballin-bro.json")
local keep = animBox.up
animBox.up = nil
__roll = 0.9
ok(normalAnim("up") == animUp, "missing box UP: falls back to boy up")
__roll = 0.05
ok(pickAnim("up") == animReanim.up, "missing box UP: reanimated roll still applies")
animBox.up = keep
__roll = 0.75
ok(normalAnim("up") == animBox.up, "box UP back -> box UP again")

-- idle pose follows the selected song
currentSong = songIndex("im-boxing-match-man.json")
setState("idle")
ok(animBox.idle.weight == 1 and animIdle.weight == 0, "idle in a box song -> idle box")
currentSong = songIndex("mathismath.json")
setState("idle")
ok(animIdle.weight == 1 and animBox.idle.weight == 0, "idle outside box songs -> boy idle")
currentSong = songIndex("sporting-hard-reanim.json")
setState("down")
ok(pressAnim == animBox.down and animBox.down.weight == 1, "pressed down in sporting reanim -> box Down")
currentSong = songIndex("mathismath.json")
setState("down")
ok(pressAnim == animDown and animDown.weight == 1, "pressed down in Fpe -> boy down")
print("box anim tests done")
end
""")

# ---- part 2: attackKind -----------------------------------------------------
out.append("\ndo\n" + attack_code + "\n" + """
for _, k in ipairs({ "Blue Serious Punch", "Orange Normal Punch", "White Normal Punch",
\t"Blue Normal Punch", "Kill Blue", "Fake Kill Blue", "PUNCH" }) do
\tok(attackKind(k) == true, "attack kind: " .. k)
end
for _, k in ipairs({ "glove", "dodge note", "hex note", "bf note", "normal", "", false }) do
\tok(attackKind(k) == false, "not an attack kind: " .. tostring(k))
end
print("attack kind tests done")
end
""")

# ---- part 3: bot play update with attack notes ------------------------------
out.append("""
do
-- >>> SBDodge >>>
""")
out.append(dodge_code + "\n")
out.append("""
-- SBAttack helper (attackKind)
""")
out.append(attack_code + "\n")
out.append(r"""
animDodge = { name = "DodgeAnim", looped = false }
animDodge2 = { name = "DodgeAnim2", looped = false }
animAttack = { name = "AttackAnim", looped = false }
dodgeHoldMs = 400
dodgeHoldMs2 = 550

local botNotes, botIndex, botDodges, botDodgeIndex, nowMs
local NOTE_DIRS = { "left", "down", "up", "right" }
local locked, lockedAnim, pressAnim, botHoldUntil = false, nil, nil, nil
local log = {}
local function botRelease()
	if locked then
		locked = false
		if lockedAnim then lockedAnim.looped = false end
		lockedAnim = nil
	end
	pressAnim = nil
	botHoldUntil = nil
end
local function setState(s)
	table.insert(log, "state:" .. tostring(s))
	if s ~= "idle" and s ~= "none" then pressAnim = { name = "Dir:" .. s, looped = false } end
end
local function forcePlay(anim, oneShot)
	table.insert(log, "play:" .. tostring(anim and anim.name or anim))
end
local function botTick(ms)
	nowMs = ms
	log = {}
""")
out.append(block_code)
out.append(r"""
	return log
end

local function resetRun(notes, dodges)
	__roll = 0.75
	botNotes = notes
	botIndex = 1
	botDodges = dodges or {}
	botDodgeIndex = 1
	dodgeHoldMs = 400
	dodgeHoldMs2 = 550
	animDodge = { name = "DodgeAnim", looped = false }
	animDodge2 = { name = "DodgeAnim2", looped = false }
	animAttack = { name = "AttackAnim", looped = false }
	locked = false
	lockedAnim = nil
	botHoldUntil = nil
	pressAnim = nil
	log = {}
end

-- punch note plays attack.anim instead of the direction pose
resetRun({
	{ time = 100, col = 0, sustain = 0, kind = "Blue Serious Punch" },
	{ time = 400, col = 1, sustain = 0 },
})
local l = botTick(100)
ok(#l == 1 and l[1] == "play:AttackAnim", "punch note -> attack.anim (no direction pose)")
ok(locked == false and animAttack.looped == false, "one-shot punch does not lock")
l = botTick(400)
ok(#l == 1 and l[1] == "state:down", "next plain note still plays its direction")

-- every punch kind hits attack.anim
for _, kind in ipairs({ "Orange Normal Punch", "Kill Blue", "Fake Kill Blue", "White Normal Punch" }) do
	resetRun({ { time = 200, col = 2, sustain = 0, kind = kind } })
	l = botTick(200)
	ok(#l == 1 and l[1] == "play:AttackAnim", kind .. " -> attack.anim")
end

-- non-punch kinds keep the direction pose
for _, kind in ipairs({ "glove", "dodge note", "normal", "hex note" }) do
	resetRun({ { time = 200, col = 2, sustain = 0, kind = kind } })
	l = botTick(200)
	ok(#l == 1 and l[1] == "state:up", kind .. " -> direction pose, no attack")
end

-- held punch note: attack loops for the sustain, then the hold ends
resetRun({
	{ time = 500, col = 2, sustain = 800, kind = "Orange Normal Punch" },
}, {})
l = botTick(500)
ok(#l == 1 and l[1] == "play:AttackAnim", "held punch -> attack.anim")
ok(locked == true and lockedAnim == animAttack and animAttack.looped == true, "held punch locks + loops attack")
ok(botHoldUntil == 1300, "held punch holds until 1300")
l = botTick(1299)
ok(#l == 0 and locked == true, "attack hold still running at 1299")
l = botTick(1300)
ok(#l == 1 and l[1] == "state:idle" and locked == false, "attack hold ends at 1300")
ok(animAttack.looped == false, "attack loop stops when the hold ends")

-- a chart note during the attack hold interrupts it (same as a direction sustain)
resetRun({
	{ time = 500, col = 2, sustain = 800, kind = "Orange Normal Punch" },
	{ time = 900, col = 0, sustain = 0 },
}, {})
l = botTick(500)
ok(#l == 1 and l[1] == "play:AttackAnim" and locked == true, "held punch starts the attack hold")
l = botTick(900)
ok(#l == 1 and l[1] == "state:left" and locked == false, "note inside the attack hold interrupts it with its direction")
ok(animAttack.looped == false and botHoldUntil == nil, "interrupt clears the attack hold")
l = botTick(1300)
ok(#l == 0, "no idle after an interrupted hold")

-- no attack anim loaded: punch notes fall back to the direction pose
resetRun({ { time = 200, col = 3, sustain = 0, kind = "Blue Serious Punch" } })
animAttack = nil
l = botTick(200)
ok(#l == 1 and l[1] == "state:right", "attack anim missing -> punch note plays its direction")

-- attack does not fire during a dodge hold (dodge wins)
resetRun({
	{ time = 400, col = 0, sustain = 0, kind = "Blue Serious Punch" },
}, { 300 })
l = botTick(300)
ok(#l == 1 and l[1] == "play:DodgeAnim", "dodge plays first")
l = botTick(400)
ok(#l == 0 and botIndex == 2, "punch note inside the dodge hold is skipped")

-- a punch note interrupts a running sustain
resetRun({
	{ time = 100, col = 0, sustain = 1000 },
	{ time = 300, col = 1, sustain = 0, kind = "Kill Blue" },
})
l = botTick(100)
ok(#l == 1 and l[1] == "state:left" and botHoldUntil == 1100, "sustain holds until 1100")
l = botTick(300)
ok(#l == 1 and l[1] == "play:AttackAnim" and locked == false, "punch interrupts the sustain with attack.anim")

print(string.format("box tests: %d passed, %d failed", passed, failed))
if failed > 0 then error("box tests failed") end
end
""")

Path(".build").mkdir(exist_ok=True)
Path(".build/test_box.lua").write_text("".join(out), encoding="utf-8")
print("wrote .build/test_box.lua", sum(len(x) for x in out), "chars")
