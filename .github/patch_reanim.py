import sys
from pathlib import Path

path = Path("source/reanim.lua")
src = path.read_text(encoding="utf-8")

if "UhhhhhhChartRaw" in src:
    print("reanim.lua: built-in chart patch already applied")
    sys.exit(0)


def swap(name, old, new):
    global src
    n = src.count(old)
    if n != 1:
        sys.exit("anchor %s: expected 1 occurrence, found %d" % (name, n))
    src = src.replace(old, new, 1)


# 1. chart repo config
old_config = """local UhhhhhhStoreRaw = "https://raw.githubusercontent.com/" .. UhhhhhhStoreRepo .. "/main/"
"""
new_config = """local UhhhhhhStoreRaw = "https://raw.githubusercontent.com/" .. UhhhhhhStoreRepo .. "/main/"
-- FNF .json charts are downloaded from this repo's content/ folder ("" = use UhhhhhhRaw instead).
local UhhhhhhChartRepo = "saifuddinabusofian-svg/reanim"
local UhhhhhhChartBranch = "main"
local UhhhhhhChartRaw = "https://raw.githubusercontent.com/" .. UhhhhhhChartRepo .. "/" .. UhhhhhhChartBranch .. "/content/"
"""
swap("config", old_config, new_config)

# 2. .json lookup across content folders, case-insensitive
old_lookup = """local function AssetGetPathFromFilename(filename)
	local filetype = "Unknown/"
	local lower = filename:lower()
	if lower:sub(-4, -1) == ".mp3" then
		filetype = "Sounds/"
	elseif lower:sub(-5, -1) == ".anim" or lower:sub(-5, -1) == ".json" then
		filetype = "Anims/"
"""
new_lookup = """local function AssetGetPathFromFilename(filename)
	local lower = filename:lower()
	if lower:sub(-5, -1) == ".json" then
		for _, dir in ipairs({"UhhhhhhReanim/Content/Anims", "UhhhhhhReanim/Content/Unknown", "UhhhhhhReanim/Content"}) do
			local candidate = dir .. "/" .. filename
			local s, exists = pcall(isfile, candidate)
			if s and exists then
				return candidate
			end
			local s2, items = pcall(listfiles, dir)
			if s2 and type(items) == "table" then
				for _, item in ipairs(items) do
					local itemPath = item
					if type(itemPath) == "string" and not itemPath:find("/") then
						itemPath = dir .. "/" .. itemPath
					end
					local name = type(itemPath) == "string" and itemPath:match("([^/]+)$") or nil
					if name and name:lower() == lower then
						return itemPath
					end
				end
			end
		end
		return "UhhhhhhReanim/Content/Anims/" .. filename
	end
	local filetype = "Unknown/"
	if lower:sub(-4, -1) == ".mp3" then
		filetype = "Sounds/"
	elseif lower:sub(-5, -1) == ".anim" then
		filetype = "Anims/"
"""
swap("lookup", old_lookup, new_lookup)

# 3. .json downloads go to the chart repo content/
old_download = """local function AssetDownload(filename)
	local source = UhhhhhhRaw .. "content/" .. EnsureUrlEncode(filename)
	local split = string.split(filename, "@")
	if #split > 1 then
		filename = table.remove(split, 1)
		source = table.concat(split, "@")
	end
"""
new_download = """local function AssetDownload(filename)
	local source = UhhhhhhRaw .. "content/" .. EnsureUrlEncode(filename)
	local split = string.split(filename, "@")
	if #split > 1 then
		filename = table.remove(split, 1)
		source = table.concat(split, "@")
	elseif UhhhhhhChartRaw ~= "" and filename:lower():sub(-5, -1) == ".json" then
		source = UhhhhhhChartRaw .. EnsureUrlEncode(filename)
	end
"""
swap("download", old_download, new_download)

# 4. missing .json never blocks AssetEnsure
old_ensure = """local function AssetEnsure(list)
	local ok = true
	for _,filename in list do
		if not AssetDownload(filename) then
			ok = false
		end
	end
	return ok
end
"""
new_ensure = """local function AssetEnsure(list)
	local ok = true
	for _,filename in list do
		if not AssetDownload(filename) then
			if filename:lower():sub(-5, -1) ~= ".json" then
				ok = false
			end
		end
	end
	return ok
end
"""
swap("ensure", old_ensure, new_ensure)

