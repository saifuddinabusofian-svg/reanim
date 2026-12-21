import sys
from pathlib import Path

p = Path(sys.argv[1] if len(sys.argv) > 1 else "modules/silly_billy.lua")
out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else p
src = p.read_text(encoding="utf-8")

if ">>> SBClick >>>" in src:
    print("no-click patch already applied")
    if out_path != p:
        out_path.write_text(src, encoding="utf-8")
    sys.exit(0)

changed = []


def swap(name, old, new):
    global src
    n = src.count(old)
    if n != 1:
        sys.exit("noclick anchor %s: expected 1 occurrence, found %d" % (name, n))
    src = src.replace(old, new, 1)
    changed.append(name)


# 1. no-click kind helpers, after the SBBlock section
swap("helpers", """-- <<< SBBlock <<<

local function playMusic(fileName)
""", """-- <<< SBBlock <<<

-- >>> SBClick >>>
-- chart note kinds the player does not click (ghost notes): Bot Play skips
-- them entirely — no anim, no press, no interrupt of a held note.
-- no:   bluebone, fire, ink, blackdeath, tunnelink, tunneldeath
-- click: orangebone, parry, tunnelnormal (and every kind not listed above)
local NO_CLICK_KINDS = {
\tbluebone = true,
\tfire = true,
\tink = true,
\tblackdeath = true,
\ttunnelink = true,
\ttunneldeath = true,
}

local function noClickKind(k)
\tlocal s = tostring(k or ""):lower():gsub("[%s_%-]", "")
\tif s == "" then return false end
\treturn NO_CLICK_KINDS[s] == true
end
-- <<< SBClick <<<

local function playMusic(fileName)
""")

# 2. botStart: filter no-click notes out of botNotes, report the count
swap("botStart", """\tbotNotes = notes
\tbotDodges = buildDodgeTimes(song, notes, events, marks)
\tbotBlocks = nil
\tbotBlockIndex = 1
\tif boxSongActive() then
\t\tbotBlocks = buildBlockTimes(notes, opps)
\tend
\tbotDodgeIndex = 1
\tlocal dodgeCount = #botDodges
""", """\tbotDodges = buildDodgeTimes(song, notes, events, marks)
\tbotBlocks = nil
\tbotBlockIndex = 1
\tif boxSongActive() then
\t\tbotBlocks = buildBlockTimes(notes, opps)
\tend
\tlocal clicked, skipped = {}, 0
\tfor _, n in ipairs(notes) do
\t\tif type(n) == "table" and noClickKind(n.kind) then
\t\t\tskipped = skipped + 1
\t\telse
\t\t\tclicked[#clicked + 1] = n
\t\tend
\tend
\tnotes = clicked
\tbotNotes = notes
\tbotDodgeIndex = 1
\tlocal dodgeCount = #botDodges
\tif skipped > 0 then
\t\tinfo = tostring(info) .. " - " .. skipped .. " no-click"
\tend
""")

out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(src, encoding="utf-8")
print("patched no-click", p, "->", out_path, len(src), "chars;", ", ".join(changed))
