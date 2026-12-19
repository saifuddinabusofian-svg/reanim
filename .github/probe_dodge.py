import json
from collections import Counter
from pathlib import Path

CHARTS = ["huggy_music.json", "mathismath.json", "im-ballin-bro.json", "im-boxing-match-man.json"]

for name in CHARTS:
    p = Path("content") / name
    if not p.exists():
        print("PROBE missing", name)
        continue
    raw = p.read_text(encoding="utf-8")
    d = json.loads(raw)
    print("PROBE ==", name, "keys=", list(d.keys()))
    notes = d.get("notes")
    if isinstance(notes, dict):
        for diff, lst in notes.items():
            if not isinstance(lst, list):
                continue
            kinds = Counter(str(n.get("k")) for n in lst if isinstance(n, dict) and n.get("k") is not None)
            ds = Counter(n.get("d") for n in lst if isinstance(n, dict))
            print("PROBE   diff", diff, "count", len(lst), "kinds", dict(kinds))
            print("PROBE   diff", diff, "d values", sorted(ds.items(), key=lambda kv: str(kv[0])))
            hits = [n for n in lst if isinstance(n, dict) and "dodge" in str(n.get("k", "")).lower()]
            print("PROBE   diff", diff, "dodge-kind notes", len(hits))
            for n in hits[:12]:
                print("PROBE     DODGE note", n)
    evs = d.get("events") or []
    ec = Counter(str(e.get("e")) for e in evs if isinstance(e, dict))
    print("PROBE   events", len(evs), dict(ec))
    evhits = [e for e in evs if isinstance(e, dict) and "dodge" in json.dumps(e).lower()]
    print("PROBE   dodge events", len(evhits))
    for e in evhits[:12]:
        print("PROBE     DODGE event", e)
    low = raw.lower()
    print("PROBE   text count dodge", low.count("dodge"), "space", low.count("space"))
print("PROBE done")
