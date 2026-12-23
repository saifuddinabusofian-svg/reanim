
import sys
from pathlib import Path

mod = Path("modules/silly_billy.lua").read_text(encoding="utf-8")
reanim = Path("source/reanim.lua").read_text(encoding="utf-8")

i = mod.find("local ASSETS = {")
j = mod.find("local SONGS = {", i)
assert i >= 0 and j >= 0, "ASSETS block"
assets = mod[i:j].rstrip()

i = mod.find("-- >>> SBDodge >>>")
j = mod.find("-- <<< SBDodge <<<")
assert i >= 0 and j >= 0, "SBDodge block"
dodge = mod[i + len("-- >>> SBDodge >>>"):j].strip("\n")

i = mod.find("-- dodge (Bot Play only): at each dodge time")
i = mod.rfind("\n", 0, i) + 1
end_anchor = "\tlocal now = os.clock()\n\tfor _, a in ipairs(allAnims) do"
j = mod.find(end_anchor, i)
assert i >= 0 and j >= 0, "dodge update block"
block = mod[i:j].rstrip().split("\n")
assert block[-1].strip() == "end", "dodge block tail"
block_code = "\n".join(ln[1:] if ln.startswith("\t") else ln for ln in block[:-1])

i = reanim.find("-- >>> UhhhhhhChart >>>")
j = reanim.find("-- <<< UhhhhhhChart <<<")
assert i >= 0 and j >= 0, "chart block"
chart_code = reanim[i + len("-- >>> UhhhhhhChart >>>"):j].strip("\n")

i = mod.find("-- >>> SBBlock >>>")
j = mod.find("-- <<< SBBlock <<<", i)
assert i >= 0 and j >= 0, "SBBlock block"
sbblock = mod[i + len("-- >>> SBBlock >>>"):j].strip("\n")

m_assets = mod[mod.find("m.Assets = {"):mod.find("m.Config = function")]
checks = [
    ("module: both dodge anims in allAnims", "animReanim.down,\n\t\tanimDodge, animDodge2," in mod),
    ("module: dodge is top priority lock", "lockedPrio = PRIO_DODGE" in mod and "canOverride(PRIO_DODGE)" in mod and "local PRIO_DODGE  = 5" in mod),
    ("module: 50/50 pick", "local DODGE_CHANCE = 0.5" in mod and "math.random() < DODGE_CHANCE" in mod and "return animDodge2, dodgeHoldMs2" in mod),
    ("module: status label lists both anims", "ASSETS.dodge2" in mod and "dodges (" in mod),
    ("module: hold lengths are the full anim track", "dodgeHoldMs2 = animLenMs(animDodge2) or 400" in mod and "dodgeHoldMs = animLenMs(animDodge) or 400" in mod),
    ("module: dodge_2 loaded from DODGE_ANIMS_2", "for _, f in ipairs(DODGE_ANIMS_2) do" in mod),
    ("module: dodge anims stay out of m.Assets", "dodge" not in m_assets.lower()),
    ("module: bot play only", mod.count("BindAction(") == 1),
    ("reanim: chart events kept", "chart.events" in reanim),
    ("reanim: chart marks kept", "chart.marks" in reanim),
    ("module: no loadDhart typo", "loadDhart" not in mod),
    ("module: bot start reads chart events + marks", "loadChart(song)" in mod and ("events, marks = loadChart(song)" in mod or "events, marks, opps = loadChart(song)" in mod)),
    ("module: dodge times get marks", "buildDodgeTimes(song, notes, events, marks)" in mod),
]

heads = []
heads.append('local passed, failed = 0, 0\nlocal function ok(c, m)\n\tif c then passed = passed + 1; print("ok   " .. m)\n\telse failed = failed + 1; print("FAIL " .. m) end\nend\n')
heads.append('local __roll = 0.75\nlocal __math = {}\nfor k, v in pairs(math) do __math[k] = v end\n__math.random = function() return __roll end\nlocal math = __math\nlocal AnimLib = {}\n')
for n, v in checks:
    heads.append('ok(%s, %s)' % ("true" if v else "false", '"' + n.replace('\\', '\\\\').replace('"', '\\"') + '"'))
