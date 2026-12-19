import json
import sys
from pathlib import Path

# New songs uploaded to content/: ruckus, sporting, target practice.
NEW_SONGS = [
    ("ruckus", "ruckus.mp3", "ruckus-hard.json"),
    ("sporting", "sporting.mp3", "sporting-hard.json"),
    ("target practice", "target-practice.mp3", "target-practice-hard.json"),
]


def patch_module(path):
    p = Path(path)
    src = p.read_text(encoding="utf-8")
    if "ruckus-hard.json" in src:
        print("module: ruckus/sporting/target-practice already in SONGS")
        return
    anchor = 'chart = "obliterated-chart-erect.json"'
    i = src.find(anchor)
    if i < 0:
        sys.exit("anchor: obliterated song line not found")
    nl = src.find("\n", i)
    if nl < 0:
        sys.exit("anchor: end of obliterated song line not found")
    lines = ""
    for label, file, chart in NEW_SONGS:
        lines += '\t{ label = "%s", file = "%s", chart = "%s" },\n' % (label, file, chart)
    src = src[:nl + 1] + lines + src[nl + 1:]
    p.write_text(src, encoding="utf-8")
    print("module: ruckus, sporting, target practice added to SONGS")


def patch_reanim(path):
    p = Path(path)
    src = p.read_text(encoding="utf-8")
    if '["ruckus.mp3"]' in src:
        print("reanim.lua: new song mp3s already mapped")
        return
    anchor = "local UhhhhhhChartMedia = {\n"
    if anchor not in src:
        sys.exit("anchor: UhhhhhhChartMedia table not found")
    lines = ""
    for label, file, chart in NEW_SONGS:
        lines += '\t["%s"] = "%s",\n' % (file, file)
    src = src.replace(anchor, anchor + lines, 1)
    p.write_text(src, encoding="utf-8")
    print("reanim.lua: ruckus/sporting/target-practice mapped to repo content/")


def chart_report(chart):
    data = json.loads(Path("content", chart).read_text(encoding="utf-8"))
    song = data.get("song") if isinstance(data.get("song"), dict) else data
    sections = song.get("notes")
    if not isinstance(sections, list):
        print("%s report: notes is not a section list" % chart)
        return
    player = 0
    sustains = 0
    dodge_notes = 0
    first = None
    last = None
    for sec in sections:
        if not isinstance(sec, dict):
            continue
        must = sec.get("mustHitSection") is True
        for n in sec.get("sectionNotes") or []:
            if not isinstance(n, list) or len(n) < 2:
                continue
            if not isinstance(n[0], (int, float)) or not isinstance(n[1], (int, float)):
                continue
            raw = n[1]
            play = must
            if raw > 3:
                play = not must
            if not play:
                continue
            player += 1
            if isinstance(n[2], (int, float)) and n[2] > 0:
                sustains += 1
            if len(n) > 3 and isinstance(n[3], str) and "dodge" in n[3].lower():
                dodge_notes += 1
            if first is None or n[0] < first:
                first = n[0]
            if last is None or n[0] > last:
                last = n[0]
    dodge_events = 0
    evs = song.get("events")
    if isinstance(evs, list):
        for ev in evs:
            if "dodge" in json.dumps(ev).lower():
                dodge_events += 1
    print("%s report: sections=%d player notes=%d sustains=%d dodge notes=%d dodge events=%d first=%s last=%s bpm=%s speed=%s song=%s" % (
        chart, len(sections), player, sustains, dodge_notes, dodge_events, first, last,
        song.get("bpm"), song.get("speed"), song.get("song")))


patch_module("modules/silly_billy.lua")
patch_reanim("source/reanim.lua")
for _, _, chart in NEW_SONGS:
    try:
        chart_report(chart)
    except Exception as e:
        print("%s report skipped: %s" % (chart, e))
