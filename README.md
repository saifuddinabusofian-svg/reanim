# reanim

Uhhhhhh `reanim.lua` with `.json` animation support and built-in FNF chart reading (fork of STEVE-916-create/Uhhhhhh; original author header kept in the file).

```lua
loadstring(game:HttpGet("https://raw.githubusercontent.com/saifuddinabusofian-svg/reanim/main/source/reanim.lua"))()
```

## Built-in FNF chart support (`AnimLib.Chart`)

- `AnimLib.Chart.Parse(text, difficulty)` / `AnimLib.Chart.FromFile(path, difficulty)` / `AnimLib.Chart.FromTable(data, difficulty)` -> `chart` (`chart.notes` = sorted list of `{time, col, sustain, kind}` for the player notes; `chart.events` = event names/times/values (`{time, name, value}`); `chart.marks` = opponent-side typed notes `{time, col, kind}`; `chart.opps` = every opponent-side note `{time, col, kind}`, with or without a kind).
- Flat Psych charts: `notes.normal` / `notes.hard` / ... arrays of `{t, d, l, k}` where `d` 0-3 is the player side and 4-7 the opponent side. Legacy section charts (`song.notes[].sectionNotes` with `mustHitSection`) are also read.
- `AnimLib.Chart.Find(name, difficulty)` looks in `UhhhhhhReanim/Content/Anims/`, `.../Unknown/`, `.../Content/` (case-insensitive, normalized name match).
- `.json` entries in a moveset's `m.Assets` download from this repo's `content/` folder into `UhhhhhhReanim/Content/Anims/`, and a missing `.json` no longer blocks `AssetEnsure`.

## Songs

The silly_billy songs download from this repo's `content/` folder into `UhhhhhhReanim/Content/Sounds/` too. `UhhhhhhChartMedia` in `source/reanim.lua` maps the moveset's file names to the files in `content/`:

- `huggy music.mp3` -> `huggy music.mp3`
- `mathismath.mp3` -> `mathismath.mp3`
- `Im-ballin-bro.mp3` -> `Im-ballin-bro.mp3`
- `Im-boxing-match-man.mp3` -> `Im-boxing-match-man.mp3`
- `obliterated.mp3` -> `obliterated.mp3`
- `ruckus.mp3` -> `ruckus.mp3`
- `sporting.mp3` -> `sporting.mp3`
- `target-practice.mp3` -> `target-practice.mp3`
- `glitcher.mp3` -> `glitcher.mp3`
- `sporting reanim.mp3` -> `sporting reanim.mp3`

All twelve mp3s sit in `content/` and get pulled automatically; any mp3 already in `UhhhhhhReanim/Content/Sounds/` with the local name is used as-is.

## Bot Play dodge

`modules/silly_billy.lua` fires a dodge anim in Bot Play at each dodge time from the chart: a note/event whose kind contains `dodge`, or an opponent-side typed note (`d` 4-7 with kind `left`/`right` - that is how `im-ballin-bro.json` marks its dodge cues: 79 marks, 77 unique times, 23.38 s to 26.79 s). `AnimLib.Chart` keeps those in `chart.marks`; plain `normal` opponent kinds are ignored. `sporting-hard-reanim.json` marks its dodge mechanic with `dodge note` kinds on both sides (106 player notes + 106 opponent marks = 212 unique dodge times, 38.4 s to 140.7 s); `glitcher-hard.json` has none (its `bf note`, `gf note`, `whit note`, `carol note`, `drone note` player notes and `hex note` opponent marks are not dodge cues), so no dodges fire on glitcher. When a chart has none, the ballin schedule is the fallback. Every dodge time plays `dodge.anim` (or `boy dodge.anim`), with a 50% roll of `dodge_2.anim` instead (`DODGE_CHANCE = 0.5`) - the two dodge anims each have their own hold length from their track. If only one of the two files exists, every dodge uses that one; if neither exists the dodge is skipped and the chart notes keep playing.

`obliterated-chart-erect.json` (the v-slice one) has no dodge notes - its dodge is QT: Rewired's sawblade attack: 27 `sawKB` events (17 single saw, 10 double saws), each with `num_sawblades`. The dodge lands when the saw hits, 2 beats after the event (double: 2 and 3 beats; triple: 4 and 5), using the chart's bpm (152, then 160 from 131052.63 ms) - 37 dodge times, first at 11842.11 ms, last at 188802.63 ms. `source/reanim.lua` keeps each event's value (`chart.events[].value`) so `num_sawblades` reaches the module.

