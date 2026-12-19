import json
import sys
from pathlib import Path

src = Path("source/reanim.lua").read_text(encoding="utf-8")


def cut(a, b):
    i = src.find(a)
    if i < 0:
        sys.exit("missing anchor: " + a)
    j = src.find(b, i)
    if j < 0:
        sys.exit("missing end anchor: " + b)
    return src[i:j].rstrip()


i = src.find("-- >>> UhhhhhhChart >>>")
j = src.find("-- <<< UhhhhhhChart <<<")
if i < 0 or j < 0:
    sys.exit("chart block markers missing")
chart_code = src[i + len("-- >>> UhhhhhhChart >>>"):j].strip("\n")

lookup_code = cut("local function AssetGetPathFromFilename(filename)", "local _Assetdownloading = {}")
urlencode_code = cut("local function EnsureUrlEncode(source)", "local function AssetDownloadAgent(")
download_code = cut("local function AssetDownload(filename)", "local function AssetGetContentId(filename)")
ensure_code = cut("local function AssetEnsure(list)", "local function ProtectedChat(content)")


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
        return '"' + v.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
    if isinstance(v, list):
        return "{" + ", ".join(lua(x) for x in v) + "}"
    if isinstance(v, dict):
        return "{" + ", ".join("[" + lua(k) + "] = " + lua(x) for k, x in v.items()) + "}"
    raise TypeError(type(v))


charts = ["huggy_music.json", "mathismath.json", "im-ballin-bro.json", "im-boxing-match-man.json"]
for name in charts:
    p = Path("content") / name
    if not p.exists():
        print("chart missing:", name)
        continue
    d = json.loads(p.read_text(encoding="utf-8"))
    notes = d.get("notes")
    if isinstance(notes, dict):
        keys = ",".join(notes.keys())
        chosen = notes.get("normal")
        if not isinstance(chosen, list):
            chosen = next((v for v in notes.values() if isinstance(v, list)), [])
        pc = sum(1 for n in chosen if isinstance(n, dict) and isinstance(n.get("d"), (int, float)) and n["d"] < 4)
        print("%s: notes keys=[%s] normal=%d player=%d" % (name, keys, len(chosen), pc))
    else:
        print("%s: notes is %s" % (name, type(notes).__name__))

imbox = json.loads(Path("content/im-boxing-match-man.json").read_text(encoding="utf-8"))
normal = imbox["notes"]["normal"]
player = sorted(
    [n for n in normal if isinstance(n.get("d"), (int, float)) and n["d"] < 4],
    key=lambda n: (float(n["t"]), int(n["d"]) % 4),
)
count = len(player)
first = player[0]
last = player[-1]
sustained = sum(1 for n in player if float(n.get("l", 0) or 0) > 0)

HEAD = """local passed, failed = 0, 0
local function ok(cond, msg)
	if cond then passed = passed + 1; print("ok   " .. msg)
	else failed = failed + 1; print("FAIL " .. msg) end
end
-- Luau's built-in string table is read-only in the CLI: shadow it with a copy
local __string = {}
for k, v in pairs(string) do __string[k] = v end
__string.split = function(s, sep)
	local out, start = {}, 1
	while true do
		local i = __string.find(s, sep, start, true)
		if not i then break end
		out[#out + 1] = __string.sub(s, start, i - 1)
		start = i + #sep
	end
	out[#out + 1] = __string.sub(s, start)
	return out
end
local string = __string
local __files, __dirs, __json = {}, {}, nil
local HttpService = { JSONDecode = function(self, text) return __json end }
local function isfile(p) return __files[p] ~= nil end
local function listfiles(d) return __dirs[d] or {} end
local function readfile(p) return __files[p] end
local AnimLib = {}
UhhhhhhRaw = "https://raw.githubusercontent.com/STEVE-916-create/Uhhhhhh/main/"
UhhhhhhStoreRaw = "https://raw.githubusercontent.com/STEVE-916-create/Uhhhhhh-Store/main/"
UhhhhhhChartRaw = "https://raw.githubusercontent.com/saifuddinabusofian-svg/reanim/main/content/"
"""

