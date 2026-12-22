import sys
from pathlib import Path

p = Path(sys.argv[1] if len(sys.argv) > 1 else "modules/silly_billy.lua")
out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else p
src = p.read_text(encoding="utf-8")

if ">>> SBWalk >>>" in src:
    print("allow walking patch already applied")
    if out_path != p:
        out_path.write_text(src, encoding="utf-8")
    sys.exit(0)

changed = []


def swap(name, old, new):
    global src
    n = src.count(old)
    if n != 1:
        sys.exit("allowwalk anchor %s: expected 1 occurrence, found %d" % (name, n))
    src = src.replace(old, new, 1)
    changed.append(name)


# 1. settings + lock helper before m.Config
swap("cfg + helper",
     'm.Config = function(parent)\n'
     '\tUtil_CreateText(parent, "bf from Fnf", 20, Enum.TextXAlignment.Center)\n',
     '-- >>> SBWalk >>>\n'
     '-- settings (saved): "Allow walking" keeps the humanoid\'s normal movement\n'
     '-- while the moveset is active (same switch as the Boyfriend module)\n'
     'local cfg = { allowWalk = false }\n'
     '\n'
     'local function applyWalkLock(figure)\n'
     '\tfigure = figure or _G._SBFigure\n'
     '\tlocal h = figure and figure:FindFirstChildOfClass("Humanoid")\n'
     '\tif not h then return end\n'
     '\tif cfg.allowWalk then\n'
     '\t\th.WalkSpeed = 16\n'
     '\t\th.JumpPower = 50\n'
     '\t\th.AutoRotate = true\n'
     '\telse\n'
     '\t\th.WalkSpeed = 0\n'
     '\t\th.JumpPower = 0\n'
     '\t\th.AutoRotate = false\n'
     '\tend\n'
     'end\n'
     '-- <<< SBWalk <<<\n'
     '\n'
     'm.Config = function(parent)\n'
     '\tUtil_CreateText(parent, "bf from Fnf", 20, Enum.TextXAlignment.Center)\n')

# 2. Allow walking switch in the config page + save/load
swap("config switch",
     '\t14, Enum.TextXAlignment.Left)\n'
     'end\n'
     'm.SaveConfig = function() return {} end\n'
     'm.LoadConfig  = function() end\n',
     '\t14, Enum.TextXAlignment.Left)\n'
     '\tlocal sw = Util_CreateSwitch(parent, "Allow walking", cfg.allowWalk)\n'
     '\tif sw and sw.Changed then\n'
     '\t\tsw.Changed:Connect(function(v)\n'
     '\t\t\tcfg.allowWalk = v\n'
     '\t\t\tapplyWalkLock()\n'
     '\t\tend)\n'
     '\tend\n'
     'end\n'
     'm.SaveConfig = function() return { allowWalk = cfg.allowWalk } end\n'
     'm.LoadConfig  = function(save)\n'
     '\tif type(save) == "table" and type(save.allowWalk) == "boolean" then cfg.allowWalk = save.allowWalk end\n'
     'end\n')

# 3. Init: lock through the helper (respects the saved switch)
swap("init lock",
     '\tlocal h = figure:FindFirstChildOfClass("Humanoid")\n'
     '\tif h then h.WalkSpeed = 0; h.JumpPower = 0; h.AutoRotate = false end\n',
     '\tlocal h = figure:FindFirstChildOfClass("Humanoid")\n'
     '\tif h then applyWalkLock(figure) end\n')

# 4. Update: only zero the speeds while walking is not allowed
swap("update lock",
     '\tlocal h = figure:FindFirstChildOfClass("Humanoid")\n'
     '\tif h then\n'
     '\t\tif h.WalkSpeed ~= 0 then h.WalkSpeed = 0 end\n'
     '\t\tif h.JumpPower  ~= 0 then h.JumpPower  = 0 end\n'
     '\tend\n',
     '\tif not cfg.allowWalk then\n'
     '\t\tlocal h = figure:FindFirstChildOfClass("Humanoid")\n'
     '\t\tif h then\n'
     '\t\t\tif h.WalkSpeed ~= 0 then h.WalkSpeed = 0 end\n'
     '\t\t\tif h.JumpPower  ~= 0 then h.JumpPower  = 0 end\n'
     '\t\tend\n'
     '\tend\n')

out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(src, encoding="utf-8")
print("patched allow walking", p, "->", out_path, len(src), "chars;", ", ".join(changed))
