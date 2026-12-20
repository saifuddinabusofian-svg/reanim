# reanim

Uhhhhhh `reanim.lua` with `.json` animation support and built-in FNF chart reading (fork of STEVE-916-create/Uhhhhhh; original author header kept in the file).

```lua
loadstring(game:HttpGet("https://raw.githubusercontent.com/saifuddinabusofian-svg/reanim/main/source/reanim.lua"))()
```

## Built-in FNF chart support (`AnimLib.Chart`)

- `AnimLib.Chart.Parse(text, difficulty)` / `AnimLib.Chart.FromFile(path, difficulty)` / `AnimLib.Chart.FromTable(data, difficulty)` -> `chart` (`chart.notes` = sorted list of `{time, col, sustain, kind}` for the player notes).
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

All eight mp3s sit in `content/` and get pulled automatically; any mp3 already in `UhhhhhhReanim/Content/Sounds/` with the local name is used as-is.

## Bot Play dodge

`modules/silly_billy.lua` plays a dodge anim in Bot Play at each dodge time from the chart (`dodge` note kinds / events) or the ballin schedule. There are two dodge anims: `dodge.anim` (or `boy dodge.anim`) and `dodge_2.anim` (or `boy dodge_2.anim`). Each dodge time owns its roll: 50% plays `dodge_2.anim`, 50% plays `dodge.anim` (`DODGE_CHANCE = 0.5`). The chosen anim is held for its own track length; chart notes inside the hold are skipped. If one anim is missing the other is used for every dodge; if both are missing the dodge time is consumed and the chart keeps playing.

## Files

- `content/` - the eight FNF charts (`huggy_music.json`, `mathismath.json`, `im-ballin-bro.json`, `im-boxing-match-man.json`, `obliterated-chart-erect.json`, `ruckus-hard.json`, `sporting-hard.json`, `target-practice-hard.json`) and the eight mp3s
- `modules/silly_billy.lua` - FNF moveset; Bot Play uses `AnimLib.Chart.Find` on the chart names in `SONGS`
- `source/reanim.lua` - patched reanim (`Track.fromjson`/`tojson`, `.json` sniff, `AnimLib.Chart`, tolerant `AssetEnsure`, `UhhhhhhChartMedia` song downloads)
- `.github/` - the patch scripts + `chart-build` workflow that rebuilds the above

Other assets (anims, other mp3s, modules) still load from `STEVE-916-create/Uhhhhhh`; edit `UhhhhhhRepo`, `UhhhhhhBranch` and `UhhhhhhStoreRepo` at the top of the file if you host them yourself.
