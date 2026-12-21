import sys
from pathlib import Path

mod_path = Path("modules/silly_billy.lua")
reanim_path = Path("source/reanim.lua")


def ind(l):
    return l[: len(l) - len(l.lstrip(" \t"))]


def sub(lines, s, desc):
    hits = [i for i, l in enumerate(lines) if s in l]
    if len(hits) != 1:
        sys.exit("block anchor %s: expected 1 line with %r, found %d" % (desc, s, len(hits)))
    return hits[0]


def eq(lines, s, desc):
    hits = [i for i, l in enumerate(lines) if l.strip() == s]
    if len(hits) != 1:
        sys.exit("block anchor %s: expected 1 line %r, found %d" % (desc, s, len(hits)))
    return hits[0]


def eq2(lines, s1, s2, desc):
    hits = [i for i, l in enumerate(lines)
            if l.strip() == s1 and i + 1 < len(lines) and lines[i + 1].strip() == s2]
    if len(hits) != 1:
        sys.exit("block anchor %s: expected 1 pair %r/%r, found %d" % (desc, s1, s2, len(hits)))
    return hits[0]


def blk(rel, indent):
    return [indent + r if r else "" for r in rel]


def ins_after(lines, i, rel):
    ind0 = ind(lines[i])
    lines[i + 1:i + 1] = blk(rel, ind0)


def ins_before(lines, i, rel):
    ind0 = ind(lines[i])
    lines[i:i] = blk(rel, ind0)


def rep(lines, i, n, rel):
    ind0 = ind(lines[i])
    lines[i:i + n] = blk(rel, ind0)


# ---- reanim.lua: every opponent-side note exposed as chart.opps ----------
R = reanim_path.read_text(encoding="utf-8").split("\n")
if "chart.opps" in "\n".join(R):
    print("reanim.lua: chart opps already applied")
else:
    i = eq(R, "local function push(t, d, l, k)", "opps")
    ins_before(R, i, [
        "-- ChartOpps: every opponent-side note (kind or not), for block cues",
        "local opps = {}",
        "local oppCount = 0",
        "local function opp(t, d, k)",
        "\tif type(t) ~= \"number\" or type(d) ~= \"number\" then return end",
        "\toppCount += 1",
        "\topps[oppCount] = { time = t, col = math.floor(d) % 4, kind = k }",
        "end",
    ])

    i = eq(R, "mark(t, d, kind)", "flat opp")
    ins_after(R, i, ["opp(t, d, kind)"])

    i = eq2(R, "elseif raw > 3 then", "mark(n[1], raw, n[4])", "section opp")
    rep(R, i, 2, [
        "else",
        "\tif raw > 3 then",
        "\t\tmark(n[1], raw, n[4])",
        "\tend",
        "\topp(n[1], raw, n[4])",
    ])

    i = eq(R, "chart.marks = marks", "opps sort")
    ins_after(R, i, [
        "table.sort(opps, function(a, b)",
        "\tif a.time == b.time then",
        "\t\treturn a.col < b.col",
        "\tend",
        "\treturn a.time < b.time",
        "end)",
        "chart.opps = opps",
    ])

    reanim_path.write_text("\n".join(R), encoding="utf-8")
    print("reanim.lua: chart opps added (%d chars)" % len("\n".join(R)))


# ---- silly_billy.lua: block anims, alt notes, priority -------------------
B = mod_path.read_text(encoding="utf-8").split("\n")
if ">>> SBBlock >>>" in "\n".join(B):
    print("silly_billy: block patch already applied")
