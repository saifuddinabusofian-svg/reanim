import sys
from pathlib import Path

NL = chr(10)
TAB = chr(9)

mod = Path("modules/silly_billy.lua").read_text(encoding="utf-8")
reanim = Path("source/reanim.lua").read_text(encoding="utf-8")


def between(src, a, b, name):
    i = src.find(a)
    if i < 0:
        sys.exit("missing anchor " + a + " (" + name + ")")
    j = src.find(b, i)
    if j < 0:
        sys.exit("missing end anchor " + b + " (" + name + ")")
    return src[i + len(a):j].strip(NL)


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

attack_code = between(mod, "-- >>> SBAttack >>>", "-- <<< SBAttack <<<", "SBAttack")
dodge_code = between(mod, "-- >>> SBDodge >>>", "-- <<< SBDodge <<<", "SBDodge")
block_code = between(mod, "-- >>> SBBlock >>>", "-- <<< SBBlock <<<", "SBBlock")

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

m_assets = mod[mod.find("m.Assets = {"):mod.find("m.Config = function")]

checks = [
    ("module: block anim name in ASSETS", 'block = "box block.anim"' in mod),
    ("module: loose block keys", "block = true, boxblock = true, boyboxblock = true" in mod
     and "block1 = { block1 = true, boxblock1 = true }" in mod
     and "block2 = { block2 = true, boxblock2 = true }" in mod
     and "block3 = { block3 = true, boxblock3 = true }" in mod),
    ("module: block file candidates", 'ASSETS.block, "boy box block.anim", "block.anim"' in mod
     and '"box block 1.anim", "block 1.anim"' in mod
     and '"box block 2.anim", "block 2.anim"' in mod
     and '"box block 3.anim", "block 3.anim"' in mod),
    ("module: block anims stay out of m.Assets", "block" not in m_assets.lower()),
    ("module: block slots loaded in m.Init",
     'for _, e in ipairs(BLOCK_SLOTS) do' in mod and 'animBlock[e.dir] = a' in mod),
    ("module: block direction mapping: block=up, block1=down, block2=left, block3=right",
     '{ slot = "block",  dir = "up" }' in mod and '{ slot = "block1", dir = "down" }' in mod
     and '{ slot = "block2", dir = "left" }' in mod and '{ slot = "block3", dir = "right" }' in mod),
    ("module: block anim chosen by cue direction",
     'bDir = NOTE_DIRS[bCue.col + 1]' in mod and 'ba = pickBlockAnim(animBlock, bDir)' in mod),
    ("module: block anims added to allAnims",
     'local a = animBlock[e.dir]\n\t\tif a then table.insert(allAnims, a) end' in mod),
    ("module: block anims cleared in m.Destroy", "animBlock = {}" in mod),
    ("module: block times built only for box songs",
     "botBlocks = buildBlockTimes(notes, opps)" in mod and "if boxSongActive() then" in mod),
    ("module: loadChart passes chart.opps through",
     "chart.notes, info, chart.events, chart.marks, chart.opps" in mod),
    ("module: alt notes use the reanimated boy anim", "altAnim = animReanim[dir]" in mod),
    ("module: block loop runs before the note loop",
     mod.find("if botBlocks and #botBlocks > 0 then") < mod.find("while botIndex <= #botNotes")),
    ("module: priority ladder dodge > attack / parry > alt note > box note / block (block = box-note rung)",
     "dodge > attack / parry > alt note > box note / block" in mod and "local function highKind(n, lanes)" in mod
     and "notes = dropAltNearHigh(clicked)" in mod and "local function canOverride(p)" in mod
     and "local function animLenMs(anim)" in mod and "lockedPrio = PRIO_ATTACK" in mod
     and "local bPrio = PRIO_NOTE" in mod and "PRIO_BLOCK" not in mod),
    ("module: parry falls back to box attack on box songs", "local pAnim = animParry or atkAnim" in mod),
    ("reanim: chart.opps exposed", "chart.opps = opps" in reanim
     and "local function opp(t, d, k)" in reanim and "opp(t, d, kind)" in reanim
     and "opp(n[1], raw, n[4])" in reanim),
]

