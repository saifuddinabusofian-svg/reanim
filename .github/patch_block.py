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
    lines[i + 1:i + 1] = blk(rel, ind(lines[i]))


def ins_before(lines, i, rel):
    lines[i:i] = blk(rel, ind(lines[i]))


def ins_after_idx(lines, j, rel):
    lines[j + 1:j + 1] = blk(rel, ind(lines[j]))


def rep(lines, i, n, rel):
    lines[i:i + n] = blk(rel, ind(lines[i]))


# ---- reanim.lua: every opponent-side note exposed as chart.opps ----------
R = reanim_path.read_text(encoding="utf-8").split(chr(10))
if "chart.opps" in chr(10).join(R):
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
        "end",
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

    reanim_path.write_text(chr(10).join(R), encoding="utf-8")
    print("reanim.lua: chart opps added (%d chars)" % len(chr(10).join(R)))


# ---- silly_billy.lua: block anims, alt notes, priority -------------------
B = mod_path.read_text(encoding="utf-8").split(chr(10))
if ">>> SBBlock >>>" in chr(10).join(B):
    print("silly_billy: block patch already applied")
else:
    i = sub(B, 'boxattack = "box attack.anim"', "assets")
    ins_after(B, i, ['block = "box block.anim", -- Bot Play opponent block anims (box songs)'])

    i = eq(B, "boxattack = { boxattack = true },", "keys")
    ins_after(B, i, [
        "block  = { block = true, boxblock = true, boyboxblock = true },",
        "block1 = { block1 = true, boxblock1 = true },",
        "block2 = { block2 = true, boxblock2 = true },",
        "block3 = { block3 = true, boxblock3 = true },",
    ])

    i = sub(B, "boxattack = { ASSETS.boxattack", "files")
    ins_after(B, i, [
        'block  = { ASSETS.block, "boy box block.anim", "block.anim" },',
        'block1 = { "box block 1.anim", "block 1.anim" },',
        'block2 = { "box block 2.anim", "block 2.anim" },',
        'block3 = { "box block 3.anim", "block 3.anim" },',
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
        "\tlocal raw = {}",
        "\tfor _, m in ipairs(opps or {}) do",
        "\t\tif type(m) == \"table\" and type(m.time) == \"number\" then",
        "\t\t\tif not (hasDodgeWord(m.kind) or markIsDodge(m.kind)) then",
        "\t\t\t\traw[#raw + 1] = m",
        "\t\t\tend",
        "\t\tend",
        "\tend",
        "\ttable.sort(raw, function(a, b)",
        "\t\tif a.time == b.time then return a.col < b.col end",
        "\t\treturn a.time < b.time",
        "\tend)",
        "\tlocal out = {}",
        "\tfor _, m in ipairs(raw) do",
        "\t\tlocal t = m.time",
        "\t\tif not altNear(t) then",
        "\t\t\tlocal last = out[#out]",
        "\t\t\tif last and last.time == t then",
        "\t\t\t\tif altKind(m.kind) then",
        "\t\t\t\t\tlast.kind = m.kind",
        "\t\t\t\t\tlast.col = m.col",
        "\t\t\t\tend",
        "\t\t\telse",
        "\t\t\t\tout[#out + 1] = { time = t, col = m.col, kind = m.kind }",
        "\t\t\tend",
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
    ins_after_idx(B, i + 1, ["botBlocks = nil", "botBlockIndex = 1"])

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

    i = eq2(B, "botDodgeIndex = 1", 'setState("idle")', "botplay off")
    ins_after_idx(B, i + 1, ["botBlocks = nil", "botBlockIndex = 1"])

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
    ins_after_idx(B, i + 1, [
        "for _, a in ipairs(animBlock) do",
        "\tif a then table.insert(allAnims, a) end",
        "end",
    ])

    i = eq2(B, "botIndex = 1", "botDodgeIndex = 1", "loop reset")
    ins_after_idx(B, i + 1, ["botBlockIndex = 1"])

    i = eq(B, "while botIndex <= #botNotes and botNotes[botIndex].time <= nowMs do", "block loop")
    ins_before(B, i, [
        "-- opponent block (box songs): an opponent note makes the player play a",
        "-- block anim; same timestamp priority: dodge > alt note > block",
        "if botBlocks and #botBlocks > 0 then",
        "\tlocal bAlt, bBlock = nil, false",
        "\twhile botBlockIndex <= #botBlocks and nowMs >= botBlocks[botBlockIndex].time do",
        "\t\tlocal e = botBlocks[botBlockIndex]",
        "\t\tbotBlockIndex = botBlockIndex + 1",
        "\t\tif altKind(e.kind) then",
        "\t\t\tbAlt = e",
        "\t\telse",
        "\t\t\tbBlock = true",
        "\t\tend",
        "\tend",
        "\tif not locked and (bAlt or bBlock) then",
        "\t\tlocal ba = nil",
        "\t\tif bAlt then",
        "\t\t\tlocal bDir = NOTE_DIRS[bAlt.col + 1]",
        "\t\t\tif bDir and animReanim then ba = animReanim[bDir] end",
        "\t\tend",
        "\t\tif not ba and animBlock and #animBlock > 0 then",
        "\t\t\tif #animBlock == 1 then",
        "\t\t\t\tba = animBlock[1]",
        "\t\t\telse",
        "\t\t\t\tba = animBlock[math.random(#animBlock)]",
        "\t\t\tend",
        "\t\tend",
        "\t\tif ba then",
        "\t\t\tforcePlay(ba, true)",
        "\t\t\tlocked = true",
        "\t\t\tlockedAnim = ba",
        "\t\t\tlockedAnim.looped = false",
        "\t\t\tlocal bHold = 400",
        "\t\t\tlocal bOk, bLen = pcall(function()",
        "\t\t\t\tlocal tr = ba.track",
        "\t\t\t\treturn tr and (tr.Time or tr.Duration or tr.time)",
        "\t\t\tend)",
        "\t\t\tif bOk and type(bLen) == \"number\" and bLen > 0 then",
        "\t\t\t\tbHold = math.clamp(bLen * 1000, 150, 800)",
        "\t\t\tend",
        "\t\t\tbotHoldUntil = nowMs + bHold",
        "\t\tend",
        "\tend",
        "end",
        "",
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
        "\t\t-- alt note: the reanimated boy anim straight (no box / reanimated roll)",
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
    ins_after_idx(B, i, ["animBlock = {}"])

    hits = [k for k, l in enumerate(B) if l.strip() == "botDodges = nil; botDodgeIndex = 1"]
    if len(hits) != 2:
        sys.exit("block anchor reset lines: found %d" % len(hits))
    for k in reversed(hits):
        ins_after_idx(B, k, ["botBlocks = nil; botBlockIndex = 1"])

    mod_path.write_text(chr(10).join(B), encoding="utf-8")
    print("silly_billy: block anims + alt notes added (%d bytes)" % len(chr(10).join(B).encode("utf-8")))