heads.append(assets)
heads.append(dodge)
heads.append(chart_code)
heads.append(r"""
animDodge = { name = "DodgeAnim", looped = false }
animDodge2 = { name = "DodgeAnim2", looped = false }
dodgeHoldMs = 400
dodgeHoldMs2 = 550

-- pickDodgeAnim: 50/50 between the two anims, each with its own hold length
for _, c in ipairs({ { 0.0, 2 }, { 0.4999, 2 }, { 0.5, 1 }, { 0.9, 1 } }) do
	__roll = c[1]
	local a, h = pickDodgeAnim()
	if c[2] == 2 then ok(a == animDodge2 and h == 550, "roll " .. c[1] .. ": dodge_2.anim + its hold")
	else ok(a == animDodge and h == 400, "roll " .. c[1] .. ": dodge.anim + its hold") end
end
local keep = animDodge2
animDodge2 = nil
__roll = 0.0
local a, h = pickDodgeAnim()
ok(a == animDodge and h == 400, "no dodge_2 file: dodge.anim on a low roll")
animDodge = nil
animDodge2 = keep
__roll = 0.9
a, h = pickDodgeAnim()
ok(a == animDodge2 and h == 550, "no dodge file: dodge_2.anim on a high roll")
animDodge2 = nil
a, h = pickDodgeAnim()
ok(a == nil and h == 0, "no dodge files: nil, 0")
animDodge = { name = "DodgeAnim", looped = false }
animDodge2 = { name = "DodgeAnim2", looped = false }
__roll = 0.75

local sched = DODGE_SCHEDULES["im-ballin-bro"]
ok(type(sched) == "table" and #sched == 15, "ballin schedule: 15 dodges")
ok(sched[1] == 20000 and sched[15] == 251937.5, "ballin schedule times")
ok(chartDodgeKey({ chart = "IM-Ballin-Bro.JSON" }) == "im-ballin-bro", "chartDodgeKey")
local d = buildDodgeTimes({ chart = "im-ballin-bro.json" }, {}, {})
ok(#d == 15, "ballin chart gets scheduled dodges")
d = buildDodgeTimes({ chart = "mathismath.json" }, { { time = 1000, col = 0, kind = "Dodge", sustain = 0 } }, {})
ok(#d == 1 and d[1] == 1000, "chart dodge note kind")
d = buildDodgeTimes({ chart = "huggy_music.json" }, {}, { { time = 500, name = "Dodge" }, { time = 100, name = "FlashCam" } })
ok(#d == 1 and d[1] == 500, "chart dodge event")
d = buildDodgeTimes({ chart = "huggy_music.json" }, {}, {})
ok(#d == 0, "no dodge markers: no dodges")

-- opponent-side typed marks (ballin dodge cues: d 4-7 with kind left/right)
d = buildDodgeTimes({ chart = "im-ballin-bro.json" }, {}, {}, {
	{ time = 233750, col = 2, kind = "left" },
	{ time = 233843.75, col = 0, kind = "right" },
	{ time = 233937.5, col = 3, kind = "normal" },
	{ time = 234031.25, col = 1, kind = "" },
})
ok(#d == 2 and d[1] == 233750 and d[2] == 233843.75, "marks: left/right kinds are dodge cues, normal/empty ignored")
d = buildDodgeTimes({ chart = "mathismath.json" }, {}, {}, { { time = 10, col = 0, kind = "normal" }, { time = 20, col = 1, kind = "normal" } })
ok(#d == 0, "marks: all-normal opponent marks give no dodges")
d = buildDodgeTimes({ chart = "huggy_music.json" }, {}, {}, { { time = 258031.25, col = 2, kind = "left" }, { time = 258031.25, col = 0, kind = "right" } })
ok(#d == 1 and d[1] == 258031.25, "marks: same timestamp fires one dodge")
d = buildDodgeTimes({ chart = "huggy_music.json" }, {}, {}, { { time = 500, col = 0, kind = "dodge_cue" }, { time = 900, col = 1, kind = "sawKB" } })
ok(#d == 1 and d[1] == 500, "marks: dodge word accepted, other kinds ignored")
d = buildDodgeTimes({ chart = "im-ballin-bro.json" }, {}, {}, {})
ok(#d == 15, "ballin without marks still uses schedule")

-- chart events and opponent-side marks come through AnimLib.Chart
local chart = AnimLib.Chart.FromTable({ notes = { normal = {
	{ t = 0, d = 0 },
	{ t = 100, d = 5, k = "left" },
	{ t = 200, d = 6, k = "right" },
	{ t = 300, d = 4, k = "normal" },
	{ t = 400, d = 1, k = "Dodge" },
} }, events = { { t = 500, e = "Dodge" } } }, "normal")
ok(chart ~= nil and type(chart.events) == "table" and #chart.events == 1 and chart.events[1].name == "Dodge", "chart keeps events")
ok(chart ~= nil and type(chart.marks) == "table" and #chart.marks == 2, "chart keeps opponent-side typed marks")
if chart and chart.marks then
	ok(chart.marks[1].time == 100 and chart.marks[1].col == 1 and chart.marks[1].kind == "left", "mark 1: time/col/kind")
	ok(chart.marks[2].time == 200 and chart.marks[2].col == 2 and chart.marks[2].kind == "right", "mark 2: time/col/kind")
end
ok(chart ~= nil and #chart.notes == 2, "player notes unchanged by marks")
""")
heads.append(r"""
local botNotes, botIndex, botDodges, botDodgeIndex, nowMs
local NOTE_DIRS = { "left", "down", "up", "right" }
local locked, lockedAnim, lockedPrio, pressAnim, botHoldUntil = false, nil, 0, nil, nil
local log = {}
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
heads.append(sbblock + '\n')
heads.append(block_code)
heads.append(r"""
	return log
end

local function resetRun(notes, dodges, roll, hold2)
	__roll = roll or 0.75
	botNotes = notes
	botIndex = 1
	botDodges = dodges
	botDodgeIndex = 1
	dodgeHoldMs = 400
	dodgeHoldMs2 = hold2 or 550
	animDodge = { name = "DodgeAnim", looped = false }
	animDodge2 = { name = "DodgeAnim2", looped = false }
	locked = false
	lockedAnim = nil
	lockedPrio = 0
	botHoldUntil = nil
	pressAnim = nil
	log = {}
end

-- roll 0.75 -> dodge.anim, held 400ms, chart notes in the hold skipped
resetRun({
	{ time = 100, col = 0, sustain = 0 },
	{ time = 500, col = 1, sustain = 0 },
	{ time = 900, col = 2, sustain = 0 },
	{ time = 1500, col = 3, sustain = 0 },
}, { 450 }, 0.75)
local l = botTick(100)
ok(#l == 1 and l[1] == "state:left", "note before dodge plays")
l = botTick(450)
ok(#l == 1 and l[1] == "play:DodgeAnim" and lockedAnim == animDodge, "roll 0.75: dodge.anim plays")
ok(botHoldUntil == 850, "dodge.anim hold 400ms")
l = botTick(600)
ok(#l == 0 and botIndex == 3, "note inside dodge.anim hold skipped")
l = botTick(850)
ok(#l == 1 and l[1] == "state:idle" and locked == false, "dodge.anim hold ends")
l = botTick(900)
ok(#l == 1 and l[1] == "state:up", "note after dodge plays")

-- roll 0.25 -> dodge_2.anim, held 550ms
resetRun({
	{ time = 500, col = 1, sustain = 0 },
	{ time = 900, col = 3, sustain = 0 },
}, { 450 }, 0.25)
l = botTick(450)
ok(#l == 1 and l[1] == "play:DodgeAnim2" and lockedAnim == animDodge2, "roll 0.25: dodge_2.anim plays")
ok(botHoldUntil == 1000, "dodge_2.anim hold 550ms")
l = botTick(900)
ok(#l == 0 and botIndex == 3, "note inside dodge_2 hold skipped")
l = botTick(1000)
ok(#l == 1 and l[1] == "state:idle" and locked == false, "dodge_2 hold ends at 1000")
l = botTick(1100)
ok(#l == 0, "nothing left")

-- two dodges in one song: dodge_2 then dodge (second one after the first hold)
resetRun({ { time = 2000, col = 0, sustain = 0 } }, { 450, 1450 }, 0.25)
l = botTick(450)
ok(#l == 1 and l[1] == "play:DodgeAnim2", "dodge 1: dodge_2")
l = botTick(1000)
ok(#l == 1 and l[1] == "state:idle" and locked == false, "dodge 1 hold ends at 1000")
__roll = 0.75
l = botTick(1450)
ok(#l == 1 and l[1] == "play:DodgeAnim" and lockedAnim == animDodge, "dodge 2: dodge.anim")
ok(botHoldUntil == 1850, "dodge 2 hold ends at 1850")
l = botTick(1850)
ok(#l == 1 and l[1] == "state:idle" and botDodgeIndex == 3, "dodge 2 hold ends")
l = botTick(2000)
ok(#l == 1 and l[1] == "state:left", "note after both dodges plays")

-- dodge cue inside a dodge hold is skipped: dodge plays its full anim first
resetRun({ { time = 2000, col = 0, sustain = 0 } }, { 450, 950 }, 0.25)
l = botTick(450)
ok(#l == 1 and l[1] == "play:DodgeAnim2" and botHoldUntil == 1000, "dodge_2 starts its full hold")
l = botTick(950)
ok(#l == 0 and botDodgeIndex == 3 and lockedAnim == animDodge2 and botHoldUntil == 1000, "dodge cue inside the hold is skipped, hold unchanged")
l = botTick(1000)
ok(#l == 1 and l[1] == "state:idle" and locked == false, "dodge_2 hold still ends at 1000")

-- roll is decided once per dodge time
resetRun({ { time = 2000, col = 0, sustain = 0 } }, { 450 }, 0.25)
l = botTick(450)
ok(#l == 1 and l[1] == "play:DodgeAnim2", "first frame plays dodge_2")
__roll = 0.75
l = botTick(500)
ok(#l == 0 and lockedAnim == animDodge2, "no re-roll while holding dodge_2")

-- dodge interrupts a sustain hold
resetRun({
	{ time = 100, col = 0, sustain = 1000 },
	{ time = 600, col = 3, sustain = 0 },
}, { 450 }, 0.75)
l = botTick(100)
ok(#l == 1 and l[1] == "state:left" and botHoldUntil == 1100, "sustain holds until 1100")
l = botTick(450)
ok(#l == 1 and l[1] == "play:DodgeAnim" and botHoldUntil == 850, "dodge interrupts sustain")
l = botTick(600)
ok(#l == 0 and botIndex == 3, "note inside interrupted dodge skipped")
l = botTick(850)
ok(#l == 1 and l[1] == "state:idle" and locked == false, "interrupted dodge ends")

-- no dodge anims loaded: notes keep playing
resetRun({ { time = 500, col = 1, sustain = 0 } }, { 450 }, 0.75)
animDodge = nil
animDodge2 = nil
l = botTick(450)
ok(#l == 0 and locked == false and botDodgeIndex == 2, "no dodge anims: time consumed, no lock")
l = botTick(500)
ok(#l == 1 and l[1] == "state:down", "no dodge anims: notes still play")

-- nil dodge list: notes still play
resetRun({ { time = 300, col = 2, sustain = 0 } }, {}, 0.75)
botDodges = nil
l = botTick(300)
ok(#l == 1 and l[1] == "state:up", "nil dodge list: notes play")

print(string.format("dodge tests: %d passed, %d failed", passed, failed))
if failed > 0 then error("dodge tests failed") end
""")

Path(".build").mkdir(exist_ok=True)
Path(".build/test_dodge.lua").write_text("\n".join(heads), encoding="utf-8")
print("wrote .build/test_dodge.lua", sum(len(x) for x in heads), "chars")
