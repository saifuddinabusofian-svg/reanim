import sys
from pathlib import Path

mod_src = Path("modules/silly_billy.lua").read_text(encoding="utf-8")
reanim_src = Path("source/reanim.lua").read_text(encoding="utf-8")

# 1. ASSETS + DODGE_ANIMS from the module
i = mod_src.find("local ASSETS = {")
j = mod_src.find("local SONGS = {", i)
if i < 0 or j < 0:
    sys.exit("anchor: ASSETS block not found")
assets_code = mod_src[i:j].rstrip()

# 2. dodge schedule helpers
i = mod_src.find("-- >>> SBDodge >>>")
j = mod_src.find("-- <<< SBDodge <<<")
if i < 0 or j < 0:
    sys.exit("anchor: SBDodge block not found")
dodge_code = mod_src[i + len("-- >>> SBDodge >>>"):j].strip("\n")

# 3. the Bot Play dodge part of m.Update
i = mod_src.find("-- dodge (Bot Play only): play a dodge anim")
if i < 0:
    sys.exit("anchor: dodge update block not found")
i = mod_src.rfind("\n", 0, i) + 1
end_anchor = "\tlocal now = os.clock()\n\tfor _, a in ipairs(allAnims) do"
j = mod_src.find(end_anchor, i)
if j < 0:
    sys.exit("anchor: dodge update block end not found")
block = mod_src[i:j].rstrip()
lines = block.split("\n")
if lines[-1].strip() != "end":
    sys.exit("unexpected dodge block tail: " + repr(lines[-1]))
lines = lines[:-1]
block_code = "\n".join((ln[1:] if ln.startswith("\t") else ln) for ln in lines)

# 4. chart block from reanim.lua (chart events)
i = reanim_src.find("-- >>> UhhhhhhChart >>>")
j = reanim_src.find("-- <<< UhhhhhhChart <<<")
if i < 0 or j < 0:
    sys.exit("anchor: UhhhhhhChart block not found")
chart_code = reanim_src[i + len("-- >>> UhhhhhhChart >>>"):j].strip("\n")

m_assets_block = mod_src[mod_src.find("m.Assets = {"):mod_src.find("m.Config = function")]
checks = [
    ("module: dodge anim added to allAnims", "animReanim.down,\n\t\tanimDodge," in mod_src),
    ("module: dodge holds skip chart notes", "if not (locked and (lockedAnim == animDodge or lockedAnim == animDodge2)) then" in mod_src),
    ("module: second dodge anim asset", 'dodge2 = "dodge_2.anim"' in mod_src),
    ("module: dodge2 candidates", 'local DODGE2_ANIMS = { ASSETS.dodge2, "boy dodge_2.anim" }' in mod_src),
    ("module: dodge2 anim loaded", "for _, f in ipairs(DODGE2_ANIMS) do" in mod_src),
    ("module: dodge2 added to allAnims", "animDodge, animDodge2," in mod_src),
    ("module: dodge2 hold measured", "dodge2HoldMs = holdMsFor(animDodge2)" in mod_src),
    ("module: dodge roll is 50 percent", "local DODGE_CHANCE = 0.5" in mod_src and "math.random() < DODGE_CHANCE" in mod_src),
    ("module: dodge2 chosen on a roll", "animDodge2 and (not animDodge or math.random() < DODGE_CHANCE)" in mod_src),
    ("module: status label shows dodge chance", 'math.floor(DODGE_CHANCE * 100)' in mod_src and 'dodges (' in mod_src and '% dodge_2.anim' in mod_src),
    ("module: config text shows dodge2 chance", 'Dodge 2 chance (Bot Play) = 50%' in mod_src),
    ("module: botStart builds dodge times", "botDodges = buildDodgeTimes(song, notes, events)" in mod_src),
    ("module: dodge anim loaded from DODGE_ANIMS", "for _, f in ipairs(DODGE_ANIMS) do" in mod_src),
    ("module: dodge anim not in m.Assets", "ASSETS.dodge" not in m_assets_block and "dodge" not in m_assets_block.lower()),
    ("module: bot play only, no dodge key bind", mod_src.count("BindAction(") == 1),
    ("reanim: chart events kept", "chart.events" in reanim_src),
]


