import json
import sys
from pathlib import Path

src = Path("source/reanim.lua").read_text(encoding="utf-8")
i = src.find("-- >>> UhhhhhhChart >>>")
j = src.find("-- <<< UhhhhhhChart <<<")
if i < 0 or j < 0:
    sys.exit("chart block markers missing")
chart_code = src[i + len("-- >>> UhhhhhhChart >>>"):j].strip("\n")

mod = Path("modules/silly_billy.lua").read_text(encoding="utf-8")
i = mod.find("-- >>> SBDodge >>>")
j = mod.find("-- <<< SBDodge <<<")
if i < 0 or j < 0:
    sys.exit("dodge block markers missing")
dodge_code = mod[i + len("-- >>> SBDodge >>>"):j].strip("\n")

CHARTS = [
    ("glitcher", "glitcher-hard.json", 0),
    ("sportingreanim", "sporting-hard-reanim.json", 212),
]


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


def expected(data):
    song = data.get("song") if isinstance(data.get("song"), dict) else data
    notes = []
    marks = []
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
            kind = n[3] if len(n) > 3 and isinstance(n[3], str) else None
            if not play:
                if raw > 3 and kind and kind.lower() != "normal":
                    marks.append((n[0], int(raw) % 4, kind))
                continue
            sustain = n[2] if isinstance(n[2], (int, float)) else 0
            notes.append((n[0], int(raw) % 4, sustain, kind))
    notes.sort(key=lambda x: (x[0], x[1]))
    marks.sort(key=lambda x: (x[0], x[1]))
    return song, notes, marks


def is_dodge(kind):
    return isinstance(kind, str) and "dodge" in kind.lower()


checks = [
    ("module: glitcher song wired", '{ label = "glitcher", file = "glitcher.mp3", chart = "glitcher-hard.json" },' in mod),
    ("module: sporting reanim song wired", '{ label = "sporting reanim", file = "sporting reanim.mp3", chart = "sporting-hard-reanim.json" },' in mod),
    ("reanim: glitcher.mp3 mapped", '["glitcher.mp3"]' in src),
    ("reanim: sporting reanim.mp3 mapped", '["sporting reanim.mp3"]' in src),
]

out = []
out.append('local passed, failed = 0, 0\nlocal function ok(cond, msg)\n\tif cond then passed = passed + 1; print("ok   " .. msg)\n\telse failed = failed + 1; print("FAIL " .. msg) end\nend\n')
out.append('local __roll = 0.75\nlocal __math = {}\nfor k, v in pairs(math) do __math[k] = v end\n__math.random = function() return __roll end\nlocal math = __math\nlocal AnimLib = {}\n')
for name, val in checks:
    out.append('ok(%s, %s)\n' % ("true" if val else "false", '"' + name.replace("\\", "\\\\").replace('"', '\\"') + '"'))
out.append("-- chart block from source/reanim.lua\n" + chart_code + "\n")
out.append("-- dodge block from modules/silly_billy.lua\n" + dodge_code + "\n")

for var, name, dodge_count in CHARTS:
    data = json.loads(Path("content", name).read_text(encoding="utf-8"))
    song, notes, marks = expected(data)
    if not notes:
        sys.exit("no player notes found by the reference reader in " + name)
    first = notes[0]
    last = notes[-1]
    sustains = sum(1 for n in notes if n[2] > 0)
    dodge_notes = sum(1 for n in notes if is_dodge(n[3]))
    dodge_marks = sum(1 for n in marks if is_dodge(n[2]))
    dodge_times = sorted(set([n[0] for n in notes if is_dodge(n[3])] + [m[0] for m in marks if is_dodge(m[2])]))
    out.append("local __chart_%s = %s\n" % (var, lua(data)))
    extra = ""
    if dodge_times:
        extra = "\t\tok(dd[1] == %r and dd[#dd] == %r, \"%s first/last dodge time\")\n" % (dodge_times[0], dodge_times[-1], name)
    out.append("""
do
\tlocal c = AnimLib.Chart.FromTable(__chart_%s, "normal")
\tok(c ~= nil, "%s parses as a legacy section chart")
\tif c then
\t\tok(#c.notes == %d, "%s player note count: " .. #c.notes)
\t\tok(c.notes[1].time == %r and c.notes[1].col == %d and c.notes[1].sustain == %r, "%s first player note")
\t\tok(c.notes[#c.notes].time == %r, "%s last player note time")
\t\tlocal sus = 0
\t\tfor _, n in ipairs(c.notes) do if n.sustain > 0 then sus = sus + 1 end end
\t\tok(sus == %d, "%s sustain count: " .. sus)
\t\tok(c.bpm == %r and c.speed == %r, "%s bpm/speed")
\t\tok(c.name == %s, "%s chart name")
\t\tok(#c.marks == %d, "%s opponent typed marks: " .. #c.marks)
\t\tlocal dn, dm = 0, 0
\t\tfor _, n in ipairs(c.notes) do
\t\t\tif type(n.kind) == "string" and n.kind:lower():find("dodge", 1, true) then dn = dn + 1 end
\t\tend
\t\tfor _, m in ipairs(c.marks) do
\t\t\tif type(m.kind) == "string" and m.kind:lower():find("dodge", 1, true) then dm = dm + 1 end
\t\tend
\t\tok(dn == %d and dm == %d, "%s dodge kinds in notes/marks: " .. dn .. "/" .. dm)
\t\tlocal dd = buildDodgeTimes({ chart = %s }, c.notes, c.events, c.marks)
\t\tok(#dd == %d, "%s Bot Play dodge times: " .. #dd)
%s\tend
end
""" % (var, name, len(notes), name, first[0], first[1], float(first[2]), name, last[0], name,
       sustains, name, float(song.get("bpm") or 0), float(song.get("speed") or 0), name,
       lua(song.get("song") or ""), name, len(marks), name, dodge_notes, dodge_marks, name,
       lua(name), dodge_count, name, extra))

out.append('print(string.format("reanim chart tests: %d passed, %d failed", passed, failed))\nif failed > 0 then error("reanim chart tests failed") end\n')

Path(".build").mkdir(exist_ok=True)
Path(".build/test_reanim_dodge.lua").write_text("".join(out), encoding="utf-8")
print("wrote .build/test_reanim_dodge.lua", sum(len(x) for x in out), "chars")
