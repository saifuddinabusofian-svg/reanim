import sys
from pathlib import Path

p = Path(sys.argv[1] if len(sys.argv) > 1 else "modules/silly_billy.lua")
out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else p
src = p.read_text(encoding="utf-8")

if ">>> SBFreeWalk >>>" in src:
    print("free walk patch already applied")
    if out_path != p:
        out_path.write_text(src, encoding="utf-8")
    sys.exit(0)

changed = []


def swap(name, old, new):
    global src
    n = src.count(old)
    if n != 1:
        sys.exit("freewalk anchor %s: expected 1 occurrence, found %d" % (name, n))
    src = src.replace(old, new, 1)
    changed.append(name)


# 1. loose match names for walk / idle / idle alt
swap("box anim keys freewalk",
     '\tcrouchwalk = { crouchwalk = true, walkcrouch = true, crouchwalking = true,\n'
     '\t\tboycrouchwalk = true, bfcrouchwalk = true, reanimatedcrouchwalk = true },\n'
     '}\n',
     '\tcrouchwalk = { crouchwalk = true, walkcrouch = true, crouchwalking = true,\n'
     '\t\tboycrouchwalk = true, bfcrouchwalk = true, reanimatedcrouchwalk = true },\n'
     '\tfreewalk = { walk = true, walking = true, boywalk = true, bfwalk = true,\n'
     '\t\tboywalking = true, bfwalking = true, boyfriendwalk = true, reanimatedwalk = true },\n'
     '\tfreeidle = { idle = true },\n'
     '\tfreeidlealt = { idlealt = true, altidle = true, boyidlealt = true, bfidlealt = true,\n'
     '\t\tboyaltidle = true, bfaltidle = true },\n'
     '}\n')

swap("box anim files freewalk",
     '\tcrouchwalk = { ASSETS.crouchwalk, "boy crouch walk.anim", "bf crouch walk.anim", "walk crouch.anim" },\n'
     '}\n',
     '\tcrouchwalk = { ASSETS.crouchwalk, "boy crouch walk.anim", "bf crouch walk.anim", "walk crouch.anim" },\n'
     '\tfreewalk = { "walk.anim", "boy walk.anim", "bf walk.anim", "walking.anim" },\n'
     '\tfreeidle = { "idle.anim" },\n'
     '\tfreeidlealt = { "idle alt.anim", "idle-alt.anim", "idle_alt.anim", "alt idle.anim",\n'
     '\t\t"boy idle alt.anim", "bf idle alt.anim" },\n'
     '}\n')

