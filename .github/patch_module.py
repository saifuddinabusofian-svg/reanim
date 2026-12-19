import re
import sys
from pathlib import Path

src_path = Path(sys.argv[1])
out_path = Path(sys.argv[2])
src = src_path.read_text(encoding="utf-8")

# 1. chart file names must match the uploaded charts
renames = {
    '"huggy music.json"': '"huggy_music.json"',
    '"Im-ballin-bro.json"': '"im-ballin-bro.json"',
    '"Im-boxing-match-man.json"': '"im-boxing-match-man.json"',
}
for old, new in renames.items():
    if old in src:
        n = src.count(old)
        src = src.replace(old, new)
        print("renamed %s -> %s (%d)" % (old, new, n))
    elif new in src:
        print("already renamed: " + new)
    else:
        print("WARN chart name not found: " + old)

# 1b. fix the stale comment left by the previous patched module
old_comment = (
    "-- Charts are NOT in m.Assets: reanim.lua refuses to start a moveset unless every\n"
    "-- m.Assets entry exists (AssetEnsure), so one missing chart would kill the whole\n"
    "-- moveset. loadChart reads the .json itself from disk or CHART_BASE_URL below.\n"
)
new_comment = (
    "-- Charts are in m.Assets: reanim.lua downloads .json charts from this repo's\n"
    "-- content/ folder into UhhhhhhReanim/Content/Anims/ (AnimLib.Chart.Find), and\n"
    "-- a missing .json no longer blocks AssetEnsure.\n"
)
if old_comment in src:
    src = src.replace(old_comment, new_comment, 1)
    print("comment: updated")
elif new_comment in src:
    print("comment: already updated")
else:
    print("WARN comment anchor not found")

# 2. put the charts back into m.Assets (reanim.lua downloads .json from the chart repo
#    and a missing .json no longer blocks AssetEnsure)
if "table.insert(m.Assets, s.chart)" not in src:
    pat = re.compile(
        r"(for[ \t]+_[ \t]*,[ \t]*s[ \t]+in[ \t]+ipairs\(SONGS\)[ \t]+do\r?\n)"
        r"([ \t]*table\.insert\(m\.Assets,[ \t]*s\.file\)\r?\n)"
        r"([ \t]*end)"
    )
    m = pat.search(src)
    if not m:
        sys.exit("anchor: m.Assets for-loop not found")
    add = "\tif s.chart then table.insert(m.Assets, s.chart) end\n"
    src = src[:m.end(2)] + add + src[m.end(2):]
    print("m.Assets: charts added back")
else:
    print("m.Assets: charts already present")

# 3. replace the whole local chart loader with AnimLib.Chart calls
i = src.find("CHART (FNF .json)")
if i < 0:
    sys.exit("CHART header not found")
start = src.rfind("\n", 0, i) + 1
j = src.find("local function playMusic(fileName)")
if j < 0:
    sys.exit("playMusic not found")

new_block = """-- \u2500\u2500 CHART (FNF .json) \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n-- Parsing is built into reanim.lua (AnimLib.Chart): Psych flat charts
-- (notes.normal: {t, d, l, k}) and legacy section charts. Charts are listed
-- in m.Assets, so reanim.lua downloads them into UhhhhhhReanim/Content/Anims/.
local function loadChart(song)
	if not song then return nil, "no song selected" end
	if not (AnimLib and AnimLib.Chart) then
		return nil, "reanim.lua has no AnimLib.Chart - load the updated reanim.lua"
	end
	local names, seen = {}, {}
	local function addName(n)
		if type(n) ~= "string" or n == "" then return end
		local key = n:lower()
		if seen[key] then return end
		seen[key] = true
		table.insert(names, n)
	end
	addName(song.chart)
	local fileBase = tostring(song.file or ""):gsub("%.[%w]+$", "")
	for _, b in ipairs({fileBase, song.label}) do
		if type(b) == "string" and b ~= "" then
			addName(b .. ".json")
			addName((b:gsub(" ", "_")) .. ".json")
		end
	end
	local lastErr = nil
	for _, name in ipairs(names) do
		local chart, info = AnimLib.Chart.Find(name)
		if chart then return chart.notes, info end
		lastErr = info
	end
	return nil, lastErr or "chart not found"
end

-- \u2500\u2500 MUSIC \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"""
src = src[:start] + new_block + src[j:]
out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(src, encoding="utf-8")
print("wrote", out_path, len(src), "chars")
