import sys
from pathlib import Path

src_path = Path(sys.argv[1])
out_path = Path(sys.argv[2])
src = src_path.read_text(encoding="utf-8")

if "SBDodge" in src:
    print("silly_billy: dodge patch already applied")
    sys.exit(0)


def swap(name, old, new):
    global src
    n = src.count(old)
    if n != 1:
        sys.exit("dodge anchor %s: expected 1 occurrence, found %d" % (name, n))
    src = src.replace(old, new, 1)


# 1. ASSETS: dodge anim names (dodge.anim + second dodge_2.anim, 50% chance)
swap("assets dodge",
     '\tdown  = "boy down.anim",\n',
     '\tdown  = "boy down.anim",\n'
     '\tdodge  = "dodge.anim", -- Bot Play dodge anim (rename to your file)\n'
     '\tdodge2 = "dodge_2.anim", -- second dodge anim: 50% chance instead of dodge\n')

# 1c. Config text: mention the second dodge anim chance
swap("config dodge",
     '\t\t\t.. "\\n  Long press = loops anim"\n',
     '\t\t\t.. "\\n  Long press = loops anim"\n'
     '\t\t\t.. "\\n  Dodge 2 chance (Bot Play) = 50%"\n')

# 1b. dodge anim candidates right after ASSETS
swap("dodge anims",
     '\t\tdown  = "reanimated down.anim",\n\t},\n}\n',
     '\t\tdown  = "reanimated down.anim",\n\t},\n}\n\n'
     '-- dodge anim files: the first one found in Anims/ wins\n'
     'local DODGE_ANIMS  = { ASSETS.dodge, "boy dodge.anim" }\n'
     'local DODGE2_ANIMS = { ASSETS.dodge2, "boy dodge_2.anim" }\n')

# 2. anim locals
swap("anim local",
     'local animIdle, animRight, animLeft, animUp, animDown\nlocal animReanim = {}\n',
     'local animIdle, animRight, animLeft, animUp, animDown\nlocal animDodge = nil\nlocal animDodge2 = nil\nlocal animReanim = {}\n')

# 3. bot state
swap("bot state",
     'local botStatusLabel   = nil\nlocal botStatusClearAt = 0\n',
     'local botStatusLabel   = nil\nlocal botStatusClearAt = 0\n\n'
     '-- dodge (Bot Play only): times come from dodge notes/events in the chart, or\n'
     '-- from DODGE_SCHEDULES for songs whose dodge lives in the song script\n'
     'local botDodges     = nil\n'
     'local botDodgeIndex = 1\n'
     'local dodgeHoldMs   = 400\n'
     'local dodge2HoldMs  = 400\n')

# 4. loadChart also hands back chart events
swap("loadchart events",
     '\t\tif chart then return chart.notes, info end\n',
     '\t\tif chart then return chart.notes, info, chart.events end\n')