# 2. free walk block, right after the crouch block (runMode / crouchMode / runMoving exist)
freewalk_block = (
    '-- >>> SBFreeWalk >>>\n'
    '-- "Allow walking" (free walk): while the switch is on and Bot Play / Run /\n'
    '-- Crouch are not driving, the FNF moveset anims stop and the free-walk set\n'
    '-- plays instead: walk.anim loops while the humanoid is moving, idle.anim\n'
    '-- loops while standing still, and idle alt.anim is the alternate idle\n'
    '-- (50% roll when the idle starts). Files are optional, matched loosely in\n'
    '-- UhhhhhhReanim/Content/Anims/; a missing one only falls back.\n'
    'local FREE_IDLE_ALT_CHANCE = 0.5\n'
    'local animFreeWalk = nil\n'
    'local animFreeIdle = nil\n'
    'local animFreeIdleAlt = nil\n'
    'local freeState = "none" -- none | walk | idle | idlealt\n'
    'local freeAnim = nil\n'
    '\n'
    'local function updateFreeWalkAnim(figure)\n'
    '\tif botPlay or locked then return end\n'
    '\tif not cfg.allowWalk or crouchMode or runMode then\n'
    '\t\tif freeState ~= "none" then\n'
    '\t\t\tfreeState = "none"\n'
    '\t\t\tfreeAnim = nil\n'
    '\t\t\tif state == "idle" then setState("idle") end\n'
    '\t\tend\n'
    '\t\treturn\n'
    '\tend\n'
    '\tlocal moving = runMoving(figure)\n'
    '\tlocal wantState, wantAnim = nil, nil\n'
    '\tif moving then\n'
    '\t\tif animFreeWalk then\n'
    '\t\t\twantState, wantAnim = "walk", animFreeWalk\n'
    '\t\telseif animFreeIdle then\n'
    '\t\t\twantState, wantAnim = "idle", animFreeIdle\n'
    '\t\telseif animFreeIdleAlt then\n'
    '\t\t\twantState, wantAnim = "idlealt", animFreeIdleAlt\n'
    '\t\tend\n'
    '\telseif freeState == "idle" and animFreeIdle then\n'
    '\t\twantState, wantAnim = "idle", animFreeIdle\n'
    '\telseif freeState == "idlealt" and animFreeIdleAlt then\n'
    '\t\twantState, wantAnim = "idlealt", animFreeIdleAlt\n'
    '\telseif animFreeIdleAlt and (not animFreeIdle or math.random() < FREE_IDLE_ALT_CHANCE) then\n'
    '\t\twantState, wantAnim = "idlealt", animFreeIdleAlt\n'
    '\telseif animFreeIdle then\n'
    '\t\twantState, wantAnim = "idle", animFreeIdle\n'
    '\telseif animFreeIdleAlt then\n'
    '\t\twantState, wantAnim = "idlealt", animFreeIdleAlt\n'
    '\tend\n'
    '\tif not wantAnim then\n'
    '\t\tif freeState ~= "none" then\n'
    '\t\t\tfreeState = "none"\n'
    '\t\t\tfreeAnim = nil\n'
    '\t\t\tsetState("idle")\n'
    '\t\tend\n'
    '\t\treturn\n'
    '\tend\n'
    '\tif freeAnim ~= wantAnim or freeState ~= wantState then\n'
    '\t\tfreeState = wantState\n'
    '\t\tfreeAnim = wantAnim\n'
    '\t\twantAnim.looped = true\n'
    '\t\tstartFresh(wantAnim)\n'
    '\tend\n'
    '\tsetOnly(wantAnim, false)\n'
    'end\n'
    '-- <<< SBFreeWalk <<<\n'
    '\n'
)

swap("free walk block",
     'syncCrouchUI = function() updateCrouchBtn() end\n'
     '-- <<< SBCrouch <<<\n'
     '\n'
     '-- ── CHART (FNF .json) ────────────────────────────────────\n',
     'syncCrouchUI = function() updateCrouchBtn() end\n'
     '-- <<< SBCrouch <<<\n'
     '\n'
     + freewalk_block +
     '-- ── CHART (FNF .json) ────────────────────────────────────\n')

# 3. m.Init: load the free walk set
swap("init load freewalk",
     '\tanimCrouch = findBoxAnim("crouch")\n'
     '\tanimCrouchIdle = findBoxAnim("crouchidle")\n'
     '\tanimCrouchWalk = findBoxAnim("crouchwalk")\n'
     '\tif animCrouch then animCrouch.looped = true end\n'
     '\tif animCrouchIdle then animCrouchIdle.looped = true end\n'
     '\tif animCrouchWalk then animCrouchWalk.looped = true end\n',
     '\tanimCrouch = findBoxAnim("crouch")\n'
     '\tanimCrouchIdle = findBoxAnim("crouchidle")\n'
     '\tanimCrouchWalk = findBoxAnim("crouchwalk")\n'
     '\tif animCrouch then animCrouch.looped = true end\n'
     '\tif animCrouchIdle then animCrouchIdle.looped = true end\n'
     '\tif animCrouchWalk then animCrouchWalk.looped = true end\n'
     '\tanimFreeWalk = findBoxAnim("freewalk")\n'
     '\tanimFreeIdle = findBoxAnim("freeidle")\n'
     '\tanimFreeIdleAlt = findBoxAnim("freeidlealt")\n'
     '\tif animFreeWalk then animFreeWalk.looped = true end\n'
     '\tif animFreeIdle then animFreeIdle.looped = true end\n'
     '\tif animFreeIdleAlt then animFreeIdleAlt.looped = true end\n'
     '\tif cfg.allowWalk and not (animFreeWalk or animFreeIdle or animFreeIdleAlt) then\n'
     '\t\twarn("[SillyBilly] Allow walking is on but no free walk anims found (walk.anim / idle.anim / idle alt.anim)")\n'
     '\tend\n')

