import sys
from pathlib import Path

NL = chr(10)
TAB = chr(9)

mod = Path("modules/silly_billy.lua").read_text(encoding="utf-8")
reanim = Path("source/reanim.lua").read_text(encoding="utf-8")

# --- slices -----------------------------------------------------------------
i = mod.find("local ASSETS = {")
j = mod.find("local SONGS = {", i)
assert i >= 0 and j >= 0, "ASSETS block"
assets = mod[i:j].rstrip()

i = mod.find("local SONGS = {")
j = mod.find(NL, mod.find("local CHANCE_REANIMATED", i))
assert i >= 0 and j >= 0, "SONGS block"
songs = mod[i:j]

i = mod.find("local function startFresh(anim)")
j = mod.find("local function releaseDir(dir)", i)
assert i >= 0 and j >= 0, "state block"
state_code = mod[i:j].rstrip()

i = mod.find("-- >>> SBAttack >>>")
j = mod.find("-- <<< SBAttack <<<")
assert i >= 0 and j >= 0, "SBAttack block"
attack_code = mod[i + len("-- >>> SBAttack >>>"):j].strip(NL)

i = mod.find("-- >>> SBDodge >>>")
j = mod.find("-- <<< SBDodge <<<")
assert i >= 0 and j >= 0, "SBDodge block"
dodge_code = mod[i + len("-- >>> SBDodge >>>"):j].strip(NL)

# the bot update block (same slice the dodge test uses)
i = mod.find("-- dodge (Bot Play only): at each dodge time")
i = mod.rfind(NL, 0, i) + 1
end_anchor = TAB + "local now = os.clock()" + NL + TAB + "for _, a in ipairs(allAnims) do"
j = mod.find(end_anchor, i)
assert i >= 0 and j >= 0, "dodge update block"
block = mod[i:j].rstrip().split(NL)
assert block[-1].strip() == "end", "dodge block tail"
block_code = NL.join(ln[1:] if ln.startswith(TAB) else ln for ln in block[:-1])

i = mod.find("-- >>> SBBlock >>>")
j = mod.find("-- <<< SBBlock <<<", i)
assert i >= 0 and j >= 0, "SBBlock block"
sbblock = mod[i + len("-- >>> SBBlock >>>"):j].strip(NL)

m_assets = mod[mod.find("m.Assets = {"):mod.find("m.Config = function")]