## Box anims, attack anim + scrolling song list

`modules/silly_billy.lua` (Bot Play + manual play, `BOX_SONGS`):

- The five box songs - `boxing match` (`im-boxing-match-man.json`), `ballin` (`im-ballin-bro.json`), `sporting reanim` (`sporting-hard-reanim.json`), `immortal` (`Immortal-Voiid.json`) and `king hit` (`King Hit-Voiid.json`) - use the box set instead of the boy / reanimated anims: `box UP.anim`, `box Down.anim`, `box Left.anim`, `box Right.anim`, and `idle box.anim` for the idle pose. No reanimated roll on box songs (there is no reanimated box anim).
- Files are matched loosely in `UhhhhhhReanim/Content/Anims/`: case, spaces and underscores do not matter (`box UP.anim`, `box_up.anim`, `boxup.anim` all hit the up slot). A missing one falls back to the boy anim and only warns.
- `attack.anim` plays in Bot Play instead of the direction pose on punch notes: chart kinds containing `punch` or `kill` (`Blue Serious Punch`, `Orange Serious Punch`, `White Normal Punch`, `Blue Normal Punch`, `Orange Normal Punch`, `Kill Blue`, `Fake Kill Blue`). That is the attack anim for every song outside `BOX_SONGS`. A punch note owns the screen for the anim's full track length (`animLenMs` - 400 ms fallback when the track has no length; a held sustain loops it until the hold ends instead). A lower-priority cue inside that lock is skipped, only a dodge (or another higher priority) overrides it - see "Anim override". Missing `attack.anim` just falls back to the direction pose.
- `box attack.anim` is the second attack anim, used only while one of the five `BOX_SONGS` is selected: a punch note on `boxing match`, `ballin`, `sporting reanim`, `immortal` or `king hit` plays `box attack.anim` instead of `attack.anim` (same punch/kill kinds, same full-length lock, same override rules). If `box attack.anim` is missing, those songs fall back to `attack.anim`; if that is missing too, the direction pose. In Bot Play the status label shows the chosen attack anim as `play:AttackAnim` / `play:BoxAttackAnim` in the test harness, and in game the anim plays once (looped while held).
- `attack.anim`, `box attack.anim`, the box anims and the dodge anims stay out of `m.Assets`, so a missing one can never block the moveset from starting.
- The song drop-down is a `ScrollingFrame`: it shows at most 6 rows (flips above the song bar when there is not enough room below, clamps to the screen width) and scrolls through all seventeen songs, opening scrolled to the selected one. That is the iPhone SE fix - the old fixed-height list ran off the top of a short screen.
- `.github/patch_box.py` applies the box anims / attack anim / scrolling drop-down during the `chart-build` workflow, `.github/patch_boxattack.py` adds `box attack.anim`, and `.github/make_box_test.py` is the box test harness.

## Opponent block anims + alt notes (box songs)

`modules/silly_billy.lua`, Bot Play, only on the five `BOX_SONGS` (`boxing match`, `ballin`, `sporting reanim`, `immortal`, `king hit`):

- Every opponent-side note in the chart is a block cue: `AnimLib.Chart` now keeps every opponent note (kind or not) in `chart.opps` (`{time, col, kind}`), and `buildBlockTimes` drops the ones that are dodge cues (`left`/`right` marks, kinds containing `dodge`) and the ones that collide (within 5 ms) with a player alt note OR a player attack / parry note.
- On a block cue the player plays a block anim matched to the opponent note's direction: up -> `box block.anim` (base), down -> `box block 1.anim`, left -> `box block 2.anim`, right -> `box block 3.anim`. Same loose name matching as the other box anims. A missing direction anim falls back to the base up block, then any loaded block anim. The block holds for its clip length (`animLenMs`, 400 ms fallback - no 150-800 clamp).
- Priority when cues collide: dodge > attack / parry > alt note > box note / block. Attack / parry notes are anything with a punch/kill/parry kind, or the centre lane (col 2) of a 5-key chart (`highKind`); they sit right below dodge, so a block cue (or alt block cue) within 5 ms of one is dropped, and a player alt note within 5 ms of one is dropped too (`dropAltNearHigh`, run on the chart notes in `botStart`). A dodge at the same time (or a running dodge hold) wins and drops the block cue. A block cue sits on the box-note rung (`PRIO_NOTE`): it plays like a box note - the next block cue or box note restarts it, a block cue cuts a held box note, and only alt note / attack / parry / dodge cut it short.
- Alt notes (note kinds containing `alt`, either side) play the reanimated boy anim straight for their column (`reanimated left/right/up/down.anim`) - no box override and no 40% roll. An alt-kind opponent cue plays the alt anim instead of a block. An alt note locks the reanim anim for its full track length (or the sustain when held); a plain note or block inside that lock is skipped, an attack / parry or dodge overrides it.
- The status label gets `+ N blocks (K anims)`, or `(block anim missing: box block.anim / box block 1-3.anim)` when none loaded; missing block anims only warn and the cues are consumed with nothing played.
- `.github/patch_block.py` applies the block/alt logic (module + `chart.opps` in `source/reanim.lua`); `.github/make_block_test.py` is the test harness.