swap("allAnims freewalk",
     '\t\tanimCrouch, animCrouchIdle, animCrouchWalk,\n'
     '\t\tanimAttack, animBox.idle, animBox.up, animBox.down, animBox.left, animBox.right, animBoxAttack,\n',
     '\t\tanimCrouch, animCrouchIdle, animCrouchWalk,\n'
     '\t\tanimFreeWalk, animFreeIdle, animFreeIdleAlt,\n'
     '\t\tanimAttack, animBox.idle, animBox.up, animBox.down, animBox.left, animBox.right, animBoxAttack,\n')

swap("init reset freewalk",
     '\trunMode = false; runBtn = nil\n'
     '\tcrouchMode = false; crouchBtn = nil; crouchEnterUntil = 0\n'
     '\n'
     '\tplayMusic(SONGS[currentSong].file)\n',
     '\trunMode = false; runBtn = nil\n'
     '\tcrouchMode = false; crouchBtn = nil; crouchEnterUntil = 0\n'
     '\tfreeState = "none"; freeAnim = nil\n'
     '\n'
     '\tplayMusic(SONGS[currentSong].file)\n')

# 4. m.Update: drive the free walk set
swap("update call freewalk",
     '\tupdateCrouchAnim(figure)\n'
     '\tupdateRunAnim(figure)\n',
     '\tupdateCrouchAnim(figure)\n'
     '\tupdateRunAnim(figure)\n'
     '\tupdateFreeWalkAnim(figure)\n')

# 5. direction buttons/keys: with Allow walking on they only walk, no FNF pose
swap("input gating",
     '\tlocal btnDefs = {\n'
     '\t\t{ label = "Right", dir = "right", key = Enum.KeyCode.D, fn = function() if not botPlay then setState("right") end end },\n'
     '\t\t{ label = "Down",  dir = "down",  key = Enum.KeyCode.S, fn = function() if not botPlay then setState("down")  end end },\n'
     '\t\t{ label = "Up",    dir = "up",    key = Enum.KeyCode.W, fn = function() if not botPlay then setState("up")    end end },\n'
     '\t\t{ label = "Left",  dir = "left",  key = Enum.KeyCode.A, fn = function() if not botPlay then setState("left")  end end },\n'
     '\t}\n',
     '\tlocal btnDefs = {\n'
     '\t\t{ label = "Right", dir = "right", key = Enum.KeyCode.D, fn = function() if not botPlay and not cfg.allowWalk then setState("right") end end },\n'
     '\t\t{ label = "Down",  dir = "down",  key = Enum.KeyCode.S, fn = function() if not botPlay and not cfg.allowWalk then setState("down")  end end },\n'
     '\t\t{ label = "Up",    dir = "up",    key = Enum.KeyCode.W, fn = function() if not botPlay and not cfg.allowWalk then setState("up")    end end },\n'
     '\t\t{ label = "Left",  dir = "left",  key = Enum.KeyCode.A, fn = function() if not botPlay and not cfg.allowWalk then setState("left")  end end },\n'
     '\t}\n')

# 6. m.Destroy: reset the free walk state + anims
swap("destroy freewalk anims",
     '\tanimCrouch = nil; animCrouchIdle = nil; animCrouchWalk = nil\n',
     '\tanimCrouch = nil; animCrouchIdle = nil; animCrouchWalk = nil\n'
     '\tanimFreeWalk = nil; animFreeIdle = nil; animFreeIdleAlt = nil\n')

swap("destroy freewalk state",
     '\trunMode = false; runBtn = nil\n'
     '\tcrouchMode = false; crouchBtn = nil; crouchEnterUntil = 0\n'
     '\tbotDodges = nil; botDodgeIndex = 1\n',
     '\trunMode = false; runBtn = nil\n'
     '\tcrouchMode = false; crouchBtn = nil; crouchEnterUntil = 0\n'
     '\tfreeState = "none"; freeAnim = nil\n'
     '\tbotDodges = nil; botDodgeIndex = 1\n')

out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(src, encoding="utf-8")
print("patched free walk", p, "->", out_path, len(src), "chars;", ", ".join(changed))
