import sys
from pathlib import Path

p = Path(sys.argv[1] if len(sys.argv) > 1 else "modules/silly_billy.lua")
out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else p
src = p.read_text(encoding="utf-8")

if "animBoxAttack" in src:
    print("box attack patch already applied")
    if out_path != p:
        out_path.write_text(src, encoding="utf-8")
    sys.exit(0)

changed = []


def swap(name, old, new):
    global src
    n = src.count(old)
    if n != 1:
        sys.exit("boxattack anchor %s: expected 1 occurrence, found %d" % (name, n))
    src = src.replace(old, new, 1)
    changed.append(name)


# 1. ASSETS: box attack anim name
swap("assets", """	attack = "attack.anim", -- Bot Play attack anim (box songs' punch notes)
	box = {
""", """	attack = "attack.anim", -- Bot Play attack anim (punch notes)
	boxattack = "box attack.anim", -- Bot Play attack anim while a box song is on
	box = {
""")

# 2. loose name keys + candidate files
swap("keys", """local BOX_ANIM_KEYS = {
	attack = { attack = true, boyattack = true },
""", """local BOX_ANIM_KEYS = {
	attack = { attack = true, boyattack = true },
	boxattack = { boxattack = true },
""")

swap("files", """local BOX_ANIM_FILES = {
	attack = { ASSETS.attack, "boy attack.anim" },
""", """local BOX_ANIM_FILES = {
	attack = { ASSETS.attack, "boy attack.anim" },
	boxattack = { ASSETS.boxattack, "boy box attack.anim" },
""")

# 3. locals
swap("locals", """local animAttack = nil
local animBox = { idle = nil, up = nil, down = nil, left = nil, right = nil }
""", """local animAttack = nil
local animBoxAttack = nil
local animBox = { idle = nil, up = nil, down = nil, left = nil, right = nil }
""")

# 4. m.Init: load box attack
swap("init load", """	animAttack = findBoxAnim("attack")
	animBox.idle  = findBoxAnim("idle")
""", """	animAttack = findBoxAnim("attack")
	animBoxAttack = findBoxAnim("boxattack")
	animBox.idle  = findBoxAnim("idle")
""")

swap("allAnims", """		animAttack, animBox.idle, animBox.up, animBox.down, animBox.left, animBox.right,
""", """		animAttack, animBox.idle, animBox.up, animBox.down, animBox.left, animBox.right, animBoxAttack,
""")

# 5. bot update: box songs use box attack.anim, other songs attack.anim
swap("bot update", """				if animAttack and attackKind(n.kind) then
					-- box songs: punch notes play attack.anim once (looped while
					-- the note is held) instead of the direction pose
					if locked then botRelease() end
					forcePlay(animAttack, true)
					if n.sustain > 0 then
						locked = true
						lockedAnim = animAttack
						animAttack.looped = true
						botHoldUntil = n.time + n.sustain
					end
""", """				local atkAnim = animAttack
				if animBoxAttack and boxSongActive() then atkAnim = animBoxAttack end
				if atkAnim and attackKind(n.kind) then
					-- punch notes play attack.anim once (box attack.anim while a
					-- box song is on), looped while the note is held, instead
					-- of the direction pose
					if locked then botRelease() end
					forcePlay(atkAnim, true)
					if n.sustain > 0 then
						locked = true
						lockedAnim = atkAnim
						atkAnim.looped = true
						botHoldUntil = n.time + n.sustain
					end
""")

# 6. destroy: drop box attack too
swap("destroy", """	animAttack = nil
	animBox = { idle = nil, up = nil, down = nil, left = nil, right = nil }
""", """	animAttack = nil
	animBox = { idle = nil, up = nil, down = nil, left = nil, right = nil }
	animBoxAttack = nil
""")

out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(src, encoding="utf-8")
print("patched box attack", p, "->", out_path, len(src), "chars;", ", ".join(changed))
