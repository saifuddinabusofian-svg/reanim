import sys
from pathlib import Path

p = Path(sys.argv[1] if len(sys.argv) > 1 else "modules/silly_billy.lua")
out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else p
src = p.read_text(encoding="utf-8")

if "SBBox" in src:
    print("box patch already applied")
    if out_path != p:
        out_path.write_text(src, encoding="utf-8")
    sys.exit(0)

changed = []


def swap(name, old, new):
    global src
    n = src.count(old)
    if n != 1:
        sys.exit("box anchor %s: expected 1 occurrence, found %d" % (name, n))
    src = src.replace(old, new, 1)
    changed.append(name)


# 1. ASSETS: attack + box anim names
swap("assets",
     '\tdodge2 = "dodge_2.anim", -- Bot Play second dodge anim (50% pick)\n',
     '\tdodge2 = "dodge_2.anim", -- Bot Play second dodge anim (50% pick)\n'
     '\tattack = "attack.anim", -- Bot Play attack anim (box songs\' punch notes)\n'
     '\tbox = {\n'
     '\t\tidle  = "idle box.anim",\n'
     '\t\tup    = "box UP.anim",\n'
     '\t\tdown  = "box Down.anim",\n'
     '\t\tleft  = "box Left.anim",\n'
     '\t\tright = "box Right.anim",\n'
     '\t},\n')

# 2. attack + box keys / files / songs right after the dodge candidate lists
swap("box lists",
     'local DODGE_ANIMS_2 = { ASSETS.dodge2, "boy dodge 2.anim" }\n',
     'local DODGE_ANIMS_2 = { ASSETS.dodge2, "boy dodge 2.anim" }\n'
     '\n'
     '-- attack + box anims: files are matched loosely in Anims/ - case, spaces\n'
     '-- and underscores do not matter ("box UP.anim", "box_up.anim" and\n'
     '-- "boxup.anim" all hit the same slot)\n'
     '-- >>> SBBox >>>\n'
     'local BOX_ANIM_KEYS = {\n'
     '\tattack = { attack = true, boyattack = true },\n'
     '\tidle   = { idlebox = true, boxidle = true },\n'
     '\tup     = { boxup = true },\n'
     '\tdown   = { boxdown = true },\n'
     '\tleft   = { boxleft = true },\n'
     '\tright  = { boxright = true },\n'
     '}\n'
     'local BOX_ANIM_FILES = {\n'
     '\tattack = { ASSETS.attack, "boy attack.anim" },\n'
     '\tidle   = { ASSETS.box.idle, "box idle.anim" },\n'
     '\tup     = { ASSETS.box.up },\n'
     '\tdown   = { ASSETS.box.down },\n'
     '\tleft   = { ASSETS.box.left },\n'
     '\tright  = { ASSETS.box.right },\n'
     '}\n'
     '-- songs whose directional + idle anims come from the box set instead of\n'
     '-- the boy / reanimated anims (chart names, lowercase, no .json)\n'
     'local BOX_SONGS = {\n'
     '\t["im-boxing-match-man"] = true,\n'
     '\t["im-ballin-bro"] = true,\n'
     '\t["sporting-hard-reanim"] = true,\n'
     '}\n'
     '-- <<< SBBox <<<\n')

# 3. anim locals
swap("anim locals",
     'local animDodge = nil\nlocal animDodge2 = nil\nlocal animReanim = {}\n',
     'local animDodge = nil\nlocal animDodge2 = nil\nlocal animAttack = nil\n'
     'local animBox = { idle = nil, up = nil, down = nil, left = nil, right = nil }\n'
     'local animReanim = {}\n')