## Anim override (Bot Play, priority ladder)

Bot Play plays one anim at a time. When a cue starts an anim it now keeps the screen for the anim's full track length (`animLenMs`), and only a higher priority can cut it short:

- ladder: **dodge > attack / parry > alt note > box note / block** (`PRIO_DODGE 5`, `PRIO_ATTACK 4`, `PRIO_ALT 3`, `PRIO_NOTE 2` in `modules/silly_billy.lua`). Block cues use `PRIO_NOTE`, the same rung as a box note.
- `lockedPrio` stores the priority of the anim holding the lock; `canOverride(p)` is the one gate every cue goes through. Higher priority -> the running anim is cut and the new one plays its full length. Same or lower priority -> the cue is skipped, so the higher one finishes its animation.
- block holds and box-note sustains are not protected: any note at the box-note rung or higher (`>= PRIO_NOTE`) cuts them - a block cue and a box note replace each other, the way box notes always did. A dodge never gets overridden (nothing is higher), so a second dodge cue inside a dodge hold is skipped and the hold keeps its full length.
- full length = the track's `Time` in ms (no 150-800 clamp); 400 ms fallback when the track has no length. Held sustain notes loop the anim for the sustain instead (same as before).
- the 5 ms same-timestamp drops from `buildBlockTimes` / `dropAltNearHigh` are unchanged; the ladder also applies to cues that arrive at different times.
- `.github/make_block_test.py` part 15-20 covers the override cases (alt locks its track, attack overrides alt, alt skipped inside an attack lock, same-priority attack skipped, next attack after the lock ends, dodge overrides attack).

## No-click chart note kinds (Bot Play)

Some chart note kinds are ghost notes the player does not press. Bot Play skips them entirely - no anim, no press, and a skipped note never interrupts a held note.

- no-click: `bluebone`, `fire`, `ink`, `blackdeath`, `tunnelink`, `tunneldeath`
- clickable as normal: `orangebone`, `parry`, `tunnelnormal` (and every kind not in the skip list - `normal`, punch/kill, `alt`, `dodge`, ...)
- `noClickKind` in `modules/silly_billy.lua` normalizes the kind (lowercase, spaces/underscores/hyphens removed) and checks it against `NO_CLICK_KINDS`.
- `botStart` filters the chart notes after dodge/block cues are built from the full list, so `botNotes` only holds clickable notes; the status label shows `- N no-click` when notes were skipped.
- `.github/patch_noclick.py` applies the skip list + filter; `.github/make_noclick_test.py` is the test harness.

## Allow walking switch (`bf from Fnf` config)

`modules/silly_billy.lua` has the same "Allow walking" switch as the Boyfriend module (`boyfriend_moveset.lua`), inside the `bf from Fnf` moveset config page:

- `local cfg = { allowWalk = false }` (saved: `m.SaveConfig` returns `{ allowWalk = cfg.allowWalk }`, `m.LoadConfig` reads a boolean).
- `Util_CreateSwitch(parent, "Allow walking", cfg.allowWalk)` in `m.Config`; flipping it sets `cfg.allowWalk` and calls `applyWalkLock()` right away, so the humanoid changes without re-equipping.
- off (default): `m.Init` / `m.Update` keep `WalkSpeed = 0`, `JumpPower = 0`, `AutoRotate = false` on the reanim humanoid - the moveset holds you in place.
- on: the humanoid gets `WalkSpeed = 16`, `JumpPower = 50`, `AutoRotate = true` back and `m.Update` stops zeroing the speeds - free walk while the moveset is active.
- `applyWalkLock(figure)` falls back to `_G._SBFigure` (the figure `m.Init` stores) when called with no argument; `m.Destroy` still restores `16 / 50 / true`.
- `.github/patch_allowwalk.py` applies it; `.github/make_allowwalk_test.py` is the test harness.

## Run + Crouch buttons

