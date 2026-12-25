from pathlib import Path
import json

NL = chr(10)
TAB = chr(9)

def lua(v):
    if v is None:
        return "nil"
    if v is True:
        return "true"
    if v is False:
        return "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, str):
        return '"' + (v.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")) + '"'
    if isinstance(v, list):
        return "{" + ", ".join(lua(x) for x in v) + "}"
    if isinstance(v, dict):
        return "{" + ", ".join("[" + lua(k) + "] = " + lua(x) for k, x in v.items()) + "}"
    raise TypeError(type(v))

def between(text, a, b):
    i = text.find(a)
    if i < 0:
        raise SystemExit("missing anchor: " + a)
    j = text.find(b, i)
    if j < 0:
        raise SystemExit("missing end anchor: " + b)
    return text[i + len(a):j].strip(NL)

src = Path("source/reanim.lua").read_text(encoding="utf-8")
mod = Path("modules/silly_billy.lua").read_text(encoding="utf-8")
chart_code = between(src, "-- >>> UhhhhhhChart >>>", "-- <<< UhhhhhhChart <<<")
attack_code = between(mod, "-- >>> SBAttack >>>", "-- <<< SBAttack <<<")
block_code = between(mod, "-- >>> SBBlock >>>", "-- <<< SBBlock <<<")

i = mod.find("-- dodge (Bot Play only): at each dodge time")
i = mod.rfind(NL, 0, i) + 1
end_anchor = TAB + "local now = os.clock()" + NL + TAB + "for _, a in ipairs(allAnims) do"
j = mod.find(end_anchor, i)
if i < 0 or j < 0:
    raise SystemExit("bot update block not found")
bl = mod[i:j].rstrip().split(NL)
if bl[-1].strip() != "end":
    raise SystemExit("bot update block tail not found")
update_code = NL.join(ln[1:] if ln.startswith(TAB) else ln for ln in bl[:-1])

checks = [
    ("module: immortal song wired", '{ label = "immortal", file = "immortal.mp3", chart = "Immortal-Voiid.json" },' in mod),
    ("module: king hit song wired", '{ label = "king hit", file = "king hit.mp3", chart = "King Hit-Voiid.json" },' in mod),
    ("reanim: Immortal mp3 mapped", '["immortal.mp3"] = "Immortal.mp3"' in src),
    ("reanim: King Hit mp3 mapped", '["king hit.mp3"] = "King Hit.mp3"' in src),
    ("module: parry anim slot", 'parry = "parry.anim"' in mod),
    ("module: parry anim loaded", 'animParry = findBoxAnim("parry")' in mod),
    ("module: 5-key lane mapping", 'if n.col == 0 then dir = "left"' in mod and 'elseif n.col == 4 then dir = "right" end' in mod),
    ("module: 5-key detection", "if maxCol >= 4 then botLanes = 5 else botLanes = 4 end" in mod),
    ("module: parry branch", "local isParry = (not isAttack) and botLanes == 5" in mod and 'nk:find("parry", 1, true) ~= nil' in mod),
    ("module: parry falls back to attack (box attack on box songs)", "local pAnim = animParry or atkAnim" in mod),
    ("module: parry status count", '.. parries .. " parries' in mod),
    ("module: parry anim stepped by m.Update (in allAnims)",
     "animBoxAttack,\n\t\tanimParry,\n\t}) do" in mod),
    ("module: immortal + king hit are box songs",
     '["immortal-voiid"] = true' in mod and '["king hit-voiid"] = true' in mod),
]

immortal = json.loads(Path("content/Immortal-Voiid.json").read_text(encoding="utf-8"))
kinghit = json.loads(Path("content/King Hit-Voiid.json").read_text(encoding="utf-8"))

out = []
out.append("""local passed, failed = 0, 0
local function ok(cond, msg)
\tif cond then passed = passed + 1; print("ok   " .. msg)
\telse failed = failed + 1; print("FAIL " .. msg) end
end
local AnimLib = {}
""")
for name, val in checks:
    out.append('ok(%s, %s)%s' % ("true" if val else "false", lua(name), NL))
out.append(NL + "-- chart parser from source/reanim.lua\n" + chart_code + NL)
out.append(NL + "-- attack/parry kind helpers from modules/silly_billy.lua\n" + attack_code + NL)
out.append("local __immortal = " + lua(immortal) + NL)
out.append("local __kinghit = " + lua(kinghit) + NL)
out.append(r"""
local ci = AnimLib.Chart.FromTable(__immortal, "normal")
ok(ci ~= nil, "immortal chart parses")
if ci then
	ok(ci.playerKeys == 4 and ci.oppKeys == 4, "immortal key counts: " .. tostring(ci.playerKeys) .. "/" .. tostring(ci.oppKeys))
	ok(#ci.notes == 734, "immortal player notes: " .. #ci.notes)
	ok(#ci.opps == 738, "immortal opponent notes: " .. #ci.opps)
	ok(ci.notes[1].time == 13241.3793103448 and ci.notes[1].col == 2 and ci.notes[1].kind == "default", "immortal first player note")
	ok(ci.notes[#ci.notes].time == 119068.965517241 and ci.notes[#ci.notes].col == 2 and ci.notes[#ci.notes].kind == "Wiik3Punch", "immortal last player note")
	local punch = 0
	for _, n in ipairs(ci.notes) do
		if n.kind == "Wiik3Punch" then punch = punch + 1 end
	end
	ok(punch == 103, "immortal Wiik3Punch notes: " .. punch)
	ok(attackKind("Wiik3Punch") == true, "Wiik3Punch is an attack kind")
end

local ck = AnimLib.Chart.FromTable(__kinghit, "normal")
ok(ck ~= nil, "king hit chart parses")
if ck then
	ok(ck.playerKeys == 5 and ck.oppKeys == 4, "king hit key counts: " .. tostring(ck.playerKeys) .. "/" .. tostring(ck.oppKeys))
	ok(#ck.notes == 1468, "king hit player notes: " .. #ck.notes)
	ok(#ck.opps == 1376, "king hit opponent notes: " .. #ck.opps)
	ok(ck.notes[1].time == 22285.7142857143 and ck.notes[1].col == 4 and ck.notes[1].kind == "default", "king hit first player note (5-key lane 4)")
	ok(ck.notes[#ck.notes].time == 198750.000000001 and ck.notes[#ck.notes].col == 2 and ck.notes[#ck.notes].kind == "ParryNote", "king hit last player note (parry centre)")
	local lanes = {0,0,0,0,0}
	local parry, punch, badParry = 0, 0, 0
	local oppLanesBad = 0
	for _, n in ipairs(ck.notes) do
		if n.col >= 0 and n.col <= 4 then lanes[n.col + 1] = lanes[n.col + 1] + 1 end
		if n.kind == "ParryNote" then
			parry = parry + 1
			if n.col ~= 2 then badParry = badParry + 1 end
		elseif n.kind == "Wiik3Punch" then
			punch = punch + 1
		end
	end
	ok(lanes[1] == 352 and lanes[2] == 386 and lanes[3] == 18 and lanes[4] == 359 and lanes[5] == 353, "king hit player lanes: " .. table.concat(lanes, "/"))
	ok(parry == 18 and badParry == 0, "king hit ParryNote notes: " .. parry .. ", off-centre: " .. badParry)
	ok(punch == 350, "king hit Wiik3Punch notes: " .. punch)
	ok(attackKind("Wiik3Punch") == true and attackKind("ParryNote") == false, "king hit kind classification")
	for _, o in ipairs(ck.opps) do
		if o.col < 0 or o.col > 3 then oppLanesBad = oppLanesBad + 1 end
	end
	ok(oppLanesBad == 0, "king hit opponent lanes stay 0..3")
end
ok(parryKind("ParryNote") == true and parryKind("parry") == true and parryKind("normal") == false, "parryKind helper")
""")
out.append(NL)
out.append(r"""
-- Bot Play note loop with 5-key lanes
local animDodge = { name = "DodgeAnim", looped = false }
local animDodge2 = { name = "DodgeAnim2", looped = false }
local animAttack = { name = "AttackAnim", looped = false }
local animParry = nil
local animBoxAttack = nil
local animBlock = {}
local animReanim = {
	left  = { name = "ReLeft", looped = false },
	right = { name = "ReRight", looped = false },
	up    = { name = "ReUp", looped = false },
	down  = { name = "ReDown", looped = false },
}
local dodgeHoldMs, dodgeHoldMs2 = 400, 550
local function pickDodgeAnim() return nil, 0 end
local botNotes, botIndex, botDodges, botDodgeIndex, botBlocks, botBlockIndex, nowMs, botLanes
local NOTE_DIRS = { "left", "down", "up", "right" }
local PRIO_BLOCK, PRIO_NOTE, PRIO_ALT, PRIO_ATTACK, PRIO_DODGE = 1, 2, 3, 4, 5
locked, lockedAnim, lockedPrio, pressAnim, botHoldUntil = false, nil, 0, nil, nil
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
local function botTick(ms, lanes, notes, parryAnim, boxSong, boxAttack)
	nowMs = ms
	botLanes = lanes
	animParry = parryAnim
	__boxSong = boxSong and true or false
	animBoxAttack = boxAttack
	botNotes = notes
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
""")
out.append(block_code + NL)
out.append(update_code + NL)
out.append(r"""
	return log
end

local function oneLog(l) return #l == 1 and l[1] or table.concat(l, ",") end

local l = botTick(100, 5, { { time = 100, col = 0, kind = "default", sustain = 0 } }, nil)
ok(oneLog(l) == "state:left", "5-key lane 0 -> left (" .. oneLog(l) .. ")")
l = botTick(200, 5, { { time = 100, col = 1, kind = "default", sustain = 0 } }, nil)
ok(oneLog(l) == "state:down", "5-key lane 1 -> down (" .. oneLog(l) .. ")")
l = botTick(300, 5, { { time = 100, col = 2, kind = "ParryNote", sustain = 0 } }, nil)
ok(oneLog(l) == "play:AttackAnim", "5-key centre parry falls back to attack.anim (" .. oneLog(l) .. ")")
l = botTick(400, 5, { { time = 100, col = 2, kind = "ParryNote", sustain = 0 } }, { name = "ParryAnim", looped = false })
ok(oneLog(l) == "play:ParryAnim", "5-key centre parry uses parry.anim (" .. oneLog(l) .. ")")
l = botTick(500, 5, { { time = 100, col = 3, kind = "default", sustain = 0 } }, nil)
ok(oneLog(l) == "state:up", "5-key lane 3 -> up (" .. oneLog(l) .. ")")
l = botTick(600, 5, { { time = 100, col = 4, kind = "default", sustain = 0 } }, nil)
ok(oneLog(l) == "state:right", "5-key lane 4 -> right (" .. oneLog(l) .. ")")
l = botTick(700, 5, { { time = 100, col = 3, kind = "Wiik3Punch", sustain = 0 } }, nil)
ok(oneLog(l) == "play:AttackAnim", "Wiik3Punch on lane 3 plays attack.anim (" .. oneLog(l) .. ")")
l = botTick(800, 4, { { time = 100, col = 2, kind = "parry", sustain = 0 } }, { name = "ParryAnim", looped = false })
ok(oneLog(l) == "state:up", "4-key parry kind stays a normal up note (" .. oneLog(l) .. ")")
botTick(900, 5, { { time = 100, col = 2, kind = "ParryNote", sustain = 400 } }, { name = "ParryAnim", looped = false })
ok(locked == true and botHoldUntil == 500 and lockedAnim and lockedAnim.name == "ParryAnim", "held parry locks and loops its anim")

-- box version: immortal + king hit use box attack, and parry falls back to box attack
local boxAtk = { name = "BoxAttackAnim", looped = false }
l = botTick(1000, 4, { { time = 100, col = 0, kind = "Wiik3Punch", sustain = 0 } }, nil, true, boxAtk)
ok(oneLog(l) == "play:BoxAttackAnim", "box version: immortal Wiik3Punch plays box attack.anim (" .. oneLog(l) .. ")")
l = botTick(1100, 5, { { time = 100, col = 3, kind = "Wiik3Punch", sustain = 0 } }, nil, true, boxAtk)
ok(oneLog(l) == "play:BoxAttackAnim", "box version: king hit Wiik3Punch plays box attack.anim (" .. oneLog(l) .. ")")
l = botTick(1200, 5, { { time = 100, col = 2, kind = "ParryNote", sustain = 0 } }, nil, true, boxAtk)
ok(oneLog(l) == "play:BoxAttackAnim", "box version: parry without parry.anim falls back to box attack.anim (" .. oneLog(l) .. ")")
l = botTick(1300, 5, { { time = 100, col = 2, kind = "ParryNote", sustain = 0 } }, { name = "ParryAnim", looped = false }, true, boxAtk)
ok(oneLog(l) == "play:ParryAnim", "box version: parry.anim still wins when loaded (" .. oneLog(l) .. ")")

print(string.format("king hit tests: %d passed, %d failed", passed, failed))
if failed > 0 then error("king hit tests failed") end
""")
Path(".build").mkdir(exist_ok=True)
Path(".build/test_kinghit.lua").write_text("".join(out), encoding="utf-8")
print("wrote .build/test_kinghit.lua", sum(len(x) for x in out), "chars")