# 5. box song check + box anims in normalAnim / pickAnim / idle
swap("normalAnim pickAnim",
     'local function normalAnim(dir)\n'
     '\tif dir == "right" then return animRight\n'
     '\telseif dir == "left"  then return animLeft\n'
     '\telseif dir == "up"    then return animUp\n'
     '\telseif dir == "down"  then return animDown\n'
     '\tend\n'
     '\treturn nil\n'
     'end\n'
     '\n'
     '-- FNF-style either/or: roll against CHANCE_REANIMATED, fall back to boy\n'
     'local function pickAnim(dir)\n'
     '\tlocal variant = animReanim[dir]\n'
     '\tif variant and CHANCE_REANIMATED > 0 and math.random() < CHANCE_REANIMATED then\n'
     '\t\treturn variant\n'
     '\tend\n'
     '\treturn normalAnim(dir)\n'
     'end\n',
     '-- the box set is used only while one of the BOX_SONGS is selected\n'
     'local function boxSongActive()\n'
     '\tlocal song = SONGS[currentSong]\n'
     '\tif not song then return false end\n'
     '\tlocal key = tostring(song.chart or ""):lower():gsub("%.json$", "")\n'
     '\treturn BOX_SONGS[key] == true\n'
     'end\n'
     '\n'
     'local function normalAnim(dir)\n'
     '\tif boxSongActive() then\n'
     '\t\tlocal b = animBox[dir]\n'
     '\t\tif b then return b end\n'
     '\tend\n'
     '\tif dir == "right" then return animRight\n'
     '\telseif dir == "left"  then return animLeft\n'
     '\telseif dir == "up"    then return animUp\n'
     '\telseif dir == "down"  then return animDown\n'
     '\tend\n'
     '\treturn nil\n'
     'end\n'
     '\n'
     '-- FNF-style either/or: roll against CHANCE_REANIMATED, fall back to boy\n'
     '-- (box songs use the box set directly - there is no reanimated box anim)\n'
     'local function pickAnim(dir)\n'
     '\tif boxSongActive() then\n'
     '\t\tlocal b = animBox[dir]\n'
     '\t\tif b then return b end\n'
     '\tend\n'
     '\tlocal variant = animReanim[dir]\n'
     '\tif variant and CHANCE_REANIMATED > 0 and math.random() < CHANCE_REANIMATED then\n'
     '\t\treturn variant\n'
     '\tend\n'
     '\treturn normalAnim(dir)\n'
     'end\n')

swap("idle box",
     '\t\tstate = "idle"\n\t\tsetOnly(animIdle, false)\n',
     '\t\tstate = "idle"\n\t\tlocal idleAnim = animIdle\n'
     '\t\tif boxSongActive() and animBox.idle then idleAnim = animBox.idle end\n'
     '\t\tsetOnly(idleAnim, false)\n')

# 6. attack kind helper, right after the dodge block
swap("attack block",
     '-- <<< SBDodge <<<\n',
     '-- <<< SBDodge <<<\n'
     '\n'
     '-- >>> SBAttack >>>\n'
     '-- box songs\' punch notes (chart kinds: "Blue Serious Punch",\n'
     '-- "Orange Normal Punch", "Kill Blue", "Fake Kill Blue", ...): Bot Play\n'
     '-- plays attack.anim instead of the direction pose\n'
     'local function attackKind(k)\n'
     '\tlocal s = tostring(k or ""):lower()\n'
     '\tif s == "" then return false end\n'
     '\treturn s:find("punch", 1, true) ~= nil or s:find("kill", 1, true) ~= nil\n'
     'end\n'
     '-- <<< SBAttack <<<\n')

# 7. botStart: box anims on the status label
swap("botstart info",
     '\tplayMusic(song.file)\n\treturn notes, info\nend\n',
     '\tif boxSongActive() then\n'
     '\t\tlocal haveBox = animBox.idle or animBox.up or animBox.down or animBox.left or animBox.right\n'
     '\t\tif haveBox then\n'
     '\t\t\tinfo = tostring(info) .. " + box anims"\n'
     '\t\telse\n'
     '\t\t\tinfo = tostring(info) .. " (box anims missing: " .. ASSETS.box.idle .. " / box UP/Down/Left/Right)"\n'
     '\t\t\twarn("[SillyBilly] box anims not found (" .. ASSETS.box.idle .. " / box UP.anim / box Down.anim / box Left.anim / box Right.anim)")\n'
     '\t\tend\n'
     '\tend\n'
     '\tplayMusic(song.file)\n\treturn notes, info\nend\n')