checks = [
    ("module: attack + box attack anims in ASSETS",
     'attack = "attack.anim"' in mod and 'boxattack = "box attack.anim"' in mod),
    ("module: box UP/Down/Left/Right + idle box in ASSETS",
     'idle  = "idle box.anim"' in mod and 'up    = "box UP.anim"' in mod
     and 'down  = "box Down.anim"' in mod and 'left  = "box Left.anim"' in mod
     and 'right = "box Right.anim"' in mod),
    ("module: box songs are boxing match, ballin, sporting reanim",
     '["im-boxing-match-man"] = true' in mod and '["im-ballin-bro"] = true' in mod
     and '["sporting-hard-reanim"] = true' in mod),
    ("module: box songs include immortal + king hit",
     '["immortal-voiid"] = true' in mod and '["king hit-voiid"] = true' in mod),
    ("module: attack + box anims stay out of m.Assets",
     "attack" not in m_assets.lower() and "box" not in m_assets.lower()),
    ("module: attack + box anims loaded in m.Init",
     'animAttack = findBoxAnim("attack")' in mod
     and 'animBoxAttack = findBoxAnim("boxattack")' in mod
     and 'animBox.idle  = findBoxAnim("idle")' in mod
     and 'animBox.right = findBoxAnim("right")' in mod),
    ("module: attack + box anims in allAnims",
     "animAttack, animBox.idle, animBox.up, animBox.down, animBox.left, animBox.right, animBoxAttack," in mod),
    ("module: box anims used by normalAnim + pickAnim",
     "local b = animBox[dir]" in mod and mod.count("local b = animBox[dir]") == 2),
    ("module: idle uses idle box in box songs",
     "if boxSongActive() and animBox.idle then idleAnim = animBox.idle end" in mod),
    ("module: punch notes pick box attack on box songs, attack otherwise",
     "local atkAnim = animAttack" in mod
     and "if animBoxAttack and boxSongActive() then atkAnim = animBoxAttack end" in mod
     and "forcePlay(atkAnim, true)" in mod),
    ("module: attack anim loops on a held punch note",
     "lockedAnim = atkAnim" in mod and "atkAnim.looped = true" in mod),
    ("module: destroy clears attack + box anims",
     """animAttack = nil
	animBox = { idle = nil, up = nil, down = nil, left = nil, right = nil }
	animBoxAttack = nil""" in mod),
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
	if cond then passed = passed + 1; print("ok   " .. msg)
	else failed = failed + 1; print("FAIL " .. msg) end
end
local __roll = 0.75
local __math = {}
for k, v in pairs(math) do __math[k] = v end
__math.random = function() return __roll end
local math = __math
local AnimLib = {}
""")
for name, val in checks:
    out.append('ok(%s, "%s")' % ("true" if val else "false", name) + NL)

out.append(assets + NL + songs + NL)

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
	right = { name = "ReRight", weight = 0 },
	left  = { name = "ReLeft", weight = 0 },
	up    = { name = "ReUp", weight = 0 },
	down  = { name = "ReDown", weight = 0 },
}
local animBox = {
	idle  = { name = "BoxIdle", weight = 0 },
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
currentSong = songIndex("Immortal-Voiid.json")
ok(boxSongActive() == true and pickAnim("up") == animBox.up and pickAnim("down") == animBox.down, "immortal -> box set")
ok(songIndex("King Hit-Voiid.json") ~= nil, "song list has king hit")
currentSong = songIndex("King Hit-Voiid.json")
ok(boxSongActive() == true and pickAnim("right") == animBox.right and pickAnim("left") == animBox.left, "king hit -> box set")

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
out.append(NL + "do" + NL + attack_code + NL + """
for _, k in ipairs({ "Blue Serious Punch", "Orange Normal Punch", "White Normal Punch",
	"Blue Normal Punch", "Kill Blue", "Fake Kill Blue", "PUNCH" }) do
	ok(attackKind(k) == true, "attack kind: " .. k)
end
for _, k in ipairs({ "glove", "dodge note", "hex note", "bf note", "normal", "", false }) do
	ok(attackKind(k) == false, "not an attack kind: " .. tostring(k))
end
print("attack kind tests done")
end
""")

# ---- part 3: bot play update with attack notes ------------------------------
out.append(NL + "do" + NL + "-- >>> SBDodge >>>" + NL)
out.append(dodge_code + NL)
out.append("-- SBAttack helper (attackKind)" + NL)
out.append(attack_code + NL)
out.append("""animDodge = { name = "DodgeAnim", looped = false }
animDodge2 = { name = "DodgeAnim2", looped = false }
animAttack = { name = "AttackAnim", looped = false }
animBoxAttack = { name = "BoxAttackAnim", looped = false }
dodgeHoldMs = 400
dodgeHoldMs2 = 550

local botNotes, botIndex, botDodges, botDodgeIndex, nowMs
local NOTE_DIRS = { "left", "down", "up", "right" }
local PRIO_BLOCK, PRIO_NOTE, PRIO_ALT, PRIO_ATTACK, PRIO_DODGE = 1, 2, 3, 4, 5
local locked, lockedAnim, lockedPrio, pressAnim, botHoldUntil = false, nil, 0, nil, nil
local log = {}
local __boxSong = false
local function boxSongActive() return __boxSong end
local function botRelease()
	if locked then
		locked = false
		if lockedAnim then lockedAnim.looped = false end
		lockedAnim = nil
	lockedPrio = 0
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
out.append(sbblock + NL)
out.append(block_code)
out.append("""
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
	animBoxAttack = { name = "BoxAttackAnim", looped = false }
	__boxSong = false
	locked = false
	lockedAnim = nil
	lockedPrio = 0
	botHoldUntil = nil
	pressAnim = nil
	log = {}
end

-- punch note plays attack.anim instead of the direction pose (non-box song)
resetRun({
	{ time = 100, col = 0, sustain = 0, kind = "Blue Serious Punch" },
	{ time = 400, col = 1, sustain = 0 },
})
local l = botTick(100)
ok(#l == 1 and l[1] == "play:AttackAnim", "punch note -> attack.anim (no direction pose)")
ok(locked == true and lockedAnim == animAttack and lockedPrio == PRIO_ATTACK, "one-shot punch locks attack (higher priority plays its full anim)")
ok(animAttack.looped == false and botHoldUntil == 500, "one-shot punch holds for its clip length (400 ms fallback)")
l = botTick(400)
ok(#l == 0 and botIndex == 3 and locked == true, "plain note inside the attack lock is skipped (lower priority)")
l = botTick(500)
ok(#l == 1 and l[1] == "state:idle" and locked == false, "attack lock ends at 500")

-- every punch kind hits attack.anim outside box songs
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

-- a chart note inside the attack hold is skipped (attack is higher priority)
resetRun({
	{ time = 500, col = 2, sustain = 800, kind = "Orange Normal Punch" },
	{ time = 900, col = 0, sustain = 0 },
}, {})
l = botTick(500)
ok(#l == 1 and l[1] == "play:AttackAnim" and locked == true, "held punch starts the attack hold")
l = botTick(900)
ok(#l == 0 and botIndex == 3 and locked == true, "note inside the attack hold is skipped")
ok(animAttack.looped == true and botHoldUntil == 1300, "attack hold keeps running through the skipped note")
l = botTick(1300)
ok(#l == 1 and l[1] == "state:idle" and locked == false, "attack hold ends at 1300")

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
ok(#l == 1 and l[1] == "play:AttackAnim" and locked == true and lockedPrio == PRIO_ATTACK and botHoldUntil == 700, "punch interrupts the sustain with attack.anim and locks for its full length")

-- box songs: punch notes play box attack.anim, not attack.anim
resetRun({
	{ time = 100, col = 0, sustain = 0, kind = "Blue Serious Punch" },
	{ time = 400, col = 1, sustain = 0 },
})
__boxSong = true
local lb = botTick(100)
ok(#lb == 1 and lb[1] == "play:BoxAttackAnim", "box song punch -> box attack.anim (no direction pose)")
ok(locked == true and lockedAnim == animBoxAttack and lockedPrio == PRIO_ATTACK, "one-shot box punch locks box attack (full anim length)")
ok(animAttack.looped == false and animBoxAttack.looped == false and botHoldUntil == 500, "box attack holds for its clip length (400 ms fallback)")
lb = botTick(400)
ok(#lb == 0 and botIndex == 3 and locked == true, "plain note inside the box attack lock is skipped")
lb = botTick(500)
ok(#lb == 1 and lb[1] == "state:idle" and locked == false, "box attack lock ends at 500")

-- every punch kind on a box song hits box attack.anim
for _, kind in ipairs({ "Orange Normal Punch", "Kill Blue", "Fake Kill Blue", "White Normal Punch" }) do
	resetRun({ { time = 200, col = 2, sustain = 0, kind = kind } })
	__boxSong = true
	lb = botTick(200)
	ok(#lb == 1 and lb[1] == "play:BoxAttackAnim", kind .. " on box song -> box attack.anim")
end

-- held punch on a box song: box attack loops for the sustain
resetRun({
	{ time = 500, col = 2, sustain = 800, kind = "Orange Normal Punch" },
}, {})
__boxSong = true
lb = botTick(500)
ok(#lb == 1 and lb[1] == "play:BoxAttackAnim", "held box punch -> box attack.anim")
ok(locked == true and lockedAnim == animBoxAttack and animBoxAttack.looped == true, "held box punch locks + loops box attack")
ok(botHoldUntil == 1300, "held box punch holds until 1300")
lb = botTick(1299)
ok(#lb == 0 and locked == true, "box attack hold still running at 1299")
lb = botTick(1300)
ok(#lb == 1 and lb[1] == "state:idle" and locked == false, "box attack hold ends at 1300")
ok(animBoxAttack.looped == false, "box attack loop stops when the hold ends")

-- box attack missing on a box song: falls back to attack.anim
resetRun({ { time = 200, col = 0, sustain = 0, kind = "Blue Serious Punch" } })
__boxSong = true
animBoxAttack = nil
lb = botTick(200)
ok(#lb == 1 and lb[1] == "play:AttackAnim", "box attack missing -> attack.anim fallback")

-- non-box song: punch notes use attack.anim even when box attack is loaded
resetRun({ { time = 200, col = 1, sustain = 0, kind = "Kill Blue" } })
__boxSong = false
lb = botTick(200)
ok(#lb == 1 and lb[1] == "play:AttackAnim", "non-box song punch -> attack.anim")

-- both attack anims missing: direction pose
resetRun({ { time = 200, col = 2, sustain = 0, kind = "Orange Normal Punch" } })
__boxSong = true
animBoxAttack = nil
animAttack = nil
lb = botTick(200)
ok(#lb == 1 and lb[1] == "state:up", "both attack anims missing -> direction pose")

-- dodge still wins over a box punch
resetRun({
	{ time = 400, col = 0, sustain = 0, kind = "Blue Serious Punch" },
}, { 300 })
__boxSong = true
lb = botTick(300)
ok(#lb == 1 and lb[1] == "play:DodgeAnim", "dodge plays first on a box song")
lb = botTick(400)
ok(#lb == 0 and botIndex == 2, "box punch inside the dodge hold is skipped")

print(string.format("box tests: %d passed, %d failed", passed, failed))
if failed > 0 then error("box tests failed") end
end
""")

Path(".build").mkdir(exist_ok=True)
Path(".build/test_box.lua").write_text("".join(out), encoding="utf-8")
print("wrote .build/test_box.lua", sum(len(x) for x in out), "chars")