DODGE_BLOCK = """-- \u2500\u2500 DODGE (Bot Play only) \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500
-- Songs whose dodge mechanic lives in the song script instead of a chart
-- field: chart name (lowercase, no .json) -> dodge times in ms.
-- ballin: the 15 SPACE dodge steps from the original Ballin song script
-- (steps 200..3626), converted to ms with the song's BPM changes
-- (150 -> 300 -> 160 -> 300 bpm).
-- >>> SBDodge >>>
local DODGE_CHANCE = 0.5 -- chance a dodge plays the second dodge anim (dodge_2.anim) instead of dodge.anim
local DODGE_SCHEDULES = {
\t["im-ballin-bro"] = {
\t\t20000, 20600, 21200, 22100, 27800, 28500, 79300, 85600,
\t\t187625, 191281.25, 192312.5, 200656.25, 221000, 236843.75, 251937.5,
\t},
}

local function chartDodgeKey(song)
\treturn (tostring((song and song.chart) or ""):lower():gsub("%.json$", ""))
end

local function buildDodgeTimes(song, notes, events)
\tlocal times = {}
\tfor _, n in ipairs(notes or {}) do
\t\tif type(n) == "table" and tostring(n.kind or ""):lower():find("dodge", 1, true) then
\t\t\ttable.insert(times, n.time)
\t\tend
\tend
\tfor _, ev in ipairs(events or {}) do
\t\tif type(ev) == "table" and tostring(ev.name or ""):lower():find("dodge", 1, true) then
\t\t\ttable.insert(times, ev.time)
\t\tend
\tend
\tif #times == 0 then
\t\tlocal sched = DODGE_SCHEDULES[chartDodgeKey(song)]
\t\tif sched then
\t\t\tfor _, t in ipairs(sched) do table.insert(times, t) end
\t\tend
\tend
\ttable.sort(times, function(a, b) return a < b end)
\treturn times
end
-- <<< SBDodge <<<

"""
swap("dodge block",
     'local function playMusic(fileName)\n',
     DODGE_BLOCK + 'local function playMusic(fileName)\n')

# 6. botStart resets + gets events
swap("botstart start",
     '\tbotNotes = nil\n\tbotIndex = 1\n\tbotHoldUntil = nil\n\tbotLastMs = 0\n\tbotRelease()\n\tlocal song = SONGS[currentSong]\n\tlocal notes, info = loadChart(song)\n',
     '\tbotNotes = nil\n\tbotIndex = 1\n\tbotHoldUntil = nil\n\tbotLastMs = 0\n\tbotDodges = nil\n\tbotDodgeIndex = 1\n\tbotRelease()\n\tlocal song = SONGS[currentSong]\n\tlocal notes, info, events = loadChart(song)\n')

swap("botstart dodges",
     '\tbotNotes = notes\n\tplayMusic(song.file)\n\treturn notes, info\nend\n',
     '\tbotNotes = notes\n\tbotDodges = buildDodgeTimes(song, notes, events)\n\tbotDodgeIndex = 1\n\tlocal dodgeCount = #botDodges\n\tif dodgeCount > 0 then\n\t\tif animDodge or animDodge2 then\n\t\t\tif animDodge and animDodge2 then\n\t\t\t\tinfo = tostring(info) .. " + " .. dodgeCount .. " dodges (" .. math.floor(DODGE_CHANCE * 100) .. "% dodge_2.anim)"\n\t\t\telse\n\t\t\t\tinfo = tostring(info) .. " + " .. dodgeCount .. " dodges (only " .. (animDodge2 and ASSETS.dodge2 or ASSETS.dodge) .. ")"\n\t\t\tend\n\t\telse\n\t\t\tinfo = tostring(info) .. " (dodge anim missing: " .. ASSETS.dodge .. ", " .. ASSETS.dodge2 .. ")"\n\t\t\twarn("[SillyBilly] dodge anim not found (" .. ASSETS.dodge .. ", " .. ASSETS.dodge2 .. ")")\n\t\tend\n\tend\n\tplayMusic(song.file)\n\treturn notes, info\nend\n')

# 7. bot play off clears dodge state
swap("setbotplay off",
     '\t\tbotPlay = false\n\t\tbotRelease()\n\t\tsetState("idle")\n',
     '\t\tbotPlay = false\n\t\tbotRelease()\n\t\tbotDodges = nil\n\t\tbotDodgeIndex = 1\n\t\tsetState("idle")\n')

# 8. loop back resets the dodge index
swap("loop reset",
     '\t\tif nowMs + 500 < botLastMs then\n\t\t\t-- song looped back to the start\n\t\t\tbotRelease()\n\t\t\tbotIndex = 1\n\t\tend\n',
     '\t\tif nowMs + 500 < botLastMs then\n\t\t\t-- song looped back to the start\n\t\t\tbotRelease()\n\t\t\tbotIndex = 1\n\t\t\tbotDodgeIndex = 1\n\t\tend\n')