`modules/silly_billy.lua` adds two on-screen toggle buttons above Bot Play, next to the direction buttons:

- **Run** (`Run: OFF/ON`, `RUN_SPEED = 29`) - sets `WalkSpeed = 29`, `JumpPower = 50`, `AutoRotate = true` while on, and loops the run anim while the humanoid is moving. The run anim is optional and matched loosely in `UhhhhhhReanim/Content/Anims/`: `run.anim` (also `boy run.anim`, `bf run.anim`, `boyfriend run.anim`, `reanimated run.anim`).
- **Crouch** (`Crouch: OFF/ON`, `CROUCH_SPEED = 8`) - sets `WalkSpeed = 8`, `JumpPower = 0`, `AutoRotate = true` while on. Optional crouch files, matched loosely: `crouch.anim` plays once on entering the crouch (or loops as the crouch pose when there is no idle/walk file), then `crouch idle.anim` loops while still and `crouch walk.anim` loops while moving (`boy crouch...` / `bf crouch...` variants also hit).
- Run and Crouch cancel each other (turning one on turns the other off). With both off, movement falls back to `Allow walking` (16) or the normal lock (0) when it is off.
- `m.Update` re-applies run/crouch speed every frame (`if runMode or crouchMode or cfg.allowWalk then applyRunSpeed(figure) end`), so the humanoid stays at 29 or 8 even while `Allow walking` is off. Missing anim files only warn/fall back; they never block the moveset.
- `.github/patch_run.py` + `.github/patch_crouch.py` apply the buttons/anim logic; `.github/make_move_test.py` is the test harness.

## 5-key charts / Immortal + King Hit

Two more songs are wired in `modules/silly_billy.lua`: `immortal` (`Immortal-Voiid.json` + `Immortal.mp3`) and `king hit` (`King Hit-Voiid.json` + `King Hit.mp3`). Both come from the repo's `content/` folder.

- `source/reanim.lua` `AnimLib.Chart` supports the Psych multi-key layout: `playerKeyCount` (active side lanes first) and `keyCount` (opponent side lanes). `Immortal` is 4-key. `King Hit` is 5-key on the player side (`playerKeyCount = 5`, `keyCount = 4`): lane 0 left, 1 down, 2 centre `ParryNote`, 3 up, 4 right; opponent lanes 0-3.
- Chart notes with 5 fields `[time, col, sustain, type, kind]` take the kind from slot 5; older 4-field `[time, col, sustain, kind]` charts still work.
- Both songs are box songs (`BOX_SONGS`): they use the box direction/idle anims, `box attack.anim` for punch notes, and opponent block cues. `Immortal` is 4-key so its lanes are left/down/up/right; `King Hit` is 5-key, lanes 0/1/3/4 = left/down/up/right and centre lane 2 = parry.
- In Bot Play, `King Hit`'s 18 `ParryNote`s play `parry.anim` (also tries `boy parry.anim` / `bf parry.anim`), falling back to the song's attack anim - `box attack.anim` on the box version, `attack.anim` outside box songs - if it is missing; optional, so a missing file only warns. `parry.anim` is in `allAnims`, so `m.Update` steps it like the other Bot Play anims (fixes parry notes not animating). Its 350 `Wiik3Punch` notes play `box attack.anim` (punch kind matching).
- `Immortal`'s 103 `Wiik3Punch` notes play `box attack.anim`; no dodge or parry cues in either chart.
- `.github/make_kinghit_test.py` is the chart + 5-key Bot Play test harness.

## Files

- `content/` - the twelve FNF charts (`huggy_music.json`, `mathismath.json`, `im-ballin-bro.json`, `im-boxing-match-man.json`, `obliterated-chart-erect.json`, `ruckus-hard.json`, `sporting-hard.json`, `target-practice-hard.json`, `glitcher-hard.json`, `sporting-hard-reanim.jsong) and the twelve mp3s
- `modules/silly_billy.lua` - FNF moveset; Bot Play uses `AnimLib.Chart.Find` on the chart names in `SONGS`
- `source/reanim.lua` - patched reanim (`Track.fromjson`/`tojson`, `.json` sniff, `AnimLib.Chart`, tolerant `AssetEnsure`, `UhhhhhhChartMedia` song downloads)
- `.github/` - the patch scripts + `chart-build` workflow that rebuilds the above

Other assets (anims, other mp3s, modules) still load from `STEVE-916-create/Uhhhhhh`; edit `UhhhhhhRepo`, `UhhhhhhBranch` and `UhhhhhhStoreRepo` at the top of the file if you host them yourself.
