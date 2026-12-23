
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


click_code = between(mod, "-- >>> SBClick >>>", "-- <<< SBClick <<<", "SBClick")
dodge_code = between(mod, "-- >>> SBDodge >>>", "-- <<< SBDodge <<<", "SBDodge")
block_code = between(mod, "-- >>> SBBlock >>>", "-- <<< SBBlock <<<", "SBBlock")
attack_code = between(mod, "-- >>> SBAttack >>>", "-- <<< SBAttack <<<", "SBAttack")

# botStart filter snippet (the exact lines from modules/silly_billy.lua)
i = mod.find("\tlocal clicked, skipped = {}, 0")
j = mod.find("\tbotDodgeIndex = 1", i)
if i < 0 or j < 0:
    sys.exit("botStart filter snippet not found")
filter_code = NL.join(ln[1:] if ln.startswith(TAB) else ln for ln in mod[i:j].rstrip().split(NL))

# bot update block (same extraction as make_block_test.py)
i = mod.find("-- dodge (Bot Play only): at each dodge time")
if i < 0:
    sys.exit("bot update comment not found")
i = mod.rfind(NL, 0, i) + 1
end_anchor = TAB + "local now = os.clock()" + NL + TAB + "for _, a in ipairs(allAnims) do"
j = mod.find(end_anchor, i)
if j < 0:
    sys.exit("bot update end anchor not found")
bl = mod[i:j].rstrip().split(NL)
if bl[-1].strip() != "end":
    sys.exit("bot update block tail not found: " + repr(bl[-1]))
update_code = NL.join(ln[1:] if ln.startswith(TAB) else ln for ln in bl[:-1])

checks = [
    ("module: no-click kind table", "bluebone = true" in click_code and "fire = true" in click_code
     and "ink = true" in click_code and "blackdeath = true" in click_code
     and "tunnelink = true" in click_code and "tunneldeath = true" in click_code),
    ("module: no-click helper defined", "local function noClickKind(k)" in click_code),
    ("module: botStart filters no-click notes",
     "if type(n) == \"table\" and noClickKind(n.kind) then" in mod
     and "notes = dropAltNearHigh(clicked)" in mod and "botNotes = notes" in mod),
    ("module: skipped count shown in status",
     ".. skipped .. \" no-click\"" in mod),
    ("module: no-click filter runs after dodge/block cues read the full notes",
     mod.find("botDodges = buildDodgeTimes(song, notes, events, marks)") < mod.find("local clicked, skipped = {}, 0")
     and mod.find("if boxSongActive() then") < mod.find("local clicked, skipped = {}, 0")),
    ("module: clickable kinds not in the skip table",
     "orangebone" not in click_code[click_code.find("local NO_CLICK_KINDS = {"):click_code.find("}", click_code.find("local NO_CLICK_KINDS = {"), click_code.find("}", click_code.find("local NO_CLICK_KINDS = {")) + 1)]
     and "parry" not in click_code[click_code.find("local NO_CLICK_KINDS = {"):click_code.find("}", click_code.find("local NO_CLICK_KINDS = {")) + 1]
     and "tunnelnormal" not in click_code[click_code.find("local NO_CLICK_KINDS = {"):click_code.find("}", click_code.find("local NO_CLICK_KINDS = {")) + 1]),
]

out = []
out.append("""local passed, failed = 0, 0
local function ok(cond, msg)
\tif cond then passed = passed + 1; print("ok   " .. msg)
\telse failed = failed + 1; print("FAIL " .. msg) end
end
""")
for name, val in checks:
    out.append('ok(%s, "%s")' % ("true" if val else "false", name) + NL)

# ---- part A: noClickKind + botStart filter snippet --------------------------
out.append(NL + "do" + NL)
out.append(dodge_code + NL)
out.append(attack_code + NL)
out.append(block_code + NL)
out.append(click_code + NL)
out.append("local botNotes" + NL + "local notes" + NL)
out.append(r"""
local noKinds = { "bluebone", "fire", "ink", "blackdeath", "tunnelink", "tunneldeath" }
for _, k in ipairs(noKinds) do
	ok(noClickKind(k) == true, "no-click: " .. k)
end
ok(noClickKind("Bluebone") == true, "no-click: case-insensitive Bluebone")
ok(noClickKind("blue bone") == true, "no-click: spaces ignored")
ok(noClickKind("tunnel_ink") == true, "no-click: underscores ignored")
ok(noClickKind("BlackDeath") == true, "no-click: BlackDeath")

local clickKinds = { "orangebone", "parry", "tunnelnormal", "normal", "normal note",
	"Blue Serious Punch", "Orange Normal Punch", "Kill Blue", "alt note", "dodge note", "glove" }
for _, k in ipairs(clickKinds) do
	ok(noClickKind(k) == false, "click: " .. k)
end
ok(noClickKind("") == false, "click: empty kind")
ok(noClickKind(nil) == false, "click: nil kind")

-- filter snippet from botStart on a mixed chart
notes = {
	{ time = 100, col = 0, kind = "bluebone" },
	{ time = 200, col = 1, kind = "orangebone" },
	{ time = 300, col = 2, kind = "fire" },
	{ time = 400, col = 3, kind = "parry" },
	{ time = 500, col = 0, kind = "ink" },
	{ time = 600, col = 1, kind = "blackdeath" },
	{ time = 700, col = 2, kind = "tunnelink" },
	{ time = 800, col = 3, kind = "tunneldeath" },
	{ time = 900, col = 0, kind = "tunnelnormal" },
	{ time = 1000, col = 1, kind = nil },
}
""" + NL + filter_code + NL + r"""
ok(#notes == 4, "filter: only clickable kinds kept (" .. #notes .. ")")
ok(skipped == 6, "filter: six no-click notes skipped (" .. tostring(skipped) .. ")")
ok(notes[1].time == 200 and notes[1].kind == "orangebone", "filter: orangebone kept")
ok(notes[2].time == 400 and notes[2].kind == "parry", "filter: parry kept")
ok(notes[3].time == 900 and notes[3].kind == "tunnelnormal", "filter: tunnelnormal kept")
ok(notes[4].time == 1000 and notes[4].kind == nil, "filter: plain note kept")
ok(botNotes == notes, "filter: botNotes points at the filtered list")
print("no-click filter tests done")
end
""")