def lua_bool(b):
    return "true" if b else "false"


def lua_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


HEAD = """local passed, failed = 0, 0
local function ok(cond, msg)
	if cond then passed = passed + 1; print("ok   " .. msg)
	else failed = failed + 1; print("FAIL " .. msg) end
end
local AnimLib = {}
"""

checks_lua = "\n".join("ok(%s, %s)" % (lua_bool(v), lua_str(n)) for n, v in checks)

TESTS_HEAD = """
-- dodge schedule helpers from modules/silly_billy.lua
ok(ASSETS.dodge == "dodge.anim", "dodge anim name")
ok(DODGE_CHANCE == 0.5, "dodge chance is 50 percent")
ok(DODGE_ANIMS[1] == "dodge.anim" and DODGE_ANIMS[2] == "boy dodge.anim", "dodge anim candidates")
ok(ASSETS.dodge2 == "dodge_2.anim", "second dodge anim name")
ok(DODGE2_ANIMS[1] == "dodge_2.anim" and DODGE2_ANIMS[2] == "boy dodge_2.anim", "second dodge anim candidates")

local sched = DODGE_SCHEDULES["im-ballin-bro"]
ok(type(sched) == "table" and #sched == 15, "ballin dodge schedule: 15 dodges")
local asc = true
for i = 2, #sched do if sched[i] <= sched[i - 1] then asc = false end end
ok(asc, "ballin dodge schedule sorted")
ok(sched[1] == 20000 and sched[7] == 79300 and sched[15] == 251937.5, "ballin dodge schedule times (step -> ms)")
ok(chartDodgeKey({ chart = "im-ballin-bro.json" }) == "im-ballin-bro", "chartDodgeKey strips .json")
ok(chartDodgeKey({ chart = "IM-Ballin-Bro.JSON" }) == "im-ballin-bro", "chartDodgeKey lowercase")

local d = buildDodgeTimes({ chart = "im-ballin-bro.json" }, {}, {})
ok(#d == 15 and d[1] == 20000 and d[15] == 251937.5, "ballin chart gets the 15 scheduled dodges")

d = buildDodgeTimes({ chart = "im-ballin-bro.json" }, { { time = 5000, col = 0, kind = "Dodge", sustain = 0 } }, {})
ok(#d == 1 and d[1] == 5000, "chart dodge note beats the ballin schedule")

d = buildDodgeTimes({ chart = "mathismath.json" }, {
	{ time = 1000, col = 0, kind = "dodge", sustain = 0 },
	{ time = 3000, col = 1, kind = "Blue Normal Punch", sustain = 0 },
}, {})
ok(#d == 1 and d[1] == 1000, "chart dodge note kind (any case)")

d = buildDodgeTimes({ chart = "huggy_music.json" }, {}, { { time = 500, name = "Dodge" }, { time = 100, name = "FlashCam" } })
ok(#d == 1 and d[1] == 500, "chart dodge event")

d = buildDodgeTimes({ chart = "huggy_music.json" }, {}, { { time = 700, name = "Dodge" }, { time = 200, name = "DODGE" } })
ok(#d == 2 and d[1] == 200 and d[2] == 700, "chart dodge events sorted")

d = buildDodgeTimes({ chart = "huggy_music.json" }, { { time = 100, col = 0, sustain = 0 } }, { { time = 100, name = "FocusCamera" } })
ok(#d == 0, "song without dodge markers: no dodges")

-- chart events from reanim.lua drive buildDodgeTimes
local chart = AnimLib.Chart.FromTable({
	notes = { normal = { { t = 0, d = 0 }, { t = 1000, d = 3 } } },
	events = { { t = 500, e = "Dodge" }, { t = 120, e = "FlashCam" } },
}, "normal")
ok(chart ~= nil and #chart.notes == 2, "chart with events still parses notes")
ok(chart ~= nil and type(chart.events) == "table" and #chart.events == 2, "chart keeps its events")
if chart and chart.events and chart.events[1] and chart.events[2] then
	ok(chart.events[1].time == 500 and chart.events[1].name == "Dodge", "chart event 1")
	ok(chart.events[2].time == 120 and chart.events[2].name == "FlashCam", "chart event 2")
end
local chart2 = AnimLib.Chart.FromTable({ notes = { normal = { { t = 0, d = 0 } } } }, "normal")
ok(chart2 ~= nil and type(chart2.events) == "table" and #chart2.events == 0, "chart without events: empty list")
if chart then
	d = buildDodgeTimes({ chart = "mathismath.json" }, chart.notes, chart.events)
	ok(#d == 1 and d[1] == 500, "chart events feed buildDodgeTimes")
end
"""

