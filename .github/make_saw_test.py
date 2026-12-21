import json
from pathlib import Path

mod = Path("modules/silly_billy.lua").read_text(encoding="utf-8")
reanim = Path("source/reanim.lua").read_text(encoding="utf-8")

i = mod.find("-- >>> SBDodge >>>")
j = mod.find("-- <<< SBDodge <<<")
assert i >= 0 and j >= 0, "SBDodge block"
dodge = mod[i + len("-- >>> SBDodge >>>"):j].strip("\n")

i = reanim.find("-- >>> UhhhhhhChart >>>")
j = reanim.find("-- <<< UhhhhhhChart <<<")
assert i >= 0 and j >= 0, "chart block"
chart_code = reanim[i + len("-- >>> UhhhhhhChart >>>"):j].strip("\n")

chart = json.loads(Path("content/obliterated-chart-erect.json").read_text(encoding="utf-8"))
saw = [e for e in chart.get("events", []) if e.get("e") == "sawKB"]
assert len(saw) == 27, "sawKB events: %d" % len(saw)


def lua(v):
    if isinstance(v, dict):
        return "{" + ", ".join("%s = %s" % (k, lua(x)) for k, x in v.items()) + "}"
    if isinstance(v, str):
        return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if isinstance(v, bool):
        return "true" if v else "false"
    return repr(v)


rows = ", ".join('{ t = %s, e = "sawKB", v = %s }' % (repr(e["t"]), lua(e.get("v") or {})) for e in saw)

test = r'''
local passed, failed = 0, 0
local function ok(c, m)
	if c then passed = passed + 1; print("ok   " .. m)
	else failed = failed + 1; print("FAIL " .. m) end
end
local function near(a, b) return type(a) == "number" and math.abs(a - b) < 1e-4 end

local AnimLib = {}
__CHART__
__DODGE__

-- sawKB single: one dodge, 2 beats after the event (152 bpm -> beat 394.736842 ms)
local d = buildDodgeTimes({ chart = "obliterated-chart-erect.json" }, {}, { { time = 11052.6315789474, name = "sawKB", value = { num_sawblades = 1 } } })
ok(#d == 1 and near(d[1], 11842.1052631579), "sawKB single: 1 dodge at +2 beats")

-- sawKB double: dodges at +2 and +3 beats
d = buildDodgeTimes({ chart = "obliterated-chart-erect.json" }, {}, { { time = 17368.4210526316, name = "sawKB", value = { num_sawblades = 2 } } })
ok(#d == 2 and near(d[1], 18157.8947368421) and near(d[2], 18552.6315789474), "sawKB double: 2 dodges at +2 and +3 beats")

-- sawKB triple: +4 and +5 beats
d = buildDodgeTimes({ chart = "obliterated-chart-erect.json" }, {}, { { time = 10000, name = "sawKB", value = { num_sawblades = 3 } } })
ok(#d == 2 and near(d[1], 11578.9473684211) and near(d[2], 11973.6842105263), "sawKB triple: 2 dodges at +4 and +5 beats")

-- "Double" string value and a missing value (single)
d = buildDodgeTimes({ chart = "obliterated-chart-erect.json" }, {}, { { time = 10000, name = "sawKB", value = { num_sawblades = "Double" } } })
ok(#d == 2, "sawKB string num_sawblades: Double -> 2 dodges")
d = buildDodgeTimes({ chart = "obliterated-chart-erect.json" }, {}, { { time = 10000, name = "sawKB" } })
ok(#d == 1 and near(d[1], 10789.4736842105), "sawKB no value: single, +2 beats")

-- 160 bpm after 131052.63 ms (beat 375 ms)
d = buildDodgeTimes({ chart = "obliterated-chart-erect.json" }, {}, { { time = 188052.631578947, name = "sawKB", value = { num_sawblades = 1 } } })
ok(#d == 1 and near(d[1], 188802.631578947), "sawKB after bpm change: +2 beats at 160 bpm")

-- unknown chart: sawKB ignored (no bpm for it)
d = buildDodgeTimes({ chart = "mathismath.json" }, {}, { { time = 11052.6315789474, name = "sawKB", value = { num_sawblades = 1 } } })
ok(#d == 0, "sawKB on unknown chart: ignored")

-- real obliterated chart: events keep their value through AnimLib.Chart
local chart = AnimLib.Chart.FromTable({ notes = { normal = { { t = 0, d = 0 } } }, events = { __ROWS__ } }, "normal")
ok(chart ~= nil and type(chart.events) == "table" and #chart.events == 27, "chart keeps 27 sawKB events")
ok(chart ~= nil and chart.events and chart.events[1].value ~= nil and chart.events[1].value.num_sawblades == 1, "chart event value kept (num_sawblades)")
local dd = buildDodgeTimes({ chart = "obliterated-chart-erect.json" }, chart and chart.notes, chart and chart.events, chart and chart.marks)
ok(type(dd) == "table" and #dd == 37, "obliterated: 37 dodges from 27 sawKB events")
ok(type(dd) == "table" and near(dd[1], 11842.1052631579), "obliterated first dodge at 11842.11")
ok(type(dd) == "table" and near(dd[#dd], 188802.631578947), "obliterated last dodge at 188802.63")
local sorted, unique = true, true
if type(dd) == "table" then
	for k = 2, #dd do
		if dd[k] < dd[k - 1] then sorted = false end
		if dd[k] == dd[k - 1] then unique = false end
	end
end
ok(sorted and unique, "obliterated dodges sorted and unique")

print(string.format("sawkb tests: %d passed, %d failed", passed, failed))
if failed > 0 then error("sawkb tests failed") end
'''

test = test.replace("__CHART__", chart_code).replace("__DODGE__", dodge).replace("__ROWS__", rows)

Path(".build").mkdir(exist_ok=True)
Path(".build/test_saw.lua").write_text(test, encoding="utf-8")
print("wrote .build/test_saw.lua", len(test), "chars")
