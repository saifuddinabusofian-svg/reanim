# reanim

Uhhhhhh `reanim.lua` with `.json` animation support and built-in FNF chart reading (fork of STEVE-916-create/Uhhhhhh; original author header kept in the file).

```lua
loadstring(game:HttpGet("https://raw.githubusercontent.com/saifuddinabusofian-svg/reanim/main/source/reanim.lua"))()
```

## Built-in FNF chart support (`AnimLib.Chart`)

- `AnimLib.Chart.Parse(text, difficulty)` / `AnimLib.Chart.FromFile(path, difficulty)` / `AnimLib.Chart.FromTable(data, difficulty)` -> `chart` (`chart.notes` = sorted list of `{time, col, sustain, kind}` for the player notes; `chart.events` = event names/times; `chart.marks` = opponent-side typed notes `{time, col, kind}`).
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

All ten mp3s sit in `content/` and get pulled automatically; any mp3 already in `UhhhhhhReanim/Content/Sounds/` with the local name is used as-is.

## Bot Play dodge

`modules/silly_billy.lua` fires a dodge anim in Bot Play at each dodge time from the chart: a note/event whose kind contains `dodge`, or an opponent-side typed note (`d` 4-7 with kind `left`/`right` - that is how `im-ballin-bro.json` marks its dodge cues: 79 marks, 77 unique times, 23.38 s to 26.79 s). `AnimLib.Chart` keeps those in `chart.marks`; plain `normal` opponent kinds are ignored. `sporting-hard-reanim.json` marks its dodge mechanic with `dodge note` kinds on both sides (106 player notes + 106 opponent marks = 212 unique dodge times, 38.4 s to 140.7 s); `glitcher-hard.json` has none (its `bf note`, `gf note`, `whit note`, `carol note`, `drone note` player notes and `hex note` opponent marks are not dodge cues), so no dodges fire on glitcher. When a chart has none, the ballin schedule is the fallback. Every dodge time plays `dodge.anim` (or `boy dodge.anim`), with a 50% roll of `dodge_2.anim` instead (`DODGE_CHANCE = 0.5`) - the two dodge anims each have their own hold length from their track. If only one of the two files exists, every dodge uses that one; if neither exists the dodge is skipped and the chart notes keep playing.

## Files

- `content/` - the ten FNF charts (`huggy_music.json`, `mathismath.json`, `im-ballin-bro.json`, `im-boxing-match-man.json`, `obliterated-chart-erect.json`, `ruckus-hard.json`, `sporting-hard.json`, `target-practice-hard.json`, `glitcher-hard.json`, `sporting-hard-reanim.json`) and the ten mp3s
- `modules/silly_billy.lua` - FNF moveset; Bot Play uses `AnimLib.Chart.Find` on the chart names in `SONGS`
- `source/reanim.lua` - patched reanim (`Track.fromjson`/`tojson`, `.json` sniff, `AnimLib.Chart`, tolerant `AssetEnsure`, `UhhhhhhChartMedia` song downloads)
- `.github/` - the patch scripts + `chart-build` workflow that rebuilds the above

Other assets (anims, other mp3s, modules) still load from `STEVE-916-create/Uhhhhhh`; edit `UhhhhhhRepo`, `UhhhhhhBranch` and `UhhhhhhStoreRepo` at the top of the file if you host them yourself.