# 8. m.Init: load attack + box anims (loose name match), add to allAnims
swap("init box load",
     '\tallAnims = {}\n'
     '\tfor _, a in ipairs({\n'
     '\t\tanimIdle, animRight, animLeft, animUp, animDown,\n'
     '\t\tanimReanim.right, animReanim.left, animReanim.up, animReanim.down,\n'
     '\t\tanimDodge, animDodge2,\n'
     '\t}) do\n',
     '\t-- attack + box anims: optional, a missing file only warns\n'
     '\tlocal function findBoxAnim(slotName)\n'
     '\t\tlocal keys = BOX_ANIM_KEYS[slotName] or {}\n'
     '\t\tif type(isfile) == "function" then\n'
     '\t\t\tfor _, n in ipairs(BOX_ANIM_FILES[slotName] or {}) do\n'
     '\t\t\t\tlocal sOk, exists = pcall(isfile, "UhhhhhhReanim/Content/Anims/" .. n)\n'
     '\t\t\t\tif sOk and exists then\n'
     '\t\t\t\t\tlocal a = load(n, false)\n'
     '\t\t\t\t\tif a and a.track then return a end\n'
     '\t\t\t\tend\n'
     '\t\t\tend\n'
     '\t\tend\n'
     '\t\tif type(listfiles) == "function" then\n'
     '\t\t\tlocal lOk, items = pcall(listfiles, "UhhhhhhReanim/Content/Anims")\n'
     '\t\t\tif lOk and type(items) == "table" then\n'
     '\t\t\t\tfor _, item in ipairs(items) do\n'
     '\t\t\t\t\tlocal itemPath = tostring(item)\n'
     '\t\t\t\t\tlocal name = itemPath:match("([^/]+)$")\n'
     '\t\t\t\t\tif name and name:lower():sub(-5, -1) == ".anim" then\n'
     '\t\t\t\t\t\tlocal key = name:lower():gsub("%.anim$", ""):gsub("[^%w]", "")\n'
     '\t\t\t\t\t\tif keys[key] then\n'
     '\t\t\t\t\t\t\tlocal a = load(name, false)\n'
     '\t\t\t\t\t\t\tif a and a.track then return a end\n'
     '\t\t\t\t\t\tend\n'
     '\t\t\t\t\tend\n'
     '\t\t\t\tend\n'
     '\t\t\tend\n'
     '\t\tend\n'
     '\t\treturn nil\n'
     '\tend\n'
     '\tanimAttack = findBoxAnim("attack")\n'
     '\tanimBox.idle  = findBoxAnim("idle")\n'
     '\tanimBox.up    = findBoxAnim("up")\n'
     '\tanimBox.down  = findBoxAnim("down")\n'
     '\tanimBox.left  = findBoxAnim("left")\n'
     '\tanimBox.right = findBoxAnim("right")\n'
     '\n'
     '\tallAnims = {}\n'
     '\tfor _, a in ipairs({\n'
     '\t\tanimIdle, animRight, animLeft, animUp, animDown,\n'
     '\t\tanimReanim.right, animReanim.left, animReanim.up, animReanim.down,\n'
     '\t\tanimDodge, animDodge2,\n'
     '\t\tanimAttack, animBox.idle, animBox.up, animBox.down, animBox.left, animBox.right,\n'
     '\t}) do\n')

# 10. bot play notes loop: punch notes play attack.anim
swap("bot update attack",
     '\t\t\tif not (locked and (lockedAnim == animDodge or lockedAnim == animDodge2)) then\n'
     '\t\t\t\tlocal dir = NOTE_DIRS[n.col + 1]\n'
     '\t\t\t\tif dir then\n'
     '\t\t\t\t\tif locked then botRelease() end\n'
     '\t\t\t\t\tsetState(dir)\n'
     '\t\t\t\t\tif n.sustain > 0 then\n'
     '\t\t\t\t\t\tlocked = true\n'
     '\t\t\t\t\t\tlockedAnim = pressAnim\n'
     '\t\t\t\t\t\tif lockedAnim then lockedAnim.looped = true end\n'
     '\t\t\t\t\t\tbotHoldUntil = n.time + n.sustain\n'
     '\t\t\t\t\tend\n'
     '\t\t\t\tend\n'
     '\t\t\tend\n',
     '\t\t\tif not (locked and (lockedAnim == animDodge or lockedAnim == animDodge2)) then\n'
     '\t\t\t\tif animAttack and attackKind(n.kind) then\n'
     '\t\t\t\t\t-- box songs: punch notes play attack.anim once (looped while\n'
     '\t\t\t\t\t-- the note is held) instead of the direction pose\n'
     '\t\t\t\t\tif locked then botRelease() end\n'
     '\t\t\t\t\tforcePlay(animAttack, true)\n'
     '\t\t\t\t\tif n.sustain > 0 then\n'
     '\t\t\t\t\t\tlocked = true\n'
     '\t\t\t\t\t\tlockedAnim = animAttack\n'
     '\t\t\t\t\t\tanimAttack.looped = true\n'
     '\t\t\t\t\t\tbotHoldUntil = n.time + n.sustain\n'
     '\t\t\t\t\tend\n'
     '\t\t\t\telse\n'
     '\t\t\t\t\tlocal dir = NOTE_DIRS[n.col + 1]\n'
     '\t\t\t\t\tif dir then\n'
     '\t\t\t\t\t\tif locked then botRelease() end\n'
     '\t\t\t\t\t\tsetState(dir)\n'
     '\t\t\t\t\t\tif n.sustain > 0 then\n'
     '\t\t\t\t\t\t\tlocked = true\n'
     '\t\t\t\t\t\t\tlockedAnim = pressAnim\n'
     '\t\t\t\t\t\t\tif lockedAnim then lockedAnim.looped = true end\n'
     '\t\t\t\t\t\t\tbotHoldUntil = n.time + n.sustain\n'
     '\t\t\t\t\t\tend\n'
     '\t\t\t\t\tend\n'
     '\t\t\t\tend\n'
     '\t\t\tend\n')

