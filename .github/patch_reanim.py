import sys
from pathlib import Path

path = Path("source/reanim.lua")
src = path.read_text(encoding="utf-8")

old_lookup = (
    'local function AssetGetPathFromFilename(filename)\n'
    '\tlocal filetype = "Unknown/"\n'
    '\tlocal lower = filename:lower()\n'
    '\tif lower:sub(-4, -1) == ".mp3" then\n'
    '\t\tfiletype = "Sounds/"\n'
    '\telseif lower:sub(-5, -1) == ".anim" or lower:sub(-5, -1) == ".json" then\n'
    '\t\tfiletype = "Anims/"\n'
)

new_lookup = (
    'local function AssetGetPathFromFilename(filename)\n'
    '\tlocal lower = filename:lower()\n'
    '\tif lower:sub(-5, -1) == ".json" then\n'
    '\t\tfor _, dir in ipairs({"Anims/", "Unknown/", ""}) do\n'
    '\t\t\tlocal candidate = "UhhhhhhReanim/Content/" .. dir .. filename\n'
    '\t\t\tlocal s, exists = pcall(isfile, candidate)\n'
    '\t\t\tif s and exists then\n'
    '\t\t\t\treturn candidate\n'
    '\t\t\tend\n'
    '\t\tend\n'
    '\t\tfor _, dir in ipairs({"UhhhhhhReanim/Content/Anims", "UhhhhhhReanim/Content/Unknown", "UhhhhhhReanim/Content"}) do\n'
    '\t\t\tlocal s, items = pcall(listfiles, dir)\n'
    '\t\t\tif s and type(items) == "table" then\n'
    '\t\t\t\tfor _, item in ipairs(items) do\n'
    '\t\t\t\t\tlocal name = tostring(item):match("([^/\\\\]+)$")\n'
    '\t\t\t\t\tif name and name:lower() == lower then\n'
    '\t\t\t\t\t\treturn item\n'
    '\t\t\t\t\tend\n'
    '\t\t\t\tend\n'
    '\t\t\tend\n'
    '\t\tend\n'
    '\t\treturn "UhhhhhhReanim/Content/Anims/" .. filename\n'
    '\tend\n'
    '\tlocal filetype = "Unknown/"\n'
    '\tif lower:sub(-4, -1) == ".mp3" then\n'
    '\t\tfiletype = "Sounds/"\n'
    '\telseif lower:sub(-5, -1) == ".anim" then\n'
    '\t\tfiletype = "Anims/"\n'
)

old_ensure = (
    'local function AssetEnsure(list)\n'
    '\tlocal ok = true\n'
    '\tfor _,filename in list do\n'
    '\t\tif not AssetDownload(filename) then\n'
    '\t\t\tok = false\n'
    '\t\tend\n'
    '\tend\n'
    '\treturn ok\n'
    'end\n'
)

new_ensure = (
    'local function AssetEnsure(list)\n'
    '\tlocal ok = true\n'
    '\tfor _,filename in list do\n'
    '\t\tif filename:lower():sub(-5, -1) == ".json" then\n'
    '\t\t\tAssetDownload(filename)\n'
    '\t\telseif not AssetDownload(filename) then\n'
    '\t\t\tok = false\n'
    '\t\tend\n'
    '\tend\n'
    '\treturn ok\n'
    'end\n'
)

if src.count(old_lookup) != 1:
    sys.exit("lookup anchor count: %d" % src.count(old_lookup))
if src.count(old_ensure) != 1:
    sys.exit("ensure anchor count: %d" % src.count(old_ensure))

src = src.replace(old_lookup, new_lookup, 1)
src = src.replace(old_ensure, new_ensure, 1)

path.write_text(src, encoding="utf-8")
print("patched", len(src))