TESTS = """
-- routing: AssetGetPathFromFilename ------------------------------------
__files = { ["UhhhhhhReanim/Content/Anims/huggy_music.json"] = "{}" }
__dirs = {}
ok(AssetGetPathFromFilename("huggy_music.json") == "UhhhhhhReanim/Content/Anims/huggy_music.json", "json exact in Anims")

__files = {}
__dirs = { ["UhhhhhhReanim/Content/Anims"] = { "UhhhhhhReanim/Content/Anims/Huggy_Music.JSON" } }
ok(AssetGetPathFromFilename("huggy_music.json") == "UhhhhhhReanim/Content/Anims/Huggy_Music.JSON", "json case-insensitive via listfiles")

__dirs = { ["UhhhhhhReanim/Content/Unknown"] = { "mathismath.json" } }
ok(AssetGetPathFromFilename("mathismath.json") == "UhhhhhhReanim/Content/Unknown/mathismath.json", "json found in Unknown")

__dirs = {}
ok(AssetGetPathFromFilename("missing.json") == "UhhhhhhReanim/Content/Anims/missing.json", "missing json default path")
ok(AssetGetPathFromFilename("boy idle.anim") == "UhhhhhhReanim/Content/Anims/boy idle.anim", "anim path unchanged")
ok(AssetGetPathFromFilename("huggy music.mp3") == "UhhhhhhReanim/Content/Sounds/huggy music.mp3", "mp3 path unchanged")

-- downloads / ensure ----------------------------------------------------
local captured = nil
AssetDownloadAgent = function(source, filename, path)
	captured = { source = source, filename = filename, path = path }
	return not tostring(filename):find("^missing")
end
AssetDownload("huggy_music.json")
ok(captured and captured.source == UhhhhhhChartRaw .. "huggy_music.json", "json downloads from chart repo")
ok(captured and captured.path == "UhhhhhhReanim/Content/Anims/huggy_music.json", "json download target path")
AssetDownload("boy idle.anim")
ok(captured and captured.source == UhhhhhhRaw .. "content/boy%20idle.anim", "anim download from upstream")
ok(AssetEnsure({ "boy idle.anim", "missing.json" }) == true, "missing json never blocks AssetEnsure")
ok(AssetEnsure({ "missing.anim" }) == false, "missing anim still blocks AssetEnsure")

-- legacy section chart --------------------------------------------------
local legacy = {
	song = {
		song = "Test",
		bpm = 120,
		notes = {
			{ mustHitSection = true, sectionNotes = { { 0, 0, 0 }, { 500, 4, 0 }, { 1000, 2, 250 }, { 1500, 6, 0 } } },
			{ mustHitSection = false, sectionNotes = { { 2000, 0, 0 }, { 2500, 5, 100 } } },
		},
	},
}
local legacyChart = AnimLib.Chart.FromTable(legacy, "normal")
ok(legacyChart ~= nil and #legacyChart.notes == 3, "legacy sections: player note count")
if legacyChart then
	ok(legacyChart.notes[1].time == 0 and legacyChart.notes[1].col == 0, "legacy note 1")
	ok(legacyChart.notes[2].time == 1000 and legacyChart.notes[2].col == 2 and legacyChart.notes[2].sustain == 250, "legacy note 2")
	ok(legacyChart.notes[3].time == 2500 and legacyChart.notes[3].col == 1 and legacyChart.notes[3].sustain == 100, "legacy note 3")
	ok(legacyChart.bpm == 120 and legacyChart.name == "Test", "legacy meta")
end

-- difficulty fallback ---------------------------------------------------
local easyOnly = AnimLib.Chart.FromTable({ notes = { easy = { { t = 0, d = 0 } } } }, "normal")
ok(easyOnly ~= nil and #easyOnly.notes == 1, "difficulty falls back to the only list")

-- flat chart from real im-boxing-match-man.json ---------------------------
__json = __im_boxing
local flatChart = AnimLib.Chart.FromTable(__json, "normal")
ok(flatChart ~= nil, "im-boxing flat chart parses")
if flatChart then
	ok(#flatChart.notes == __EXPECTED_COUNT, "im-boxing player note count: " .. #flatChart.notes)
	local a = flatChart.notes[1]
	ok(a.time == __FIRST_TIME and a.col == __FIRST_COL and a.sustain == __FIRST_SUSTAIN, "im-boxing first player note")
	local z = flatChart.notes[#flatChart.notes]
	ok(z.time == __LAST_TIME, "im-boxing last player note time")
	local sus = 0
	for _, n in ipairs(flatChart.notes) do
		if n.sustain > 0 then sus = sus + 1 end
	end
	ok(sus == __SUSTAINED_COUNT, "im-boxing sustain count: " .. sus)
end

-- Chart.Parse / Chart.Find ------------------------------------------------
local parsed = AnimLib.Chart.Parse("anything", "normal")
ok(parsed ~= nil and #parsed.notes == __EXPECTED_COUNT, "Chart.Parse uses JSONDecode")

__files = { ["UhhhhhhReanim/Content/Anims/Huggy_Music.JSON"] = "raw json text" }
__dirs = { ["UhhhhhhReanim/Content/Anims"] = { "Huggy_Music.JSON" } }
local found, foundPath = AnimLib.Chart.Find("huggy_music.json")
ok(found ~= nil and foundPath == "UhhhhhhReanim/Content/Anims/Huggy_Music.JSON", "Chart.Find normalized match")
ok(found ~= nil and #found.notes == __EXPECTED_COUNT, "Chart.Find parsed chart")

__files = {}
__dirs = {}
local miss, missErr = AnimLib.Chart.Find("nope.json")
ok(miss == nil and type(missErr) == "string", "Chart.Find missing chart error")

print(string.format("chart tests: %d passed, %d failed", passed, failed))
if failed > 0 then error("chart tests failed") end
"""

tests = TESTS
tests = tests.replace("__EXPECTED_COUNT", str(count))
tests = tests.replace("__FIRST_TIME", repr(float(first["t"])))
tests = tests.replace("__FIRST_COL", str(int(first["d"]) % 4))
tests = tests.replace("__FIRST_SUSTAIN", repr(float(first.get("l", 0) or 0)))
tests = tests.replace("__LAST_TIME", repr(float(last["t"])))
tests = tests.replace("__SUSTAINED_COUNT", str(sustained))

out = [HEAD, "\n-- chart block from source/reanim.lua\n", chart_code, "\n", lookup_code, "\n", urlencode_code, "\n", download_code, "\n", ensure_code, "\n", "\nlocal __im_boxing = ", lua({"notes": {"normal": normal}}), "\n", tests]
Path(".build").mkdir(exist_ok=True)
Path(".build/test_chart.lua").write_text("\n".join(out), encoding="utf-8")
print("wrote .build/test_chart.lua", sum(len(x) for x in out), "chars")