BOT_HEAD = """
-- Bot Play dodge runtime: the real block from m.Update, fake upvalues
local botNotes, botIndex, botDodges, botDodgeIndex, dodgeHoldMs, dodge2HoldMs, nowMs
local NOTE_DIRS = { "left", "down", "up", "right" }
local locked, lockedAnim, pressAnim, botHoldUntil = false, nil, nil, nil
local animDodge = nil
local animDodge2 = nil
local log = {}
-- deterministic roll for the 50% dodge_2 chance: math.random() returns __roll
local __roll = 0
local __math = {}
for k, v in pairs(math) do __math[k] = v end
__math.random = function() return __roll end
local math = __math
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
	if s ~= "idle" and s ~= "none" then
		pressAnim = { name = "Dir:" .. s, looped = false }
	end
end
local function forcePlay(anim, oneShot)
	table.insert(log, "play:" .. tostring(anim and anim.name or anim))
end

local function botTick(ms)
	nowMs = ms
	log = {}
"""

BOT_TAIL = """
	return log
end

local function resetRun(notes, dodges, holdMs, withDodgeAnim, roll, withDodge2, hold2Ms)
	__roll = roll or 0
	botNotes = notes
	botIndex = 1
	botDodges = dodges
	botDodgeIndex = 1
	dodgeHoldMs = holdMs or 400
	dodge2HoldMs = hold2Ms or holdMs or 400
	if withDodgeAnim == false or withDodgeAnim == "only2" then
		animDodge = nil
	else
		animDodge = { name = "DodgeAnim", looped = false }
	end
	if withDodge2 == true or withDodgeAnim == "only2" then
		animDodge2 = { name = "Dodge2Anim", looped = false }
	else
		animDodge2 = nil
	end
	locked = false
	lockedAnim = nil
	botHoldUntil = nil
	pressAnim = nil
	log = {}
end

resetRun({
	{ time = 100, col = 0, sustain = 0 },
	{ time = 500, col = 1, sustain = 0 },
	{ time = 900, col = 2, sustain = 0 },
	{ time = 1500, col = 3, sustain = 0 },
}, { 450 }, 400, true)

local l = botTick(100)
ok(#l == 1 and l[1] == "state:left", "note before the dodge plays (left)")
l = botTick(450)
ok(#l == 1 and l[1] == "play:DodgeAnim", "dodge plays the dodge anim at 450ms")
ok(locked == true and lockedAnim == animDodge, "dodge locks the dodge anim")
ok(botHoldUntil == 850, "dodge hold ends at now + holdMs (850)")
l = botTick(600)
ok(#l == 0 and botIndex == 3, "note inside the dodge hold is skipped")
l = botTick(800)
ok(#l == 0 and locked == true, "still holding the dodge at 800ms")
l = botTick(850)
ok(#l == 1 and l[1] == "state:idle" and locked == false, "hold ends at 850ms with idle")
l = botTick(900)
ok(#l == 1 and l[1] == "state:up", "note after the dodge plays (up)")
l = botTick(1500)
ok(#l == 1 and l[1] == "state:right", "next note plays (right)")

-- dodge anim missing: no dodge anim, notes keep playing
resetRun({ { time = 500, col = 1, sustain = 0 } }, { 450 }, 400, false)
l = botTick(450)
ok(#l == 0 and locked == false and botDodgeIndex == 2, "missing dodge anim: no dodge, time consumed")
l = botTick(500)
ok(#l == 1 and l[1] == "state:down", "missing dodge anim: notes still play")

-- dodge interrupts a sustain hold
resetRun({
	{ time = 100, col = 0, sustain = 1000 },
	{ time = 600, col = 3, sustain = 0 },
}, { 450 }, 400, true)
l = botTick(100)
ok(#l == 1 and l[1] == "state:left" and locked == true and botHoldUntil == 1100, "sustain note holds until 1100")
l = botTick(450)
ok(#l == 1 and l[1] == "play:DodgeAnim" and lockedAnim == animDodge and botHoldUntil == 850, "dodge interrupts the sustain hold")
l = botTick(600)
ok(#l == 0 and botIndex == 3, "note inside the interrupted dodge is skipped")
l = botTick(850)
ok(#l == 1 and l[1] == "state:idle" and locked == false, "interrupted dodge ends at 850")

-- a second dodge after the first works too
resetRun({ { time = 1500, col = 2, sustain = 0 } }, { 450, 950 }, 400, true)
l = botTick(450)
ok(l[1] == "play:DodgeAnim", "dodge 1")
l = botTick(850)
ok(l[1] == "state:idle", "dodge 1 ends")
l = botTick(950)
ok(l[1] == "play:DodgeAnim", "dodge 2")
l = botTick(1350)
ok(l[1] == "state:idle" and botDodgeIndex == 3, "dodge 2 ends")
l = botTick(1500)
ok(#l == 1 and l[1] == "state:up", "note after both dodges plays (up)")

-- empty dodge list and nil list
resetRun({ { time = 100, col = 0, sustain = 0 }, { time = 200, col = 1, sustain = 0 } }, {}, 400, true)
l = botTick(100)
ok(#l == 1 and l[1] == "state:left", "empty dodge list: note plays")
l = botTick(200)
ok(#l == 1 and l[1] == "state:down", "empty dodge list: second note plays")
botDodges = nil
botNotes = { { time = 300, col = 2, sustain = 0 } }
botIndex = 1
l = botTick(300)
ok(#l == 1 and l[1] == "state:up", "nil dodge list: notes still play")

-- second dodge anim: with both anims, a roll under 0.5 plays dodge_2.anim
resetRun({
	{ time = 500, col = 1, sustain = 0 },
	{ time = 900, col = 3, sustain = 0 },
	{ time = 1200, col = 0, sustain = 0 },
}, { 450 }, 400, true, 0.25, true, 600)
l = botTick(450)
ok(#l == 1 and l[1] == "play:Dodge2Anim" and locked == true and lockedAnim == animDodge2, "roll 0.25: second dodge anim plays")
ok(botHoldUntil == 1050, "roll 0.25: hold uses the second anim's length (450 + 600)")
l = botTick(500)
ok(#l == 0 and botIndex == 2, "dodge_2: note at 500 is skipped, 900 not yet due")
l = botTick(1049)
ok(#l == 0 and locked == true and botIndex == 3, "still holding dodge_2 at 1049ms; note at 900 skipped")
l = botTick(1050)
ok(#l == 1 and l[1] == "state:idle" and locked == false, "dodge_2 hold ends at 1050ms with idle")
l = botTick(1200)
ok(#l == 1 and l[1] == "state:left", "note after the dodge_2 plays")

-- a roll at/over 0.5 plays the first dodge anim
resetRun({ { time = 2000, col = 0, sustain = 0 } }, { 450 }, 400, true, 0.5001, true, 600)
l = botTick(450)
ok(#l == 1 and l[1] == "play:DodgeAnim" and locked == true and lockedAnim == animDodge, "roll 0.5001: first dodge anim plays")
ok(botHoldUntil == 850, "roll 0.5001: hold uses the first anim's length (450 + 400)")
l = botTick(850)
ok(#l == 1 and l[1] == "state:idle" and locked == false, "first dodge hold ends at 850ms")

-- edge: exactly 0.5 is the first anim, 0.4999 is dodge_2
resetRun({ { time = 5000, col = 0, sustain = 0 } }, { 450 }, 400, true, 0.5, true)
l = botTick(450)
ok(#l == 1 and l[1] == "play:DodgeAnim" and botDodgeIndex == 2, "roll 0.5: first dodge anim")
resetRun({ { time = 5000, col = 0, sustain = 0 } }, { 450 }, 400, true, 0.4999, true)
l = botTick(450)
ok(#l == 1 and l[1] == "play:Dodge2Anim", "roll 0.4999: second dodge anim")

-- each dodge rolls on its own: first dodge_2, second dodge
resetRun({
	{ time = 2000, col = 0, sustain = 0 },
	{ time = 3000, col = 1, sustain = 0 },
}, { 450, 950 }, 400, true, 0.25, true)
l = botTick(450)
ok(l[1] == "play:Dodge2Anim" and lockedAnim == animDodge2 and botDodgeIndex == 2, "two dodges: first plays dodge_2")
l = botTick(850)
ok(l[1] == "state:idle", "two dodges: first hold ends")
__roll = 0.75
l = botTick(950)
ok(l[1] == "play:DodgeAnim" and lockedAnim == animDodge and botDodgeIndex == 3, "two dodges: second plays dodge")
l = botTick(1350)
ok(l[1] == "state:idle" and locked == false, "two dodges: second hold ends")
l = botTick(2000)
ok(#l == 1 and l[1] == "state:left", "two dodges: note after both plays")

-- no dodge anims at all: dodge time is consumed, notes keep playing
resetRun({
	{ time = 500, col = 1, sustain = 0 },
	{ time = 900, col = 3, sustain = 0 },
}, { 450 }, 400, false)
l = botTick(450)
ok(#l == 0 and locked == false and botDodgeIndex == 2, "no dodge anims: no dodge, time consumed")
l = botTick(500)
ok(#l == 1 and l[1] == "state:down", "no dodge anims: note in the window still plays")
l = botTick(900)
ok(#l == 1 and l[1] == "state:right", "no dodge anims: later note plays")

-- only dodge_2.anim present: every dodge uses it
resetRun({ { time = 2000, col = 0, sustain = 0 } }, { 450 }, 400, "only2", 0.9)
l = botTick(450)
ok(#l == 1 and l[1] == "play:Dodge2Anim" and lockedAnim == animDodge2, "only dodge_2: second anim plays on a high roll")

-- only dodge.anim present (dodge_2.anim missing): every dodge uses it
resetRun({ { time = 2000, col = 0, sustain = 0 } }, { 450 }, 400, true, 0.1)
l = botTick(450)
ok(#l == 1 and l[1] == "play:DodgeAnim" and lockedAnim == animDodge, "only dodge: first anim plays on a low roll")

-- dodge_2 interrupts a sustain hold and skips notes inside the hold
resetRun({
	{ time = 100, col = 0, sustain = 1000 },
	{ time = 600, col = 3, sustain = 0 },
}, { 450 }, 400, true, 0.25, true)
l = botTick(100)
ok(#l == 1 and l[1] == "state:left" and locked == true and botHoldUntil == 1100, "sustain note holds until 1100")
l = botTick(450)
ok(#l == 1 and l[1] == "play:Dodge2Anim" and lockedAnim == animDodge2 and botHoldUntil == 850, "dodge_2 interrupts the sustain hold")
l = botTick(600)
ok(#l == 0 and botIndex == 3, "dodge_2 skips the note inside the hold")
l = botTick(850)
ok(#l == 1 and l[1] == "state:idle" and locked == false, "interrupted dodge_2 ends at 850ms")

print(string.format("dodge tests: %d passed, %d failed", passed, failed))
if failed > 0 then error("dodge tests failed") end
"""

out = [HEAD, "\n", checks_lua, "\n", assets_code, "\n", dodge_code, "\n", chart_code, "\n", TESTS_HEAD, "\n", BOT_HEAD, block_code, BOT_TAIL]

Path(".build").mkdir(exist_ok=True)
Path(".build/test_dodge.lua").write_text("\n".join(out), encoding="utf-8")
print("wrote .build/test_dodge.lua", sum(len(x) for x in out), "chars")