# 5. AnimLib.Chart (built-in FNF chart reader)
chart_block = """	-- >>> UhhhhhhChart >>>
	AnimLib.Chart = {}
	local ChartLib = AnimLib.Chart
	ChartLib.Difficulty = "normal"
	ChartLib.Directions = {"left", "down", "up", "right"}

	local function ChartNormalizeName(name)
		return (tostring(name or ""):lower():gsub("%.json$", ""):gsub("[^%w]", ""))
	end

	function ChartLib.FromTable(data, difficulty)
		if type(data) ~= "table" then return nil, "chart is not a table" end
		difficulty = tostring(difficulty or ChartLib.Difficulty or "normal"):lower()
		local root = data
		if type(data.song) == "table" and type(data.song.notes) == "table" then
			root = data.song
		end
		local chart = {
			name = "",
			bpm = tonumber(root.bpm or root.BPM) or 0,
			speed = 0,
			difficulty = difficulty,
			notes = {},
			time = 0,
		}
		if type(root.song) == "string" then chart.name = root.song end
		if type(root.songname) == "string" then chart.name = root.songname end
		if type(root.speed) == "number" then chart.speed = root.speed end
		if type(data.scrollSpeed) == "table" then
			chart.speed = tonumber(data.scrollSpeed[difficulty] or data.scrollSpeed.normal or data.scrollSpeed.default) or chart.speed
		end
		local out = chart.notes
		local count = 0
		local function push(t, d, l, k)
			if type(t) ~= "number" or type(d) ~= "number" then return end
			count += 1
			out[count] = {
				time = t,
				col = math.floor(d) % 4,
				sustain = type(l) == "number" and l or 0,
				kind = k,
			}
		end
		local function fromFlat(list)
			for _, n in ipairs(list) do
				if type(n) == "table" then
					local t = tonumber(n.t or n.time or n[1])
					local d = tonumber(n.d or n.data or n[2])
					if t ~= nil and d ~= nil and d < 4 then
						push(t, d, tonumber(n.l or n.sustain or n[3]) or 0, n.k or n.kind or n.type or n[4])
					end
				end
			end
		end
		local function fromSections(sections)
			for _, section in ipairs(sections) do
				if type(section) == "table" and type(section.sectionNotes) == "table" then
					local mustHit = section.mustHitSection == true
					for _, n in ipairs(section.sectionNotes) do
						if type(n) == "table" and type(n[1]) == "number" and n[1] >= 0 and type(n[2]) == "number" then
							local raw = n[2]
							local playerNote = mustHit
							if raw > 3 then playerNote = not mustHit end
							if playerNote then
								push(n[1], raw, n[3], n[4])
							end
						end
					end
				end
			end
		end
		if type(root.notes) == "table" then
			local first = root.notes[1]
			if type(first) == "table" and (type(first.sectionNotes) == "table" or first.mustHitSection ~= nil) then
				fromSections(root.notes)
			else
				local list = root.notes[difficulty]
				if type(list) ~= "table" then
					for _, key in ipairs({"normal", "hard", "easy", "default"}) do
						if type(root.notes[key]) == "table" then
							list = root.notes[key]
							break
						end
					end
				end
				if type(list) ~= "table" then
					for _, v in pairs(root.notes) do
						if type(v) == "table" and type(v[1]) == "table" and (v[1].t ~= nil or v[1].d ~= nil) then
							list = v
							break
						end
					end
				end
				if type(list) == "table" then
					fromFlat(list)
				end
			end
		elseif type(root.sectionNotes) == "table" then
			fromSections({root})
		end
		if count == 0 then return nil, "chart has no player notes" end
		table.sort(out, function(a, b)
			if a.time == b.time then
				return a.col < b.col
			end
			return a.time < b.time
		end)
		chart.time = out[#out].time
		return chart
	end

	function ChartLib.Parse(text, difficulty)
		if type(text) ~= "string" or text == "" then return nil, "empty chart" end
		text = text:gsub("^\\239\\187\\191", "")
		local ok, data = pcall(function()
			return HttpService:JSONDecode(text)
		end)
		if not ok or type(data) ~= "table" then return nil, "invalid chart JSON" end
		return ChartLib.FromTable(data, difficulty)
	end

	function ChartLib.FromFile(path, difficulty)
		if type(path) ~= "string" or path == "" then return nil, "no chart path" end
		if type(readfile) ~= "function" then return nil, "readfile is not available" end
		local ok, text = pcall(readfile, path)
		if not ok or type(text) ~= "string" then return nil, "could not read " .. tostring(path) end
		return ChartLib.Parse(text, difficulty)
	end

	function ChartLib.Find(name, difficulty)
		name = tostring(name or "")
		local lowerName = name:lower()
		local wanted = ChartNormalizeName(name)
		local exact, loose = nil, nil
		for _, dir in ipairs({"UhhhhhhReanim/Content/Anims", "UhhhhhhReanim/Content/Unknown", "UhhhhhhReanim/Content"}) do
			local ok, items = pcall(listfiles, dir)
			if ok and type(items) == "table" then
				for _, item in ipairs(items) do
					local p = item
					if type(p) == "string" and not p:find("/") then
						p = dir .. "/" .. p
					end
					if type(p) == "string" and p:lower():sub(-5, -1) == ".json" then
						local base = p:match("([^/]+)$") or p
						if base:lower() == lowerName then
							exact = exact or p
						elseif wanted ~= "" and ChartNormalizeName(base) == wanted then
							loose = loose or p
						end
					end
				end
			end
		end
		local path = exact or loose
		if not path then return nil, "chart not found: " .. name end
		local chart, err = ChartLib.FromFile(path, difficulty)
		if not chart then return nil, err end
		return chart, path
	end
	-- <<< UhhhhhhChart <<<
"""
old_anim = """	AnimLib.Track = Track
	local Animator = {}
	Animator.__index = Animator
"""
new_anim = "\tAnimLib.Track = Track\n" + chart_block + "\tlocal Animator = {}\n\tAnimator.__index = Animator\n"
swap("animlib", old_anim, new_anim)

path.write_text(src, encoding="utf-8")
print("patched reanim.lua:", len(src), "chars")
