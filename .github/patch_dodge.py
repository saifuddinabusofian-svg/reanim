import sys
from pathlib import Path

path = Path("source/reanim.lua")
src = path.read_text(encoding="utf-8")

changed = False

# 1. ChartEvents: keep chart events (t + e/name) on the chart table
if "chart.events" not in src:
    anchor = '\t\tif count == 0 then return nil, "chart has no player notes" end\n'
    if src.count(anchor) != 1:
        sys.exit("anchor: chart count check not found (%d)" % src.count(anchor))
    block = (
        "\t\t-- ChartEvents: keep chart events (t + e/name) on the chart table\n"
        "\t\tchart.events = {}\n"
        "\t\tlocal evs = data.events\n"
        "\t\tif type(evs) ~= \"table\" and root ~= data then evs = root.events end\n"
        "\t\tif type(evs) == \"table\" then\n"
        "\t\t\tfor _, ev in ipairs(evs) do\n"
        "\t\t\t\tif type(ev) == \"table\" then\n"
        "\t\t\t\t\tlocal et = tonumber(ev.t or ev.time or ev[1])\n"
        "\t\t\t\t\tlocal en = ev.e or ev.name or ev.event or ev[2]\n"
        "\t\t\t\t\tif et ~= nil and type(en) == \"string\" then\n"
        "\t\t\t\t\t\tchart.events[#chart.events + 1] = { time = et, name = en }\n"
        "\t\t\t\t\tend\n"
        "\t\t\t\tend\n"
        "\t\t\tend\n"
        "\t\tend\n"
    )
    src = src.replace(anchor, block + anchor, 1)
    changed = True
    print("reanim.lua: chart events added")

# 2. songs: point the media table at the mp3 file names the repo's content/ has
media_fixes = [
    ('["huggy music.mp3"] = "huggy_music.mp3"', '["huggy music.mp3"] = "huggy music.mp3"'),
    ('["im-ballin-bro.mp3"] = "im-ballin-bro.mp3"', '["im-ballin-bro.mp3"] = "Im-ballin-bro.mp3"'),
    ('["im-boxing-match-man.mp3"] = "im-boxing-match-man.mp3"', '["im-boxing-match-man.mp3"] = "Im-boxing-match-man.mp3"'),
]
for old, new in media_fixes:
    if old in src:
        src = src.replace(old, new, 1)
        changed = True
        print("reanim.lua: song media fixed")
    elif new in src:
        print("reanim.lua: song media already fixed")

if changed:
    path.write_text(src, encoding="utf-8")
    print("patched reanim.lua (dodge prep):", len(src), "chars")
else:
    print("reanim.lua: dodge prep already applied")
