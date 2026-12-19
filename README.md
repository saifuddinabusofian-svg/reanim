# reanim

Uhhhhhh `reanim.lua` with `.json` animation support (fork of STEVE-916-create/Uhhhhhh; original author header kept in the file).

```lua
loadstring(game:HttpGet("https://raw.githubusercontent.com/saifuddinabusofian-svg/reanim/main/source/reanim.lua"))()
```

A module can use it like `m.Assets = {"MyDance.json", "MyDance.mp3"}` then `AnimLib.Track.fromfile(AssetGetPathFromFilename("MyDance.json"))`.

Assets still load from STEVE-916-create/Uhhhhhh. Edit `UhhhhhhRepo`, `UhhhhhhBranch` and `UhhhhhhStoreRepo` at the top of the file (lines 28-30) if you host `content/` and `uiassets/` yourself.