out = []
out.append("""local passed, failed = 0, 0
local function ok(cond, msg)
	if cond then passed = passed + 1; print("ok   " .. msg)
	else failed = failed + 1; print("FAIL " .. msg) end
end
local AnimLib = {}
""")
for name, val in checks:
    out.append('ok(%s, "%s")' % ("true" if val else "false", name) + NL)

out.append(assets + NL + songs + NL)

# ---- part A: buildBlockTimes / altKind -------------------------------------
out.append("""
do
""")
out.append(dodge_code + NL)
out.append(attack_code + NL)
out.append(block_code + NL)
out.append("""
local t1 = buildBlockTimes({}, { { time = 300, col = 0 }, { time = 100, col = 1 } })
ok(#t1 == 2 and t1[1].time == 100 and t1[2].time == 300, "opponent notes sorted -> 2 block times")
ok(t1[1].col == 1 and t1[1].kind == nil, "block time keeps the note col and nil kind")

local d1 = buildBlockTimes({}, {
	{ time = 100, col = 0, kind = "left" },
	{ time = 200, col = 1, kind = "right" },
	{ time = 300, col = 2, kind = "dodge note" },
	{ time = 400, col = 3 },
	{ time = 500, col = 0, kind = "normal" },
})
ok(#d1 == 2 and d1[1].time == 400 and d1[2].time == 500, "dodge cues (left/right/dodge) dropped from blocks; nil + normal kept")

local d2 = buildBlockTimes({}, { { time = 100, col = 1 }, { time = 100, col = 2, kind = "hex note" } })
ok(#d2 == 1 and d2[1].time == 100, "two opponent notes at one time -> one block")

local d3 = buildBlockTimes({}, {
	{ time = 100, col = 1, kind = "hex note" },
	{ time = 100, col = 2, kind = "alt note" },
})
ok(#d3 == 1 and d3[1].time == 100 and altKind(d3[1].kind), "opponent alt + plain at one time -> alt kept")

local a1 = buildBlockTimes({ { time = 300, col = 0, kind = "alt note" } }, { { time = 300, col = 2 } })
ok(#a1 == 0, "player alt note at the same time -> block dropped (alt wins)")

local a2 = buildBlockTimes({ { time = 300, col = 0, kind = "alt note" } }, { { time = 304, col = 2 } })
ok(#a2 == 0, "player alt note 4 ms away -> block dropped")

local a3 = buildBlockTimes({ { time = 300, col = 0, kind = "alt note" } }, { { time = 320, col = 2 } })
ok(#a3 == 1 and a3[1].time == 320, "player alt note further away -> block stays")

ok(#buildBlockTimes({}, {}) == 0, "no opponent notes -> no blocks")
ok(#buildBlockTimes(nil, nil) == 0, "nil charts -> no blocks")

-- priority ladder: dodge > attack / parry > alt note > block
local h1 = buildBlockTimes({ { time = 300, col = 0, kind = "Blue Serious Punch" } }, { { time = 300, col = 2 } })
ok(#h1 == 0, "player attack note at the same time -> block dropped (attack wins)")
local h2 = buildBlockTimes({ { time = 300, col = 1, kind = "Wiik3Punch" } }, { { time = 304, col = 2 } })
ok(#h2 == 0, "player attack note 4 ms away -> block dropped")
local h3 = buildBlockTimes({ { time = 300, col = 0, kind = "Blue Serious Punch" } }, { { time = 320, col = 2 } })
ok(#h3 == 1 and h3[1].time == 320, "player attack note further away -> block stays")
local h4 = buildBlockTimes({ { time = 300, col = 2, kind = "ParryNote" } }, { { time = 300, col = 0 } })
ok(#h4 == 0, "player parry note at the same time -> block dropped")
local h5 = buildBlockTimes({
	{ time = 100, col = 4, kind = "default" },
	{ time = 300, col = 2, kind = "default" },
}, { { time = 300, col = 0 } })
ok(#h5 == 0, "5-key centre lane (col 2) at the same time -> block dropped")
local h6 = buildBlockTimes({
	{ time = 100, col = 4, kind = "default" },
	{ time = 300, col = 2, kind = "default" },
}, { { time = 300, col = 2, kind = "alt note" }, { time = 500, col = 0 } })
ok(#h6 == 1 and h6[1].time == 500, "opponent alt block cue next to a centre-lane note -> dropped too")

local ad1 = dropAltNearHigh({
	{ time = 300, col = 0, kind = "alt note" },
	{ time = 300, col = 1, kind = "Blue Serious Punch" },
})
ok(#ad1 == 1 and ad1[1].kind == "Blue Serious Punch", "alt note dropped next to an attack note")
local ad2 = dropAltNearHigh({
	{ time = 300, col = 0, kind = "alt note" },
	{ time = 300, col = 1, kind = "ParryNote" },
})
ok(#ad2 == 1 and ad2[1].kind == "ParryNote", "alt note dropped next to a parry note")
local ad3 = dropAltNearHigh({
	{ time = 300, col = 0, kind = "alt note" },
	{ time = 300, col = 1, kind = "normal" },
})
ok(#ad3 == 2, "alt note kept when no attack / parry note is near")
local ad4 = dropAltNearHigh({
	{ time = 100, col = 4, kind = "default" },
	{ time = 300, col = 0, kind = "alt note" },
	{ time = 305, col = 2, kind = "default" },
})
ok(#ad4 == 2 and ad4[1].col == 4, "5-key centre lane 5 ms away -> alt note dropped")
print("block time tests done")
end
""")

