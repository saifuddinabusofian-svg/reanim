import sys
from pathlib import Path

path = Path("source/reanim.lua")
src = path.read_text(encoding="utf-8")

if "ChartEvents" in src:
    print("reanim.lua: chart events patch already applied")
    sys.exit(0)

anchor = '\t\tif count == 0 then return nil, "chart has no player notes" end\n'
if src.count(anchor) != 1:
    sys.exit("anchor: chart count check not found (%d)" % src.count(anchor))

block = """\t\t-- ChartEvents: keep chart events (t + e/name) on the chart table
\t\tchart.events = {}
\t\tlocal evs = data.events
\t\tif type(evs) ~= "table" and root ~= data then evs = root.events end
\t\tif type(evs) == "table" then
\t\t\tfor _, ev in ipairs(evs) do
\t\t\t\tif type(ev) == "table" then
\t\t\t\t\tlocal et = tonumber(ev.t or ev.time or ev[1])
\t\t\t\t\tlocal en = ev.e or ev.name or ev.event or ev[2]
\t\t\t\t\tif et ~= nil and type(en) == "string" then
\t\t\t\t\t\tchart.events[#chart.events + 1] = { time = et, name = en }
\t\t\t\t\tend
\t\t\t\tend
\t\t\tend
\t\tend
"""

src = src.replace(anchor, block + anchor, 1)
path.write_text(src, encoding="utf-8")
print("patched reanim.lua (chart events):", len(src), "chars")
