import json
import sys
from pathlib import Path

# New songs uploaded to content/: ruckus, sporting, target practice, glitcher, sporting reanim,
# plus bad time, burning in hell, devil's gambit, knockout, nightmare run.
NEW_SONGS = [
    ("ruckus", "ruckus.mp3", "ruckus-hard.json"),
    ("sporting", "sporting.mp3", "sporting-hard.json"),
    ("target practice", "target-practice.mp3", "target-practice-hard.json"),
    ("glitcher", "glitcher.mp3", "glitcher-hard.json"),
    ("sporting reanim", "sporting reanim.mp3", "sporting-hard-reanim.json"),
    ("bad time", "bad-time.mp3", "bad-time-chart.json"),
    ("burning in hell", "burning-in-hell.mp3", "burning-in-hell-chart.json"),
    ("devil's gambit", "devils-gambit.mp3", "devils-gambit-chart.json"),
    ("knockout", "knockout.mp3", "knockout-chart.json"),
    ("nightmare run", "nightmare-run.mp3", "nightmare-run-chart.json"),
]


def patch_module(path):
    p = Path(path)
    src = p.read_text(encoding="utf-8")
    missing = [(label, file, chart) for label, file, chart in NEW_SONGS if chart not in src]
    if not missing:
        print("module: new songs already in SONGS")
        return
    anchor = 'chart = "obliterated-chart-erect.json"'
    i = src.find(anchor)
    if i < 0:
        sys.exit("anchor: obliterated song line not found")
    nl = src.find("\n", i)
    if nl < 0:
        sys.exit("anchor: end of obliterated song line not found")
    lines = ""
    for label, file, chart in missing:
        lines += '\t{ label = "%s", file = "%s", chart = "%s" },\n' % (label, file, chart)
    src = src[:nl + 1] + lines + src[nl + 1:]
    p.write_text(src, encoding="utf-8")
    print("module: added songs to SONGS: " + ", ".join(label for label, _, _ in missing))


def patch_reanim(path):
    p = Path(path)
    src = p.read_text(encoding="utf-8")
    missing = [(label, file) for label, file, chart in NEW_SONGS if '["%s"]' % file not in src]
    if not missing:
        print("reanim.lua: new song mp3s already mapped")
        return
    anchor = "local UhhhhhhChartMedia = {\n"
    if anchor not in src:
        sys.exit("anchor: UhhhhhhChartMedia table not found")
    lines = ""
    for label, file in missing:
        lines += '\t["%s"] = "%s",\n' % (file, file)
    src = src.replace(anchor, anchor + lines, 1)
    p.write_text(src, encoding="utf-8")
    print("reanim.lua: mapped new song mp3s to repo content/: " + ", ".join(file for _, file in missing))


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
    marks = 0
    dodge_marks = 0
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
            kind = n[3] if len(n) > 3 and isinstance(n[3], str) else None
            if not play:
                if raw > 3 and kind and kind.lower() != "normal":
                    marks += 1
                    if "dodge" in kind.lower():
                        dodge_marks += 1
                continue
            player += 1
            if isinstance(n[2], (int, float)) and n[2] > 0:
                sustains += 1
            if kind and "dodge" in kind.lower():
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
    print("%s report: sections=%d player notes=%d sustains=%d marks=%d dodge notes=%d dodge marks=%d dodge events=%d first=%s last=%s bpm=%s speed=%s song=%s" % (
        chart, len(sections), player, sustains, marks, dodge_notes, dodge_marks, dodge_events, first, last,
        song.get("bpm"), song.get("speed"), song.get("song")))


patch_module("modules/silly_billy.lua")
patch_reanim("source/reanim.lua")
for _, _, chart in NEW_SONGS:
    try:
        chart_report(chart)
    except Exception as e:
        print("%s report skipped: %s" % (chart, e))
