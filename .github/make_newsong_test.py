import json
import sys
from pathlib import Path

src = Path("source/reanim.lua").read_text(encoding="utf-8")
i = src.find("-- >>> UhhhhhhChart >>>")
j = src.find("-- <<< UhhhhhhChart <<<")
if i < 0 or j < 0:
    sys.exit("chart block markers missing")
chart_code = src[i + len("-- >>> UhhhhhhChart >>>"):j].strip("\n")


def lua(v):
    if v is None:
        return "nil"
    if v is True:
        return "true"
    if v is False:
        return "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, str):
        return '"' + (v.replace("\\", "\\\\").replace('"', '\\"')
                      .replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")) + '"'
    if isinstance(v, list):
        return "{" + ", ".join(lua(x) for x in v) + "}"
    if isinstance(v, dict):
        return "{" + ", ".join("[" + lua(k) + "] = " + lua(x) for k, x in v.items()) + "}"
    raise TypeError(type(v))


CHARTS = [
    ("ruckus", "ruckus-hard.json"),
    ("sporting", "sporting-hard.json"),
    ("targetpractice", "target-practice-hard.json"),
]


def expected(data):
    song = data.get("song") if isinstance(data.get("song"), dict) else data
    notes = []
    for sec in song.get("notes") or []:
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
            sustain = n[2] if isinstance(n[2], (int, float)) else 0
            notes.append((n[0], int(raw) % 4, sustain))
    notes.sort(key=lambda x: (x[0], x[1]))
    return song, notes


HEAD = """local passed, failed = 0, 0
local function ok(cond, msg)
	if cond then passed = passed + 1; print("ok   " .. msg)
	else failed = failed + 1; print("FAIL " .. msg) end
end
local AnimLib = {}
"""

out = [HEAD, "-- chart block from source/reanim.lua\n", chart_code, "\n"]
tests = ["\n-- legacy section charts from content/ (ruckus, sporting, target practice)\n"]

for var, name in CHARTS:
    data = json.loads(Path("content", name).read_text(encoding="utf-8"))
    song, notes = expected(data)
    if not notes:
        sys.exit("no player notes found by the reference reader in " + name)
    count = len(notes)
    first = notes[0]
    last = notes[-1]
    sustains = sum(1 for n in notes if n[2] > 0)
    meta_bpm = song.get("bpm") or 0
    meta_speed = song.get("speed") or 0
    meta_name = song.get("song") or ""
    out.append("local __chart_%s = %s\n" % (var, lua(data)))
    tests.append("""
do
	local c = AnimLib.Chart.FromTable(__chart_%s, "normal")
	ok(c ~= nil, "%s parses as a legacy section chart")
	if c then
		ok(#c.notes == %d, "%s player note count: " .. #c.notes)
		ok(c.notes[1].time == %r and c.notes[1].col == %d and c.notes[1].sustain == %r, "%s first player note")
		ok(c.notes[#c.notes].time == %r, "%s last player note time")
		local sus = 0
		for _, n in ipairs(c.notes) do if n.sustain > 0 then sus = sus + 1 end end
		ok(sus == %d, "%s sustain count: " .. sus)
		ok(c.bpm == %r and c.speed == %r, "%s bpm/speed")
		ok(c.name == %s, "%s chart name")
	end
end
""" % (var, name, count, name, first[0], first[1], float(first[2]), name, last[0], name,
       sustains, name, float(meta_bpm), float(meta_speed), name, lua(meta_name), name))

out.append("".join(tests))
out.append('print(string.format("new chart tests: %d passed, %d failed", passed, failed))\nif failed > 0 then error("new chart tests failed") end\n')

Path(".build").mkdir(exist_ok=True)
Path(".build/test_newsongs.lua").write_text("".join(out), encoding="utf-8")
print("wrote .build/test_newsongs.lua")
