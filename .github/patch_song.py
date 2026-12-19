import json
import sys
from pathlib import Path


def patch_module(path):
    p = Path(path)
    src = p.read_text(encoding="utf-8")
    if "obliterated-chart-erect.json" in src:
        print("module: obliterated song already in SONGS")
        return
    anchor = 'chart = "im-boxing-match-man.json"'
    i = src.find(anchor)
    if i < 0:
        sys.exit("anchor: im-boxing-match-man song line not found")
    nl = src.find("\n", i)
    if nl < 0:
        sys.exit("anchor: end of im-boxing-match-man line not found")
    line = '\t{ label = "obliterated", file = "obliterated.mp3", chart = "obliterated-chart-erect.json" },'
    src = src[:nl + 1] + line + "\n" + src[nl + 1:]
    p.write_text(src, encoding="utf-8")
    print("module: obliterated song added to SONGS")


def patch_reanim(path):
    p = Path(path)
    src = p.read_text(encoding="utf-8")
    if '["obliterated.mp3"]' in src:
        print("reanim.lua: obliterated.mp3 already mapped")
        return
    anchor = "local UhhhhhhChartMedia = {\n"
    if anchor not in src:
        sys.exit("anchor: UhhhhhhChartMedia table not found")
    line = '\t["obliterated.mp3"] = "obliterated.mp3",\n'
    src = src.replace(anchor, anchor + line, 1)
    p.write_text(src, encoding="utf-8")
    print("reanim.lua: obliterated.mp3 mapped to repo content/")


def report():
    try:
        data = json.loads(Path("content/obliterated-chart-erect.json").read_text(encoding="utf-8"))
        notes = data.get("notes")
        normal = notes.get("normal") if isinstance(notes, dict) else None
        if not isinstance(normal, list):
            keys = ",".join(notes.keys()) if isinstance(notes, dict) else "?"
            print("obliterated chart report: no notes.normal list (keys=" + keys + ")")
            return
        player = [n for n in normal if isinstance(n, dict) and isinstance(n.get("d"), (int, float)) and n["d"] < 4]
        sustains = sum(1 for n in player if isinstance(n.get("l"), (int, float)) and n["l"] > 0)
        dodges = [n for n in player if "dodge" in str(n.get("k") or "").lower()]
        ev_dodge = [e for e in (data.get("events") or []) if isinstance(e, dict) and "dodge" in str(e.get("e") or "").lower()]
        print("obliterated chart report: normal list=%d, player notes=%d, sustains=%d, dodge notes=%d, dodge events=%d" % (
            len(normal), len(player), sustains, len(dodges), len(ev_dodge)))
        if player:
            print("obliterated first player note t=%s d=%s, last t=%s" % (
                player[0].get("t"), player[0].get("d"), player[-1].get("t")))
    except Exception as e:
        print("obliterated chart report skipped: %s" % e)


patch_module("modules/silly_billy.lua")
patch_reanim("source/reanim.lua")
report()
