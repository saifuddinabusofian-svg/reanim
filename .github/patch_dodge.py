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



# 3. ChartMarks: opponent-side typed notes (dodge cues live there: left/right kinds)
if "chart.marks" not in src:
    a = '\t\tlocal out = chart.notes\n\t\tlocal count = 0\n'
    if src.count(a) != 1:
        sys.exit("anchor: chart out/count not found (%d)" % src.count(a))
    marks_head = (
        '\t\tlocal out = chart.notes\n'
        '\t\tlocal count = 0\n'
        '\t\t-- ChartMarks: opponent-side notes that carry a note kind\n'
        '\t\tlocal marks = {}\n'
        '\t\tlocal markCount = 0\n'
        '\t\tlocal function mark(t, d, k)\n'
        '\t\t\tif type(t) ~= "number" or type(d) ~= "number" then return end\n'
        '\t\t\tif type(k) ~= "string" or k == "" or k:lower() == "normal" then return end\n'
        '\t\t\tmarkCount += 1\n'
        '\t\t\tmarks[markCount] = { time = t, col = math.floor(d) % 4, kind = k }\n'
        '\t\tend\n'
    )
    src = src.replace(a, marks_head, 1)

    a = (
        '\t\t\t\t\tif t ~= nil and d ~= nil and d < 4 then\n'
        '\t\t\t\t\t\tpush(t, d, tonumber(n.l or n.sustain or n[3]) or 0, n.k or n.kind or n.type or n[4])\n'
        '\t\t\t\t\tend\n'
    )
    if src.count(a) != 1:
        sys.exit("anchor: flat note branch not found (%d)" % src.count(a))
    b = (
        '\t\t\t\t\tif t ~= nil and d ~= nil then\n'
        '\t\t\t\t\t\tlocal kind = n.k or n.kind or n.type or n[4]\n'
        '\t\t\t\t\t\tif d < 4 then\n'
        '\t\t\t\t\t\t\tpush(t, d, tonumber(n.l or n.sustain or n[3]) or 0, kind)\n'
        '\t\t\t\t\t\telse\n'
        '\t\t\t\t\t\t\tmark(t, d, kind)\n'
        '\t\t\t\t\t\tend\n'
        '\t\t\t\t\tend\n'
    )
    src = src.replace(a, b, 1)

    a = (
        '\t\t\t\t\t\t\tif playerNote then\n'
        '\t\t\t\t\t\t\t\tpush(n[1], raw, n[3], n[4])\n'
        '\t\t\t\t\t\t\tend\n'
    )
    if src.count(a) != 1:
        sys.exit("anchor: section note branch not found (%d)" % src.count(a))
    b = (
        '\t\t\t\t\t\t\tif playerNote then\n'
        '\t\t\t\t\t\t\t\tpush(n[1], raw, n[3], n[4])\n'
        '\t\t\t\t\t\t\telseif raw > 3 then\n'
        '\t\t\t\t\t\t\t\tmark(n[1], raw, n[4])\n'
        '\t\t\t\t\t\t\tend\n'
    )
    src = src.replace(a, b, 1)

    a = '\t\tchart.time = out[#out].time\n'
    if src.count(a) != 1:
        sys.exit("anchor: chart.time not found (%d)" % src.count(a))
    b = (
        '\t\ttable.sort(marks, function(a, b)\n'
        '\t\t\tif a.time == b.time then\n'
        '\t\t\t\treturn a.col < b.col\n'
        '\t\t\tend\n'
        '\t\t\treturn a.time < b.time\n'
        '\t\tend)\n'
        '\t\tchart.marks = marks\n'
        '\t\tchart.time = out[#out].time\n'
    )
    src = src.replace(a, b, 1)
    changed = True
    print("reanim.lua: chart marks added")

if changed:
    path.write_text(src, encoding="utf-8")
    print("patched reanim.lua (dodge prep):", len(src), "chars")
else:
    print("reanim.lua: dodge prep already applied")