# 9. update: trigger dodge + skip notes inside the dodge hold
OLD_UPDATE = """\t\tif locked and botHoldUntil and nowMs >= botHoldUntil then
\t\t\tbotRelease()
\t\t\tsetState("idle")
\t\tend

\t\twhile botIndex <= #botNotes and botNotes[botIndex].time <= nowMs do
\t\t\tlocal n = botNotes[botIndex]
\t\t\tbotIndex = botIndex + 1
\t\t\tlocal dir = NOTE_DIRS[n.col + 1]
\t\t\tif dir then
\t\t\t\tif locked then botRelease() end
\t\t\t\tsetState(dir)
\t\t\t\tif n.sustain > 0 then
\t\t\t\t\tlocked = true
\t\t\t\t\tlockedAnim = pressAnim
\t\t\t\t\tif lockedAnim then lockedAnim.looped = true end
\t\t\t\t\tbotHoldUntil = n.time + n.sustain
\t\t\t\tend
\t\t\tend
\t\tend
"""

NEW_UPDATE = """\t\t-- dodge (Bot Play only): play a dodge anim at each dodge time and hold it
\t\t-- for its length; chart notes inside the hold are skipped.
\t\t-- 50% of dodges play the second dodge anim (dodge_2.anim), the rest dodge.anim.
\t\tif botDodges then
\t\t\tlocal due = false
\t\t\twhile botDodgeIndex <= #botDodges and nowMs >= botDodges[botDodgeIndex] do
\t\t\t\tbotDodgeIndex = botDodgeIndex + 1
\t\t\t\tdue = true
\t\t\tend
\t\t\tif due then
\t\t\t\tlocal anim, holdMs = animDodge, dodgeHoldMs
\t\t\t\tif animDodge2 and (not animDodge or math.random() < DODGE_CHANCE) then
\t\t\t\t\tanim, holdMs = animDodge2, dodge2HoldMs
\t\t\t\tend
\t\t\t\tif anim then
\t\t\t\t\tif locked then botRelease() end
\t\t\t\t\tforcePlay(anim, true)
\t\t\t\t\tlocked = true
\t\t\t\t\tlockedAnim = anim
\t\t\t\t\tlockedAnim.looped = false
\t\t\t\t\tbotHoldUntil = nowMs + holdMs
\t\t\t\tend
\t\t\tend
\t\tend

\t\tif locked and botHoldUntil and nowMs >= botHoldUntil then
\t\t\tbotRelease()
\t\t\tsetState("idle")
\t\tend

\t\twhile botIndex <= #botNotes and botNotes[botIndex].time <= nowMs do
\t\t\tlocal n = botNotes[botIndex]
\t\t\tbotIndex = botIndex + 1
\t\t\tif not (locked and (lockedAnim == animDodge or lockedAnim == animDodge2)) then
\t\t\t\tlocal dir = NOTE_DIRS[n.col + 1]
\t\t\t\tif dir then
\t\t\t\t\tif locked then botRelease() end
\t\t\t\t\tsetState(dir)
\t\t\t\t\tif n.sustain > 0 then
\t\t\t\t\t\tlocked = true
\t\t\t\t\t\tlockedAnim = pressAnim
\t\t\t\t\t\tif lockedAnim then lockedAnim.looped = true end
\t\t\t\t\t\tbotHoldUntil = n.time + n.sustain
\t\t\t\t\tend
\t\t\t\tend
\t\t\tend
\t\tend
"""
swap("update bot", OLD_UPDATE, NEW_UPDATE)

