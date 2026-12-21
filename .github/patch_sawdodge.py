import sys
from pathlib import Path

mod_path = Path("modules/silly_billy.lua")
reanim_path = Path("source/reanim.lua")

mod = mod_path.read_text(encoding="utf-8")
reanim = reanim_path.read_text(encoding="utf-8")

# 1. reanim.lua: ChartEvents keeps the event value (v) too, so sawKB's
#    num_sawblades reaches the module
old_ev = "\t\t\t\t\t\tchart.events[#chart.events + 1] = { time = et, name = en }\n"
new_ev = "\t\t\t\t\t\tchart.events[#chart.events + 1] = { time = et, name = en, value = ev.v or ev.value or ev[3] }\n"
if new_ev in reanim:
    print("reanim.lua: chart events already keep value")
elif old_ev in reanim:
    if reanim.count(old_ev) != 1:
        sys.exit("sawdodge anchor chart.events: found %d" % reanim.count(old_ev))
    reanim = reanim.replace(old_ev, new_ev, 1)
    reanim_path.write_text(reanim, encoding="utf-8")
    print("reanim.lua: chart events keep value")
else:
    sys.exit("sawdodge anchor chart.events not found")

# 2. module: sawKB (QT: Rewired sawblade attack) -> dodge times
SAW_BLOCK = '''-- QT: Rewired sawblade attack (chart event "sawKB"): the dodge lands when the
-- saw hits - 2 beats after the event; num_sawblades 2 strikes twice (2 and 3
-- beats), 3 twice more (4 and 5 beats). Beat lengths come from the chart's
-- metadata: obliterated is 152 bpm, then 160 bpm from 131052.63 ms.
local SAW_BPM_CHANGES = {
	["obliterated-chart-erect"] = { { 0, 152 }, { 131052.63, 160 } },
}

local function sawIsDodge(k)
	return tostring(k or ""):lower() == "sawkb"
end

local function sawCount(v)
	local n = v
	if type(v) == "table" then
		n = v.num_sawblades or v.numSawblades or v.count or v[1]
	end
	if type(n) == "string" then
		local s = n:lower()
		if s == "single" then return 1 end
		if s == "double" then return 2 end
		if s == "triple" then return 3 end
		n = tonumber(n)
	end
	n = tonumber(n)
	if not n then return 1 end
	return math.floor(n)
end

local function sawBeatMs(key, t)
	local changes = SAW_BPM_CHANGES[key]
	if not changes then return nil end
	local bpm = changes[1][2]
	for _, c in ipairs(changes) do
		if t >= c[1] then bpm = c[2] end
	end
	if not bpm or bpm <= 0 then return nil end
	return 60000 / bpm
end

local function sawDodgeTimes(song, ev)
	local out = {}
	local t = tonumber(ev and ev.time)
	if not t then return out end
	local beat = sawBeatMs(chartDodgeKey(song), t)
	if not beat then return out end
	local n = sawCount(ev.value)
	local beats
	if n >= 3 then
		beats = { 4, 5 }
	elseif n == 2 then
		beats = { 2, 3 }
	else
		beats = { 2 }
	end
	for _, b in ipairs(beats) do
		out[#out + 1] = t + b * beat
	end
	return out
end

'''

anchor = "local function buildDodgeTimes(song, notes, events, marks)\n"
if "SAW_BPM_CHANGES" in mod:
    print("silly_billy: sawKB dodge already applied")
else:
    if mod.count(anchor) != 1:
        sys.exit("sawdodge anchor buildDodgeTimes: found %d" % mod.count(anchor))
    mod = mod.replace(anchor, SAW_BLOCK + anchor, 1)

    old_loop = (
        "\tfor _, ev in ipairs(events or {}) do\n"
        "\t\tif type(ev) == \"table\" and hasDodgeWord(ev.name) then\n"
        "\t\t\ttable.insert(times, ev.time)\n"
        "\t\tend\n"
        "\tend\n"
    )
    new_loop = (
        "\tfor _, ev in ipairs(events or {}) do\n"
        "\t\tif type(ev) == \"table\" then\n"
        "\t\t\tif hasDodgeWord(ev.name) then\n"
        "\t\t\t\ttable.insert(times, ev.time)\n"
        "\t\t\telseif sawIsDodge(ev.name) then\n"
        "\t\t\t\tfor _, st in ipairs(sawDodgeTimes(song, ev)) do\n"
        "\t\t\t\t\ttable.insert(times, st)\n"
        "\t\t\t\tend\n"
        "\t\t\tend\n"
        "\t\tend\n"
        "\tend\n"
    )
    if mod.count(old_loop) != 1:
        sys.exit("sawdodge anchor events loop: found %d" % mod.count(old_loop))
    mod = mod.replace(old_loop, new_loop, 1)
    mod_path.write_text(mod, encoding="utf-8")
    print("silly_billy: sawKB dodge added (%d bytes)" % len(mod.encode("utf-8")))
