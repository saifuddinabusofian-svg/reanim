import sys
from pathlib import Path

p = Path(sys.argv[1] if len(sys.argv) > 1 else "modules/silly_billy.lua")
out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else p
src = p.read_text(encoding="utf-8")

if "SBBoxIdle" in src:
    print("box idle patch already applied")
    if out_path != p:
        out_path.write_text(src, encoding="utf-8")
    sys.exit(0)

changed = []


def swap(name, old, new):
    global src
    n = src.count(old)
    if n != 1:
        sys.exit("boxidle anchor %s: expected 1 occurrence, found %d" % (name, n))
    src = src.replace(old, new, 1)
    changed.append(name)


# 1. idle state: loop the idle anim and restart it from frame 0
swap("idle state",
     '\t\tstate = "idle"\n'
     '\t\tlocal idleAnim = animIdle\n'
     '\t\tif boxSongActive() and animBox.idle then idleAnim = animBox.idle end\n'
     '\t\tsetOnly(idleAnim, false)\n',
     '\t\tstate = "idle"\n'
     '\t\t-- >>> SBBoxIdle >>>\n'
     '\t\t-- idle anims have to loop and restart from their first frame: idle box\n'
     '\t\t-- loads as a one-shot (looped = false), so with the load-time clock\n'
     '\t\t-- saved in m.Init Animator:Step saw t past the last keyframe and\n'
     '\t\t-- froze on the final pose instead of playing the idle\n'
     '\t\tlocal idleAnim = animIdle\n'
     '\t\tif boxSongActive() and animBox.idle then idleAnim = animBox.idle end\n'
     '\t\tif idleAnim then\n'
     '\t\t\tidleAnim.looped = true\n'
     '\t\t\tstartFresh(idleAnim)\n'
     '\t\tend\n'
     '\t\tsetOnly(idleAnim, false)\n'
     '\t\t-- <<< SBBoxIdle <<<\n')

# 2. idle box loads looped
swap("init idle looped",
     '\tanimBox.idle  = findBoxAnim("idle")\n',
     '\tanimBox.idle  = findBoxAnim("idle")\n'
     '\tif animBox.idle then animBox.idle.looped = true end\n')

# 3. Bot Play song switch: refresh the idle pose for the new song right away
swap("botstart idle",
     '\tbotRelease()\n\tbotBlocks = nil\n\tbotBlockIndex = 1\n\tlocal song = SONGS[currentSong]\n',
     '\tbotRelease()\n\tsetState("idle")\n\tbotBlocks = nil\n\tbotBlockIndex = 1\n\tlocal song = SONGS[currentSong]\n')

out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(src, encoding="utf-8")
print("patched", p, "->", out_path, len(src), "chars;", ", ".join(changed))
