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

- `huggy music.mp3` -> `huggy_music.mp3`
- `mathismath.mp3` -> `mathismath.mp3`
- `Im-ballin-bro.mp3` -> `im-ballin-bro.mp3`
- `Im-boxing-match-man.mp3` -> `im-boxing-match-man.mp3`

Upload the four mp3s to `content/` with those names (lowercase, underscores) and they get pulled automatically; any mp3 already in `UhhhhhhReanim/Content/Sounds/` with the local name is used as-is.

## Files

- `content/` - the four FNF charts (`huggy_music.json`, `mathismath.json`, `im-ballin-bro.json`, `im-boxing-match-man.json`); add the four songs here under the names above
- `modules/silly_billy.lua` - FNF moveset; Bot Play uses `AnimLib.Chart.Find` on the chart names in `SONGS`
- `source/reanim.lua` - patched reanim (`Track.fromjson`/`tojson`, `.json` sniff, `AnimLib.Chart`, tolerant `AssetEnsure`, `UhhhhhhChartMedia` song downloads)
- `.github/` - the patch scripts + `chart-build` workflow that rebuilds the above

Other assets (anims, other mp3s, modules) still load from `STEVE-916-create/Uhhhhhh`; edit `UhhhhhhRepo`, `UhhhhhhBranch` and `UhhhhhhStoreRepo` at the top of the file if you host them yourself.
