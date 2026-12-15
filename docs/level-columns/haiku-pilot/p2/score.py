"""Score the pilot. Usage: python3 score.py snapshot.json  ({id: {word, text}} from db_list haikupilot).
Per tap: inside the shaded window? words from its first word (lo), its last (hi), and from the live tick."""
import json, sys, statistics
K = json.load(open(__file__.rsplit("/", 1)[0] + "/key.json")); R = json.load(open(sys.argv[1]))
rows = []
for cid, r in sorted(R.items()):
    k = K[cid]; w = r["word"]
    rows.append((cid, k["lo"] <= w <= k["hi"], w - k["lo"], w - k["hi"], w - k["live"], k["hi"] - k["lo"]))
    print(f"{cid:14} in={'yes' if rows[-1][1] else 'no ':3}  from lo {w-k['lo']:+4}  from hi {w-k['hi']:+4}  from live {w-k['live']:+4}  width {k['hi']-k['lo']}")
n = len(rows)
near = lambda i, d: sum(abs(x[i]) <= d for x in rows)
print(f"\n{n} ruled. Inside window {sum(x[1] for x in rows)}; within 2 words of window start {near(2,2)}, of live tick {near(4,2)}; "
      f"inside window ±2 {sum(-2 <= x[2] and x[3] <= 2 for x in rows)}")