else:
    i = sub(B, 'boxattack = "box attack.anim"', "assets")
    ins_after(B, i, ['block = "box block.anim", -- Bot Play opponent block anim (box songs)'])

    i = eq(B, "boxattack = { boxattack = true },", "keys")
    ins_after(B, i, [
        "block  = { boxblock = true, boyboxblock = true },",
        "block1 = { boxblock1 = true },",
        "block2 = { boxblock2 = true },",
        "block3 = { boxblock3 = true },",
    ])

    i = sub(B, "boxattack = { ASSETS.boxattack", "files")
    ins_after(B, i, [
        'block  = { ASSETS.block, "boy box block.anim" },',
        'block1 = { "box block 1.anim" },',
        'block2 = { "box block 2.anim" },',
        'block3 = { "box block 3.anim" },',
    ])

    i = eq(B, "local animBoxAttack = nil", "locals")
    ins_after(B, i, ["local animBlock = {}"])

    i = sub(B, "local dodgeHoldMs2", "state")
    ins_after(B, i, ["local botBlocks     = nil", "local botBlockIndex = 1"])

    i = eq(B, "local function playMusic(fileName)", "sbblock")
    ins_before(B, i, [
        "-- >>> SBBlock >>>",
        "-- opponent block (box songs): every opponent-side chart note makes the",
        "-- player play a block anim (box block.anim, or box block 1/2/3.anim",
        "-- picked at random). same timestamp priority: dodge > alt note > block",
        "local function altKind(k)",
        "\tlocal s = tostring(k or \"\"):lower()",
        "\tif s == \"\" then return false end",
        "\treturn s:find(\"alt\", 1, true) ~= nil",
        "end",
        "",
        "local function buildBlockTimes(notes, opps)",
        "\tlocal altTimes = {}",
        "\tfor _, n in ipairs(notes or {}) do",
        "\t\tif type(n) == \"table\" and altKind(n.kind) and type(n.time) == \"number\" then",
        "\t\t\taltTimes[#altTimes + 1] = n.time",
        "\t\tend",
        "\tend",
        "\ttable.sort(altTimes)",
        "\tlocal function altNear(t)",
        "\t\tfor _, at in ipairs(altTimes) do",
        "\t\t\tif math.abs(at - t) <= 5 then return true end",
        "\t\t\tif at > t + 5 then break end",
        "\t\tend",
        "\t\treturn false",
        "\tend",
        "\tlocal times = {}",
        "\tfor _, m in ipairs(opps or {}) do",
        "\t\tif type(m) == \"table\" and type(m.time) == \"number\" then",
        "\t\t\tif not (hasDodgeWord(m.kind) or markIsDodge(m.kind) or attackKind(m.kind)) then",
        "\t\t\t\ttimes[#times + 1] = m.time",
        "\t\t\tend",
        "\t\tend",
        "\tend",
        "\ttable.sort(times, function(a, b) return a < b end)",
        "\tlocal out = {}",
        "\tfor _, t in ipairs(times) do",
        "\t\tif not altNear(t) and (#out == 0 or out[#out] ~= t) then",
        "\t\t\tout[#out + 1] = t",
        "\t\tend",
        "\tend",
        "\treturn out",
        "end",
        "-- <<< SBBlock <<<",
        "",
    ])

    i = sub(B, "return chart.notes, info, chart.events, chart.marks end", "loadchart")
    B[i] = B[i].replace("chart.marks end", "chart.marks, chart.opps end")

    i = sub(B, "local notes, info, events, marks = loadChart(song)", "botstart vars")
    B[i] = B[i].replace("events, marks = loadChart", "events, marks, opps = loadChart")

    i = sub(B, "botDodges = buildDodgeTimes(song, notes, events, marks)", "botstart dodges")
    ins_after(B, i, [
        "botBlocks = nil",
        "botBlockIndex = 1",
        "if boxSongActive() then",
        "\tbotBlocks = buildBlockTimes(notes, opps)",
        "end",
    ])

    i = eq2(B, "botDodgeIndex = 1", "botRelease()", "botstart reset")
    ind0 = ind(B[i])
    B[i + 1:i + 1] = blk(["botBlocks = nil", "botBlockIndex = 1"], ind0)

    i = eq(B, "playMusic(song.file)", "botstart label")
    ins_before(B, i, [
        "if botBlocks and #botBlocks > 0 then",
        "\tif #animBlock > 0 then",
        "\t\tinfo = tostring(info) .. \" + \" .. #botBlocks .. \" blocks (\" .. #animBlock .. \" anims)\"",
        "\telse",
        "\t\tinfo = tostring(info) .. \" (block anim missing: \" .. ASSETS.block .. \" / box block 1-3.anim)\"",
        "\t\twarn(\"[SillyBilly] block anims not found (\" .. ASSETS.block .. \" / box block 1-3.anim)\")",
        "\tend",
        "end",
    ])

    i = eq2(B, 'botDodgeIndex = 1', 'setState("idle")', "botplay off")
    ind0 = ind(B[i])
    B[i + 1:i + 1] = blk(["botBlocks = nil", "botBlockIndex = 1"], ind0)

    i = sub(B, 'animBoxAttack = findBoxAnim("boxattack")', "init load")
    ins_after(B, i, [
        "animBlock = {}",
        'for _, slot in ipairs({ "block", "block1", "block2", "block3" }) do',
        "\tlocal a = findBoxAnim(slot)",
        "\tif a and a.track then",
        "\t\tlocal dup = false",
        "\t\tfor _, b in ipairs(animBlock) do",
        "\t\t\tif b == a then dup = true end",
        "\t\tend",
        "\t\tif not dup then table.insert(animBlock, a) end",
        "\tend",
        "end",
    ])

    i = eq2(B, "if a then table.insert(allAnims, a) end", "end", "allanims")
    j = i + 1
    ind0 = ind(B[j])
    B[j + 1:j + 1] = blk([
        "for _, a in ipairs(animBlock) do",
        "\tif a then table.insert(allAnims, a) end",
        "end",
    ], ind0)

    i = eq2(B, "botIndex = 1", "botDodgeIndex = 1", "loop reset")
    ind0 = ind(B[i])
    B[i + 1:i + 1] = blk(["botBlockIndex = 1"], ind0)

    i = eq(B, "while botIndex <= #botNotes and botNotes[botIndex].time <= nowMs do", "block loop")
    ins_before(B, i, [
        "-- opponent block (box songs): an opponent note makes the player play a",
        "-- block anim; same timestamp priority: dodge > alt note > block",
        "if botBlocks and #botBlocks > 0 then",
        "\tlocal bDue = false",
        "\twhile botBlockIndex <= #botBlocks and nowMs >= botBlocks[botBlockIndex] do",
        "\t\tbotBlockIndex = botBlockIndex + 1",
        "\t\tbDue = true",
        "\tend",
        "\tif bDue then",
        "\t\tlocal ba = nil",
        "\t\tif animBlock and #animBlock > 0 then",
        "\t\t\tif #animBlock == 1 then",
        "\t\t\t\tba = animBlock[1]",
        "\t\t\telse",
        "\t\t\t\tba = animBlock[math.random(#animBlock)]",
        "\t\t\tend",
        "\t\tend",
        "\t\tif ba and not locked then",
        "\t\t\tforcePlay(ba, true)",
        "\t\t\tlocked = true",
        "\t\t\tlockedAnim = ba",
        "\t\t\tlockedAnim.looped = false",
        "\t\t\tlocal hold = 400",
        "\t\t\tlocal okLen, len = pcall(function()",
        "\t\t\t\tlocal tr = ba.track",
        "\t\t\t\treturn tr and (tr.Time or tr.Duration or tr.time)",
        "\t\t\tend)",
        "\t\t\tif okLen and type(len) == \"number\" and len > 0 then",
        "\t\t\t\thold = math.clamp(len * 1000, 150, 800)",
        "\t\t\tend",
        "\t\t\tbotHoldUntil = nowMs + hold",
        "\t\tend",
        "\tend",
        "end",
        "",
    ])

    i = eq(B, "if not (locked and (lockedAnim == animDodge or lockedAnim == animDodge2)) then", "skip")
    rep(B, i, 1, [
        "local skipNote = locked and (lockedAnim == animDodge or lockedAnim == animDodge2)",
        "if not skipNote and locked and lockedAnim and animBlock then",
        "\tfor _, b in ipairs(animBlock) do",
        "\t\tif b == lockedAnim then skipNote = true; break end",
        "\tend",
        "end",
        "if not skipNote then",
    ])

    i = eq(B, "local dir = NOTE_DIRS[n.col + 1]", "alt note")
    seq = [B[i + k].strip() for k in range(4)]
    if seq[1:] != ["if dir then", "if locked then botRelease() end", "setState(dir)"]:
        sys.exit("block anchor alt note mismatch: %r" % (seq,))
    rep(B, i, 4, [
        "local dir = NOTE_DIRS[n.col + 1]",
        "if dir then",
        "\tif locked then botRelease() end",
        "\tlocal nk = tostring(n.kind or \"\"):lower()",
        "\tlocal altAnim = nil",
        "\tif nk ~= \"\" and nk:find(\"alt\", 1, true) ~= nil and animReanim then",
        "\t\taltAnim = animReanim[dir]",
        "\tend",
        "\tif altAnim then",
        "\t\t-- alt note: the reanimated boy anim straight (no box override)",
        "\t\tstate = dir",
        "\t\tpressDir = dir",
        "\t\tpressTime = os.clock()",
        "\t\tpressAnim = altAnim",
        "\t\theldDir = dir",
        "\t\tforcePlay(altAnim, true)",
        "\telse",
        "\t\tsetState(dir)",
        "\tend",
    ])

    i = eq2(B, "animBoxAttack = nil", "animReanim = {}", "destroy")
    ins_after(B, i, ["animBlock = {}"])

    hits = [k for k, l in enumerate(B) if l.strip() == "botDodges = nil; botDodgeIndex = 1"]
    if len(hits) != 2:
        sys.exit("block anchor reset lines: found %d" % len(hits))
    for k in reversed(hits):
        ind0 = ind(B[k])
        B[k + 1:k + 1] = [ind0 + "botBlocks = nil; botBlockIndex = 1"]

    mod_path.write_text("\n".join(B), encoding="utf-8")
    print("silly_billy: block anims + alt notes added (%d bytes)" % len("\n".join(B).encode("utf-8")))