# ---- part B: bot loop with filtered notes -----------------------------------
out.append(NL + "do" + NL)
out.append(click_code + NL)
out.append(dodge_code + NL)
out.append(attack_code + NL)
out.append("local locked, lockedAnim, lockedPrio, pressAnim, botHoldUntil = false, nil, 0, nil, nil" + NL)
out.append("local PRIO_BLOCK, PRIO_NOTE, PRIO_ALT, PRIO_ATTACK, PRIO_DODGE = 1, 2, 3, 4, 5" + NL)
out.append(block_code + NL)
out.append(r"""
animDodge = { name = "DodgeAnim", looped = false }
animDodge2 = { name = "DodgeAnim2", looped = false }
animAttack = { name = "AttackAnim", looped = false }
animBoxAttack = { name = "BoxAttackAnim", looped = false }
animBlock = {}
animReanim = {
	left  = { name = "ReLeft", looped = false },
	right = { name = "ReRight", looped = false },
	up    = { name = "ReUp", looped = false },
	down  = { name = "ReDown", looped = false },
}
dodgeHoldMs = 400
dodgeHoldMs2 = 550
local botNotes, botIndex, botDodges, botDodgeIndex, botBlocks, botBlockIndex, nowMs
local NOTE_DIRS = { "left", "down", "up", "right" }
locked, lockedAnim, lockedPrio, botHoldUntil, pressAnim = false, nil, 0, nil, nil
local log = {}
local function boxSongActive() return false end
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
out.append(update_code)
out.append(r"""
	return log
end

-- the botStart filter snippet, applied the same way botStart does it
local function keepClickable(list)
	local notes = list
	local botNotes = nil
""" + NL + filter_code + NL + r"""
	return notes
end

local function resetRun(list)
	botNotes = list
	botIndex = 1
	botDodges = {}
	botDodgeIndex = 1
	botBlocks = {}
	botBlockIndex = 1
	locked = false
	lockedAnim = nil
	lockedPrio = 0
	botHoldUntil = nil
	pressAnim = nil
	log = {}
end

-- 1. bluebone note is not clicked, orangebone is
resetRun(keepClickable({ { time = 100, col = 0, kind = "orangebone", sustain = 0 }, { time = 200, col = 1, kind = "bluebone", sustain = 0 } }))
local l = botTick(200)
ok(#l == 1 and l[1] == "state:left", "orangebone clicked, bluebone not clicked (" .. table.concat(l, ",") .. ")")

-- 2. fire note skipped, parry clicked
resetRun(keepClickable({ { time = 100, col = 2, kind = "parry", sustain = 0 }, { time = 200, col = 0, kind = "fire", sustain = 0 } }))
l = botTick(200)
ok(#l == 1 and l[1] == "state:up", "parry clicked, fire not clicked (" .. table.concat(l, ",") .. ")")

-- 3. tunnelnormal clicked, ink/blackdeath/tunnelink/tunneldeath skipped
resetRun(keepClickable({
	{ time = 100, col = 0, kind = "ink", sustain = 0 },
	{ time = 200, col = 1, kind = "blackdeath", sustain = 0 },
	{ time = 300, col = 2, kind = "tunnelink", sustain = 0 },
	{ time = 400, col = 3, kind = "tunneldeath", sustain = 0 },
	{ time = 500, col = 0, kind = "tunnelnormal", sustain = 0 },
}))
l = botTick(500)
ok(#l == 1 and l[1] == "state:left", "only tunnelnormal clicked in the nightmare run set (" .. table.concat(l, ",") .. ")")

-- 4. a skipped note does not interrupt an active held note
resetRun(keepClickable({ { time = 100, col = 0, kind = "orangebone", sustain = 400 }, { time = 200, col = 1, kind = "bluebone", sustain = 0 } }))
botTick(100)
ok(locked == true and botHoldUntil == 500, "orangebone hold starts at 100")
l = botTick(200)
ok(#l == 0 and locked == true, "skipped note inside a hold does nothing")

print(string.format("no-click tests: %d passed, %d failed", passed, failed))
if failed > 0 then error("no-click tests failed") end
end
""")

Path(".build").mkdir(exist_ok=True)
Path(".build/test_noclick.lua").write_text("".join(out), encoding="utf-8")
print("wrote .build/test_noclick.lua", sum(len(x) for x in out), "chars")