# 10. init: load both dodge anims, add to allAnims, per-anim hold length
swap("init anims",
     '\tanimReanim = {\n\t\tright = load(ASSETS.reanimated.left,  false),\n\t\tleft  = load(ASSETS.reanimated.right, false),\n\t\tup    = load(ASSETS.reanimated.up,    false),\n\t\tdown  = load(ASSETS.reanimated.down,  false),\n\t}\n\n\tallAnims = {}\n\tfor _, a in ipairs({\n\t\tanimIdle, animRight, animLeft, animUp, animDown,\n\t\tanimReanim.right, animReanim.left, animReanim.up, animReanim.down,\n\t}) do\n',
     '\tanimReanim = {\n\t\tright = load(ASSETS.reanimated.left,  false),\n\t\tleft  = load(ASSETS.reanimated.right, false),\n\t\tup    = load(ASSETS.reanimated.up,    false),\n\t\tdown  = load(ASSETS.reanimated.down,  false),\n\t}\n\n\tanimDodge = nil\n\tfor _, f in ipairs(DODGE_ANIMS) do\n\t\tlocal a = load(f, false)\n\t\tif a and a.track then\n\t\t\tanimDodge = a\n\t\t\tbreak\n\t\tend\n\tend\n\tanimDodge2 = nil\n\tfor _, f in ipairs(DODGE2_ANIMS) do\n\t\tlocal a = load(f, false)\n\t\tif a and a.track then\n\t\t\tanimDodge2 = a\n\t\t\tbreak\n\t\tend\n\tend\n\n\tallAnims = {}\n\tfor _, a in ipairs({\n\t\tanimIdle, animRight, animLeft, animUp, animDown,\n\t\tanimReanim.right, animReanim.left, animReanim.up, animReanim.down,\n\t\tanimDodge, animDodge2,\n\t}) do\n')

swap("dodge hold",
     '\tlocal h = figure:FindFirstChildOfClass("Humanoid")\n\tif h then h.WalkSpeed = 0; h.JumpPower = 0; h.AutoRotate = false end\n\n\twaitingIdle = false; idleTimer = 0\n',
     '\tlocal h = figure:FindFirstChildOfClass("Humanoid")\n\tif h then h.WalkSpeed = 0; h.JumpPower = 0; h.AutoRotate = false end\n\n\tlocal function holdMsFor(anim)\n\t\tif anim then\n\t\t\tlocal okLen, len = pcall(function()\n\t\t\t\tlocal tr = anim.track\n\t\t\t\treturn tr and (tr.Time or tr.Duration or tr.time)\n\t\t\tend)\n\t\t\tif okLen and type(len) == "number" and len > 0 then\n\t\t\t\treturn math.clamp(len * 1000, 150, 800)\n\t\t\tend\n\t\tend\n\t\treturn 400\n\tend\n\tdodgeHoldMs  = holdMsFor(animDodge)\n\tdodge2HoldMs = holdMsFor(animDodge2)\n\n\twaitingIdle = false; idleTimer = 0\n')

swap("init reset",
     '\tbotPlay = false; botNotes = nil; botIndex = 1; botHoldUntil = nil; botLastMs = 0\n\n\tplayMusic(SONGS[currentSong].file)\n',
     '\tbotPlay = false; botNotes = nil; botIndex = 1; botHoldUntil = nil; botLastMs = 0\n\tbotDodges = nil; botDodgeIndex = 1\n\n\tplayMusic(SONGS[currentSong].file)\n')

# 11. destroy
swap("destroy anims",
     '\tanimIdle = nil; animRight = nil; animLeft = nil; animUp = nil; animDown = nil\n\tanimReanim = {}\n',
     '\tanimIdle = nil; animRight = nil; animLeft = nil; animUp = nil; animDown = nil\n\tanimDodge = nil; animDodge2 = nil\n\tanimReanim = {}\n')

swap("destroy bot",
     '\tbotBtn = nil; botStatusLabel = nil; botStatusClearAt = 0\n',
     '\tbotBtn = nil; botStatusLabel = nil; botStatusClearAt = 0\n\tbotDodges = nil; botDodgeIndex = 1\n')

out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(src, encoding="utf-8")
print("wrote", out_path, len(src), "chars")
