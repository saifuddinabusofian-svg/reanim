import sys
from pathlib import Path

p = Path(sys.argv[1] if len(sys.argv) > 1 else "modules/silly_billy.lua")
out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else p
src = p.read_text(encoding="utf-8")

if ">>> SBRun >>>" in src:
    print("run patch already applied")
    if out_path != p:
        out_path.write_text(src, encoding="utf-8")
    sys.exit(0)

changed = []


def swap(name, old, new):
    global src
    n = src.count(old)
    if n != 1:
        sys.exit("run anchor %s: expected 1 occurrence, found %d" % (name, n))
    src = src.replace(old, new, 1)
    changed.append(name)


# 1. optional run animation asset + loose match names
swap("asset run",
     '\tdodge2 = "dodge_2.anim", -- Bot Play second dodge anim (50% pick)\n',
     '\tdodge2 = "dodge_2.anim", -- Bot Play second dodge anim (50% pick)\n'
     '\trun    = "run.anim", -- free run animation (Run button)\n')

swap("box anim keys run",
     '\tright  = { boxright = true },\n}\n',
     '\tright  = { boxright = true },\n'
     '\trun    = { run = true, running = true, boyrun = true, boyrunning = true,\n'
     '\t\tbfrun = true, boyfriendrun = true, boyfriendrunning = true, reanimatedrun = true },\n'
     '}\n')

swap("box anim files run",
     '\tright  = { ASSETS.box.right },\n}\n',
     '\tright  = { ASSETS.box.right },\n'
     '\trun    = { ASSETS.run, "boy run.anim", "bf run.anim", "boyfriend run.anim", "reanimated run.anim" },\n'
     '}\n')

# 2. Run state + helpers (after releaseDir, so all animation locals exist)
run_block = (
    '-- >>> SBRun >>>\n'
    '-- "Run" button (on-screen toggle): free run at RUN_SPEED with the run anim\n'
    '-- looped while the humanoid is moving; off falls back to Allow walking (16)\n'
    '-- or the normal lock (0). The run anim is optional and matched loosely.\n'
    'local RUN_SPEED = 29\n'
    'local runMode = false\n'
    'local runBtn = nil\n'
    'local animRun = nil\n'
    '\n'
    'local function runMoving(figure)\n'
    '\tlocal h = figure and figure:FindFirstChildOfClass("Humanoid")\n'
    '\tif not h then return false end\n'
    '\tlocal md = h.MoveDirection\n'
    '\treturn md ~= nil and md.Magnitude ~= nil and md.Magnitude > 0.05\n'
    'end\n'
    '\n'
    'local function applyRunSpeed(figure)\n'
    '\tfigure = figure or _G._SBFigure\n'
    '\tlocal h = figure and figure:FindFirstChildOfClass("Humanoid")\n'
    '\tif not h then return end\n'
    '\tif runMode then\n'
    '\t\th.WalkSpeed = RUN_SPEED\n'
    '\t\th.JumpPower = 50\n'
    '\t\th.AutoRotate = true\n'
    '\telseif cfg.allowWalk then\n'
    '\t\th.WalkSpeed = 16\n'
    '\t\th.JumpPower = 50\n'
    '\t\th.AutoRotate = true\n'
    '\telse\n'
    '\t\th.WalkSpeed = 0\n'
    '\t\th.JumpPower = 0\n'
    '\t\th.AutoRotate = false\n'
    '\tend\n'
    'end\n'
    '\n'
    'local function updateRunBtn()\n'
    '\tif not runBtn then return end\n'
    '\tif runMode then\n'
    '\t\trunBtn.Text                   = "Run: ON"\n'
    '\t\trunBtn.BackgroundColor3       = Color3.fromRGB(30, 110, 50)\n'
    '\t\trunBtn.BackgroundTransparency = 0.35\n'
    '\telse\n'
    '\t\trunBtn.Text                   = "Run: OFF"\n'
    '\t\trunBtn.BackgroundColor3       = Color3.fromRGB(20, 20, 20)\n'
    '\t\trunBtn.BackgroundTransparency = 0.7\n'
    '\tend\n'
    'end\n'
    '\n'
    'local function setRunMode(on)\n'
    '\trunMode = on and true or false\n'
    '\tapplyRunSpeed()\n'
    '\tif not runMode and state == "run" then setState("idle") end\n'
    '\tupdateRunBtn()\n'
    'end\n'
    '\n'
    'local function updateRunAnim(figure)\n'
    '\tif botPlay or locked or not animRun then return end\n'
    '\tif state ~= "idle" and state ~= "run" then return end\n'
    '\tif runMode and runMoving(figure) then\n'
    '\t\tif state ~= "run" then\n'
    '\t\t\tstate = "run"\n'
    '\t\t\tanimRun.looped = true\n'
    '\t\t\tstartFresh(animRun)\n'
    '\t\t\tsetOnly(animRun, false)\n'
    '\t\tend\n'
    '\telseif state == "run" then\n'
    '\t\tsetState("idle")\n'
    '\tend\n'
    'end\n'
    '-- <<< SBRun <<<\n'
    '\n'
)

swap("run block",
     '\t\tsetState("idle")\n'
     '\tend\n'
     'end\n'
     '\n'
     '-- ── CHART (FNF .json) ────────────────────────────────────\n',
     '\t\tsetState("idle")\n'
     '\tend\n'
     'end\n'
     '\n'
     + run_block +
     '-- ── CHART (FNF .json) ────────────────────────────────────\n')

# 3. m.Init: load run anim, reset run state, add to allAnims
swap("load run anim",
     '\tanimBox.right = findBoxAnim("right")\n',
     '\tanimBox.right = findBoxAnim("right")\n'
     '\tanimRun = findBoxAnim("run")\n'
     '\tif animRun then animRun.looped = true end\n')