# ---- part B: bot update with block loop + alt notes ------------------------
out.append(NL + "do" + NL)
out.append(dodge_code + NL)
out.append(attack_code + NL)
out.append("local locked, lockedAnim, lockedPrio, pressAnim, botHoldUntil = false, nil, 0, nil, nil" + NL)
out.append("local PRIO_BLOCK, PRIO_NOTE, PRIO_ALT, PRIO_ATTACK, PRIO_DODGE = 1, 2, 3, 4, 5" + NL)
out.append(block_code + NL)
out.append("""
animDodge = { name = "DodgeAnim", looped = false }
animDodge2 = { name = "DodgeAnim2", looped = false }
animAttack = { name = "AttackAnim", looped = false }
animBoxAttack = { name = "BoxAttackAnim", looped = false }
local blockUp = { name = "BlockUp", looped = false, track = { Time = 0.4 } }
local blockDown = { name = "BlockDown", looped = false, track = { Time = 0.5 } }
local blockLeft = { name = "BlockLeft", looped = false, track = { Time = 0.6 } }
local blockRight = { name = "BlockRight", looped = false, track = { Time = 0.7 } }
local function allBlocks() return { up = blockUp, down = blockDown, left = blockLeft, right = blockRight } end
animBlock = allBlocks()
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
out.append(update_code)
out.append("""
	return log
end

local function resetRun(notes, dodges, blocks)
	botNotes = notes
	botIndex = 1
	botDodges = dodges or {}
	botDodgeIndex = 1
	botBlocks = blocks or {}
	botBlockIndex = 1
	dodgeHoldMs = 400
	dodgeHoldMs2 = 550
	animBlock = allBlocks()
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

-- 1. opponent note -> a block anim, held for its own track length
resetRun({}, {}, { { time = 200, col = 0 } })
local l = botTick(200)
local p1 = l[1] or ""
ok(p1 == "play:BlockLeft", "opponent note col 0 (left) -> box block 2 anim (" .. p1 .. ")")
ok(locked == true and lockedAnim == blockLeft, "left block anim locks")
ok(botHoldUntil == 200 + 600, "block holds for its own track length (600 ms)")

-- 1b. direction mapping: left->block2, down->block1, up->base block, right->block3
for _, tc in ipairs({
	{ col = 0, want = "BlockLeft", a = blockLeft },
	{ col = 1, want = "BlockDown", a = blockDown },
	{ col = 2, want = "BlockUp", a = blockUp },
	{ col = 3, want = "BlockRight", a = blockRight },
}) do
	resetRun({}, {}, { { time = 200, col = tc.col } })
	l = botTick(200)
	ok(#l == 1 and l[1] == "play:" .. tc.want and lockedAnim == tc.a,
		"opponent col " .. tc.col .. " -> " .. tc.want)
end

-- 2. the hold ends at its length -> idle
resetRun({}, {}, { { time = 200, col = 0 } })
botTick(200)
wantHold = botHoldUntil - 200
l = botTick(200 + wantHold - 1)
ok(#l == 0 and locked == true, "block still held 1 ms before the end")
l = botTick(200 + wantHold)
ok(#l == 1 and l[1] == "state:idle" and locked == false, "block hold ends -> idle")

-- 3. a player note interrupts the block hold instead of being skipped
resetRun({ { time = 300, col = 1, sustain = 0 } }, {}, { { time = 200, col = 0 } })
botTick(200)
l = botTick(300)
ok(#l == 1 and l[1] == "state:down", "player note interrupts the block hold (block sits on the box-note rung)")
ok(locked == false, "the interrupting note does not stay locked")

-- 3b. block cues chain like box notes: the next opponent note restarts the block
resetRun({}, {}, { { time = 200, col = 0 }, { time = 300, col = 2 } })
l = botTick(200)
ok(#l == 1 and l[1] == "play:BlockLeft" and lockedPrio == PRIO_NOTE, "first block locks on the box-note rung")
l = botTick(300)
ok(#l == 1 and l[1] == "play:BlockUp" and lockedAnim == blockUp, "second opponent note cuts the first block (same rung as a box note)")
ok(botHoldUntil == 300 + 400, "second block holds for its own track length (400 ms)")

-- 3c. a block cue cuts a held box note, the same way the next box note does
resetRun({ { time = 100, col = 1, sustain = 500 } }, {}, { { time = 300, col = 3 } })
__boxSong = true
l = botTick(100)
ok(#l == 1 and l[1] == "state:down" and locked == true, "held box note locks at the box-note rung")
l = botTick(300)
ok(#l == 1 and l[1] == "play:BlockRight" and lockedAnim == blockRight, "block cue cuts a held box note (same rung)")
ok(botHoldUntil == 300 + 700, "cut-in block holds for its own track length (700 ms)")

-- 3d. block cue inside an alt lock is skipped (alt is higher than a box note)
resetRun({ { time = 100, col = 0, sustain = 0, kind = "alt note" } }, {}, { { time = 200, col = 1 } })
animReanim.left = { name = "ReLeft", looped = false, track = { Time = 0.5 } }
l = botTick(100)
ok(#l == 1 and l[1] == "play:ReLeft" and lockedPrio == PRIO_ALT, "alt note locks its anim")
l = botTick(200)
ok(#l == 0 and botBlockIndex == 2 and lockedAnim == animReanim.left, "block cue inside the alt lock is skipped")
animReanim.left = { name = "ReLeft", looped = false }

-- 3e. block cue inside an attack lock is skipped
resetRun({ { time = 100, col = 1, sustain = 0, kind = "Blue Serious Punch" } }, {}, { { time = 200, col = 0 } })
animAttack = { name = "AttackAnim", looped = false, track = { Time = 0.5 } }
l = botTick(100)
ok(#l == 1 and l[1] == "play:AttackAnim" and lockedPrio == PRIO_ATTACK, "attack locks its anim")
l = botTick(200)
ok(#l == 0 and botBlockIndex == 2 and lockedAnim == animAttack, "block cue inside the attack lock is skipped")

-- 4. alt note plays the reanimated boy anim straight (no box override, no roll)
resetRun({ { time = 100, col = 0, kind = "alt note", sustain = 0 } }, {}, {})
l = botTick(100)
ok(#l == 1 and l[1] == "play:ReLeft", "alt note -> reanimated boy anim")
ok(pressAnim and pressAnim.name == "ReLeft", "alt note sets the reanim anim as pressAnim")

-- 5. alt note at the same time as an opponent note: alt fires, block does not
local blkTimes = buildBlockTimes({ { time = 300, col = 0, kind = "alt note" } }, { { time = 300, col = 2 } })
resetRun({ { time = 300, col = 0, kind = "alt note", sustain = 0 } }, {}, blkTimes)
l = botTick(300)
ok(#l == 1 and l[1] == "play:ReLeft", "same timestamp: alt note wins, block dropped")

-- 6. opponent alt-kind note -> reanimated boy anim (outranks block)
resetRun({}, {}, buildBlockTimes({}, { { time = 200, col = 0, kind = "alt note" } }))
l = botTick(200)
ok(#l == 1 and l[1] == "play:ReLeft", "opponent alt-kind note -> reanimated boy anim")

-- 7. held alt note loops the reanim anim for the sustain
resetRun({ { time = 100, col = 2, sustain = 500, kind = "alt note" } }, {}, {})
l = botTick(100)
ok(#l == 1 and l[1] == "play:ReUp", "held alt note -> reanimated boy anim")
ok(locked == true and lockedAnim == animReanim.up and animReanim.up.looped == true, "held alt note locks + loops")
ok(botHoldUntil == 600, "held alt note holds until 600")
l = botTick(600)
ok(#l == 1 and l[1] == "state:idle" and locked == false, "alt hold ends at 600")
ok(animReanim.up.looped == false, "alt loop stops when the hold ends")

-- 8. dodge wins over a block at the same timestamp
resetRun({}, { 300 }, { { time = 300, col = 0 } })
l = botTick(300)
ok(#l == 1 and (l[1] == "play:DodgeAnim" or l[1] == "play:DodgeAnim2"), "dodge wins over block at the same time")

-- 9. block inside the dodge hold is dropped
resetRun({}, { 300 }, { { time = 400, col = 0 } })
botTick(300)
l = botTick(400)
ok(#l == 0 and botBlockIndex == 2, "block inside the dodge hold is dropped")

-- 10. alt anim missing -> block fallback
resetRun({}, {}, { { time = 200, col = 0, kind = "alt note" } })
local keepLeft = animReanim.left
animReanim.left = nil
l = botTick(200)
p1 = l[1] or ""
ok(p1 == "play:BlockLeft", "alt anim missing -> falls back to the left block anim")
animReanim.left = keepLeft

-- 11. no block anims -> cue consumed, nothing plays
resetRun({}, {}, { { time = 200, col = 0 } })
animBlock = {}
l = botTick(200)
ok(#l == 0 and botBlockIndex == 2 and locked == false, "no block anims -> cue consumed, nothing plays")

-- 12. one block anim -> always that one, hold from its track
resetRun({}, {}, { { time = 200, col = 2 } })
animBlock = { up = blockUp }
l = botTick(200)
ok(#l == 1 and l[1] == "play:BlockUp" and botHoldUntil == 600, "one block anim -> BlockUp with a 400 ms hold")

-- 12b. missing direction anim falls back to the base up block
resetRun({}, {}, { { time = 200, col = 1 } })
animBlock = { up = blockUp, left = blockLeft }
l = botTick(200)
ok(#l == 1 and l[1] == "play:BlockUp", "missing down block -> falls back to the base up block")

-- 13. player punch note on a box song wins over a block at the same time
resetRun({ { time = 200, col = 0, kind = "Blue Serious Punch", sustain = 0 } }, {}, { { time = 200, col = 1, kind = "Orange Normal Punch" } })
__boxSong = true
l = botTick(200)
ok(#l == 2 and l[1] == "play:BlockDown" and l[2] == "play:BoxAttackAnim", "player punch note wins over the down block at the same time")

-- 14. opponent punch kind still counts as a block cue
local pTimes = buildBlockTimes({}, { { time = 200, col = 0, kind = "Orange Normal Punch" } })
ok(#pTimes == 1 and pTimes[1].time == 200, "opponent punch kind counts as a block cue")


-- 15. anim override: alt note locks the reanim anim for its full track length
resetRun({ { time = 100, col = 0, sustain = 0, kind = "alt note" }, { time = 300, col = 1, sustain = 0 } }, {}, {})
animReanim.left = { name = "ReLeft", looped = false, track = { Time = 0.5 } }
l = botTick(100)
ok(#l == 1 and l[1] == "play:ReLeft" and locked == true and lockedPrio == PRIO_ALT, "alt note locks the reanim anim (alt priority)")
ok(botHoldUntil == 600, "alt lock is the full track length (500 ms)")
l = botTick(300)
ok(#l == 0 and botIndex == 3 and locked == true, "plain note inside the alt lock is skipped")
l = botTick(600)
ok(#l == 1 and l[1] == "state:idle" and locked == false, "alt lock ends at 600")
animReanim.left = { name = "ReLeft", looped = false }

-- 16. attack overrides an alt lock (higher beats lower) and keeps its own full length
resetRun({ { time = 100, col = 0, sustain = 0, kind = "alt note" }, { time = 300, col = 1, sustain = 0, kind = "Blue Serious Punch" } }, {}, {})
animAttack = { name = "AttackAnim", looped = false, track = { Time = 0.5 } }
l = botTick(100)
ok(#l == 1 and l[1] == "play:ReLeft", "alt starts first")
l = botTick(300)
ok(#l == 1 and l[1] == "play:AttackAnim" and locked == true and lockedPrio == PRIO_ATTACK, "attack overrides the alt lock")
ok(botHoldUntil == 800, "attack lock is the full track length (500 ms)")

-- 17. alt note is skipped inside an attack lock (lower priority)
resetRun({ { time = 100, col = 1, sustain = 0, kind = "Blue Serious Punch" }, { time = 300, col = 0, sustain = 0, kind = "alt note" } }, {}, {})
animAttack = { name = "AttackAnim", looped = false, track = { Time = 0.5 } }
l = botTick(100)
ok(#l == 1 and l[1] == "play:AttackAnim" and botHoldUntil == 600, "attack starts with its full track length")
l = botTick(300)
ok(#l == 0 and botIndex == 3 and lockedAnim == animAttack, "alt note inside the attack lock is skipped")

-- 18. a second attack note inside the attack lock is skipped too (same priority)
resetRun({ { time = 100, col = 1, sustain = 0, kind = "Blue Serious Punch" }, { time = 300, col = 2, sustain = 0, kind = "Orange Normal Punch" } }, {}, {})
animAttack = { name = "AttackAnim", looped = false, track = { Time = 0.5 } }
l = botTick(100)
ok(#l == 1 and l[1] == "play:AttackAnim", "first attack plays")
l = botTick(300)
ok(#l == 0 and botIndex == 3, "second attack at the same priority is skipped (first plays its full anim)")
l = botTick(600)
ok(#l == 1 and l[1] == "state:idle" and locked == false, "attack lock ends at 600")

-- 19. after the attack lock ends the next attack note plays normally
resetRun({ { time = 100, col = 1, sustain = 0, kind = "Blue Serious Punch" }, { time = 600, col = 2, sustain = 0, kind = "Orange Normal Punch" } }, {}, {})
animAttack = { name = "AttackAnim", looped = false, track = { Time = 0.5 } }
l = botTick(100)
ok(#l == 1 and l[1] == "play:AttackAnim" and botHoldUntil == 600, "attack lock holds until 600")
l = botTick(600)
ok(#l == 2 and l[1] == "state:idle" and l[2] == "play:AttackAnim", "next attack note plays once the lock has ended")

-- 20. dodge still overrides an attack lock (top priority)
resetRun({ { time = 100, col = 1, sustain = 0, kind = "Blue Serious Punch" } }, { 300 }, {})
animAttack = { name = "AttackAnim", looped = false, track = { Time = 0.5 } }
l = botTick(100)
ok(#l == 1 and l[1] == "play:AttackAnim", "attack starts")
l = botTick(300)
ok(#l == 1 and (l[1] == "play:DodgeAnim" or l[1] == "play:DodgeAnim2"), "dodge overrides the attack lock")

print(string.format("block tests: %d passed, %d failed", passed, failed))
if failed > 0 then error("block tests failed") end
end
""")

Path(".build").mkdir(exist_ok=True)
Path(".build/test_block.lua").write_text("".join(out), encoding="utf-8")
print("wrote .build/test_block.lua", sum(len(x) for x in out), "chars")