# 11. destroy: drop the new anims
swap("destroy",
     '\tanimDodge = nil; animDodge2 = nil\n\tanimReanim = {}\n',
     '\tanimDodge = nil; animDodge2 = nil\n\tanimAttack = nil\n'
     '\tanimBox = { idle = nil, up = nil, down = nil, left = nil, right = nil }\n'
     '\tanimReanim = {}\n')

# 12. scrolling drop-down (replaces the old fixed-height list block)
i = src.find('\t-- drop-down list, built lazily so it sits above the other GUI bits\n')
j = src.find('\tsongBox.MouseButton1Click:Connect(openList)\n', i)
if i < 0 or j < 0:
    sys.exit("box anchor dropdown: block not found")
old_list = src[i:j]
if "listY = songBox.AbsolutePosition.Y - listH - 4" not in old_list:
    sys.exit("box anchor dropdown: old list block mismatch")
new_list = '''\t-- drop-down list, built lazily so it sits above the other GUI bits
\t-- ScrollingFrame: the height is capped on short screens (iPhone SE) and
\t-- the rest of the songs are reached by scrolling
\tlocal listFrame = nil
\tlocal LIST_ROW_H = 30
\tlocal LIST_MAX_ROWS = 6
\tlocal function closeList()
\t\tif listFrame then listFrame:Destroy(); listFrame = nil end
\tend
\tlocal function selectSong(i)
\t\tcloseList()
\t\tif i == currentSong then return end
\t\tcurrentSong = i
\t\tsongBox.Text = SONGS[i].label
\t\tif not botPlay then setState("idle") end
\t\tif botPlay then
\t\t\tlocal ok, notes, info = pcall(botStart)
\t\t\tif not ok then notes, info = nil, "chart error: " .. tostring(notes) end
\t\t\tif not notes then
\t\t\t\tbotPlay = false
\t\t\t\tbotRelease()
\t\t\t\tupdateBotBtn()
\t\t\t\tplayMusic(SONGS[i].file)
\t\t\t\tsetBotStatus("Bot Play off: " .. tostring(info), true)
\t\t\tend
\t\telse
\t\t\tplayMusic(SONGS[i].file)
\t\tend
\tend
\tlocal function openList()
\t\tif listFrame then closeList() return end
\t\tlocal contentH = LIST_ROW_H * #SONGS
\t\tlocal boxX, boxY = songBox.AbsolutePosition.X, songBox.AbsolutePosition.Y
\t\tlocal boxW, boxH = songBox.AbsoluteSize.X, songBox.AbsoluteSize.Y
\t\tlocal viewW = (guiRef and guiRef.AbsoluteSize.X) or 0
\t\tlocal viewH = (guiRef and guiRef.AbsoluteSize.Y) or 0
\t\tlocal listW = boxW
\t\tif viewW > 0 then
\t\t\tlistW = math.min(boxW, viewW - 8)
\t\t\tboxX = math.clamp(boxX, 4, math.max(4, viewW - listW - 4))
\t\tend
\t\tlocal maxH = math.min(contentH, LIST_ROW_H * LIST_MAX_ROWS)
\t\tlocal spaceAbove = boxY - 4
\t\tlocal spaceBelow = (viewH > 0 and (viewH - (boxY + boxH) - 4)) or 0
\t\tlocal openAbove = true
\t\tif viewH > 0 and spaceAbove < maxH and spaceBelow > spaceAbove then openAbove = false end
\t\tlocal avail = openAbove and spaceAbove or spaceBelow
\t\tif viewH > 0 and avail < maxH then
\t\t\tmaxH = math.max(LIST_ROW_H, math.min(maxH, avail))
\t\tend
\t\tlocal listY = openAbove and math.max(4, boxY - maxH - 4) or (boxY + boxH + 4)
\t\tif viewH > 0 then listY = math.clamp(listY, 4, math.max(4, viewH - maxH - 4)) end
\t\tlocal frame = Instance.new("ScrollingFrame")
\t\tframe.Name                  = "SongList"
\t\tframe.Size                  = UDim2.new(0, listW, 0, maxH)
\t\tframe.Position              = UDim2.new(0, boxX, 0, listY)
\t\tframe.BackgroundColor3      = Color3.fromRGB(25, 25, 25)
\t\tframe.BorderSizePixel       = 0
\t\tframe.ZIndex                = 20
\t\tframe.CanvasSize            = UDim2.new(0, 0, 0, contentH)
\t\tframe.CanvasPosition        = Vector2.new(0, 0)
\t\tframe.ScrollingDirection    = Enum.ScrollingDirection.Y
\t\tframe.ScrollingEnabled      = true
\t\tframe.ScrollBarThickness    = 4
\t\tframe.ScrollBarImageColor3  = Color3.fromRGB(150, 150, 150)
\t\tframe.ElasticBehavior       = Enum.ElasticBehavior.Never
\t\tlistFrame = frame
\t\tlistFrame.Parent            = sg

\t\tlocal lCorner = Instance.new("UICorner")
\t\tlCorner.CornerRadius = UDim.new(0, 4)
\t\tlCorner.Parent       = listFrame
\t\tlocal lStroke = Instance.new("UIStroke")
\t\tlStroke.Color        = Color3.new(1, 1, 1)
\t\tlStroke.Transparency = 0.6
\t\tlStroke.Thickness    = 1
\t\tlStroke.Parent       = listFrame
\t\tlocal lPad = Instance.new("UIPadding")
\t\tlPad.PaddingRight = UDim.new(0, 6)
\t\tlPad.Parent       = listFrame
\t\tlocal lLayout = Instance.new("UIListLayout")
\t\tlLayout.FillDirection = Enum.FillDirection.Vertical
\t\tlLayout.SortOrder     = Enum.SortOrder.LayoutOrder
\t\tlLayout.Parent        = listFrame

\t\tfor i, s in ipairs(SONGS) do
\t\t\tlocal row = Instance.new("TextButton")
\t\t\trow.Size                   = UDim2.new(1, 0, 0, LIST_ROW_H)
\t\t\trow.LayoutOrder            = i
\t\t\trow.BackgroundColor3       = (i == currentSong) and Color3.fromRGB(60, 60, 60) or Color3.fromRGB(25, 25, 25)
\t\t\trow.BorderSizePixel        = 0
\t\t\trow.Text                   = s.label
\t\t\trow.TextColor3             = Color3.new(1, 1, 1)
\t\t\trow.TextSize               = 13
\t\t\trow.Font                   = Enum.Font.Gotham
\t\t\trow.TextXAlignment         = Enum.TextXAlignment.Left
\t\t\trow.AutoButtonColor        = false
\t\t\trow.ZIndex                 = 21
\t\t\trow.Parent                 = listFrame
\t\t\tlocal rPad = Instance.new("UIPadding")
\t\t\trPad.PaddingLeft = UDim.new(0, 8)
\t\t\trPad.Parent      = row
\t\t\trow.MouseButton1Click:Connect(function() selectSong(i) end)
\t\tend

\t\t-- keep the selected song in view when the list opens
\t\tlocal visibleRows = math.max(1, math.floor(maxH / LIST_ROW_H))
\t\tif currentSong > visibleRows then
\t\t\tlistFrame.CanvasPosition = Vector2.new(0, (currentSong - 1) * LIST_ROW_H)
\t\tend
\tend
'''
src = src[:i] + new_list + src[j:]
changed.append("dropdown")

out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(src, encoding="utf-8")
print("patched", p, "->", out_path, len(src), "chars;", ", ".join(changed))
