import sys
from pathlib import Path

path = Path("source/reanim.lua")
src = path.read_text(encoding="utf-8")

old_lookup = r'''local function AssetGetPathFromFilename(filename)
	local filetype = "Unknown/"
	local lower = filename:lower()
	if lower:sub(-4, -1) == ".mp3" then
		filetype = "Sounds/"
	elseif lower:sub(-5, -1) == ".anim" or lower:sub(-5, -1) == ".json" then
		filetype = "Anims/"
'''

new_lookup = r'''local function AssetGetPathFromFilename(filename)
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
					if type(itemPath) == "string" and not itemPath:find("[/\\]") then
						itemPath = dir .. "/" .. itemPath
					end
					local name = type(itemPath) == "string" and itemPath:match("([^/\\]+)$") or nil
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
'''

old_ensure = r'''local function AssetEnsure(list)
	local ok = true
	for _,filename in list do
		if not AssetDownload(filename) then
			ok = false
		end
	end
	return ok
end
'''

new_ensure = r'''local function AssetEnsure(list)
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
'''

for name, old, new in (("lookup", old_lookup, new_lookup), ("ensure", old_ensure, new_ensure)):
    if src.count(old) != 1:
        sys.exit("anchor count %s: %d" % (name, src.count(old)))
    src = src.replace(old, new, 1)

path.write_text(src, encoding="utf-8")
print("patched reanim.lua:", len(src), "chars")
