import sys
from pathlib import Path

path = Path("source/reanim.lua")
src = path.read_text(encoding="utf-8")

if "UhhhhhhChartMedia" in src:
    print("reanim.lua: own media patch already applied")
    sys.exit(0)


def swap(name, old, new):
    global src
    n = src.count(old)
    if n != 1:
        sys.exit("anchor %s: expected 1 occurrence, found %d" % (name, n))
    src = src.replace(old, new, 1)


old_urlencode = """local function EnsureUrlEncode(source)
\treturn source:gsub("[^%w%-%._~/]", function(c)
\t\treturn string.format("%%%02X", string.byte(c))
\tend)
end
"""
new_urlencode = old_urlencode + """
-- FNF songs for the silly_billy moveset: local file name (Content/Sounds) -> file name in this repo's content/.
local UhhhhhhChartMedia = {
\t["huggy music.mp3"] = "huggy_music.mp3",
\t["mathismath.mp3"] = "mathismath.mp3",
\t["im-ballin-bro.mp3"] = "im-ballin-bro.mp3",
\t["im-boxing-match-man.mp3"] = "im-boxing-match-man.mp3",
}
"""
swap("media table", old_urlencode, new_urlencode)

old_download = """\telseif UhhhhhhChartRaw ~= "" and filename:lower():sub(-5, -1) == ".json" then
\t\tsource = UhhhhhhChartRaw .. EnsureUrlEncode(filename)
\tend
"""
new_download = """\telseif UhhhhhhChartRaw ~= "" and filename:lower():sub(-5, -1) == ".json" then
\t\tsource = UhhhhhhChartRaw .. EnsureUrlEncode(filename)
\telseif UhhhhhhChartRaw ~= "" and UhhhhhhChartMedia[filename:lower()] then
\t\tsource = UhhhhhhChartRaw .. EnsureUrlEncode(UhhhhhhChartMedia[filename:lower()])
\tend
"""
swap("media download", old_download, new_download)

path.write_text(src, encoding="utf-8")
print("patched reanim.lua (own media):", len(src), "chars")