swap("allAnims run",
     '\t\tanimDodge, animDodge2,\n'
     '\t\tanimAttack, animBox.idle, animBox.up, animBox.down, animBox.left, animBox.right, animBoxAttack,\n',
     '\t\tanimDodge, animDodge2, animRun,\n'
     '\t\tanimAttack, animBox.idle, animBox.up, animBox.down, animBox.left, animBox.right, animBoxAttack,\n')

swap("reset run state",
     '\tbotBlocks = nil; botBlockIndex = 1\n'
     '\n'
     '\tplayMusic(SONGS[currentSong].file)\n',
     '\tbotBlocks = nil; botBlockIndex = 1\n'
     '\trunMode = false; runBtn = nil\n'
     '\n'
     '\tplayMusic(SONGS[currentSong].file)\n')

# 4. GUI: Run button above Bot Play
run_ui = (
    '\t-- ── RUN toggle (free run at 29 + run anim) ───────────────────────────\n'
    '\tlocal RUN_W = 110\n'
    '\tlocal RUN_H = 30\n'
    '\tlocal runButton = Instance.new("TextButton")\n'
    '\trunButton.Size                   = UDim2.new(0, RUN_W, 0, RUN_H)\n'
    '\trunButton.Position               = UDim2.new(0.5, -MUSIC_W/2, 1, -(BTN_H + MUSIC_H + 26 + BOT_H + 8 + BOT_H + 8))\n'
    '\trunButton.BackgroundColor3       = Color3.fromRGB(20, 20, 20)\n'
    '\trunButton.BackgroundTransparency = 0.7\n'
    '\trunButton.BorderSizePixel        = 0\n'
    '\trunButton.Text                   = "Run: OFF"\n'
    '\trunButton.TextColor3             = Color3.new(1, 1, 1)\n'
    '\trunButton.TextSize               = 13\n'
    '\trunButton.Font                   = Enum.Font.GothamBold\n'
    '\trunButton.TextStrokeTransparency = 0.5\n'
    '\trunButton.AutoButtonColor        = false\n'
    '\trunButton.Parent                 = sg\n'
    '\n'
    '\tlocal runStroke = Instance.new("UIStroke")\n'
    '\trunStroke.Color        = Color3.new(1, 1, 1)\n'
    '\trunStroke.Transparency = 0.6\n'
    '\trunStroke.Thickness    = 1\n'
    '\trunStroke.Parent       = runButton\n'
    '\n'
    '\tlocal runCorner = Instance.new("UICorner")\n'
    '\trunCorner.CornerRadius = UDim.new(0, 6)\n'
    '\trunCorner.Parent       = runButton\n'
    '\n'
    '\trunBtn = runButton\n'
    '\tupdateRunBtn()\n'
    '\n'
    '\trunButton.InputBegan:Connect(function(input)\n'
    '\t\tlocal t = input.UserInputType\n'
    '\t\tif t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then\n'
    '\t\t\trunButton.BackgroundTransparency = 0.4\n'
    '\t\t\tsetRunMode(not runMode)\n'
    '\t\tend\n'
    '\tend)\n'
    '\trunButton.InputEnded:Connect(function(input)\n'
    '\t\tlocal t = input.UserInputType\n'
    '\t\tif t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then\n'
    '\t\t\tupdateRunBtn()\n'
    '\t\tend\n'
    '\tend)\n'
    '\n'
)

swap("run button gui",
     '\tbotButton.InputEnded:Connect(function(input)\n'
     '\t\tlocal t = input.UserInputType\n'
     '\t\tif t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then\n'
     '\t\t\tupdateBotBtn()\n'
     '\t\tend\n'
     '\tend)\n'
     '\n'
     '\t-- drop-down list',
     '\tbotButton.InputEnded:Connect(function(input)\n'
     '\t\tlocal t = input.UserInputType\n'
     '\t\tif t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then\n'
     '\t\t\tupdateBotBtn()\n'
     '\t\tend\n'
     '\tend)\n'
     '\n'
     + run_ui +
     '\t-- drop-down list')

# 5. m.Update: enforce run speed after lock guard; update run anim before stepping
swap("update run speed",
     '\tif botStatusClearAt > 0 and os.clock() >= botStatusClearAt then\n'
     '\t\tbotStatusClearAt = 0\n'
     '\t\tsetBotStatus("", false)\n'
     '\tend\n',
     '\tif botStatusClearAt > 0 and os.clock() >= botStatusClearAt then\n'
     '\t\tbotStatusClearAt = 0\n'
     '\t\tsetBotStatus("", false)\n'
     '\tend\n'
     '\n'
     '\tif runMode or cfg.allowWalk then applyRunSpeed(figure) end\n')

swap("update run anim",
     '\t-- bot play: run the current song\'s chart off the music clock\n',
     '\tupdateRunAnim(figure)\n'
     '\n'
     '\t-- bot play: run the current song\'s chart off the music clock\n')

# 6. m.Destroy resets
swap("destroy run btn",
     '\tbotBtn = nil; botStatusLabel = nil; botStatusClearAt = 0\n',
     '\tbotBtn = nil; botStatusLabel = nil; botStatusClearAt = 0\n'
     '\trunMode = false; runBtn = nil\n')

swap("destroy animRun",
     '\tanimDodge = nil; animDodge2 = nil\n',
     '\tanimDodge = nil; animDodge2 = nil; animRun = nil\n')

out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(src, encoding="utf-8")
print("patched run button + run anim", p, "->", out_path, len(src), "chars;", ", ".join(changed))
