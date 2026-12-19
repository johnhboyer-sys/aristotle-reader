"""Check a built work against its anchors file: each entry must be a real tick, at its line number, where its phrase
starts in the column's English.

    cd pipeline && uv run python -I ../docs/level-columns/apply/verify.py <Work> <srcdir> [slot]

Prints the entries checked, how many sit on their phrase, and every one that does not. Exits 1 on any miss, or if it
checked nothing.
"""
import sys, json, re, glob
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "pipeline"))
import yaml
from aristotle_pipeline.stage1_archive import _find_phrase, _find_whole

work, src = sys.argv[1], sys.argv[2]
slot = sys.argv[3] if len(sys.argv) > 3 else "english"
segs = []        # (column, {text, bekker}) units in order: a primary's segment, or each piece of an overlay
for p in sorted(glob.glob(str(REPO / "build/dist" / work / "book-*.json"))):
    for seg in json.load(open(p))["segments"]:
        e = seg.get(slot) if slot in seg else (seg.get("overlays") or {}).get(slot)
        for u in (e if isinstance(e, list) else [e] if e else []):
            segs.append((seg["column"], u))
entries = yaml.safe_load((REPO / "sources" / src / "anchors.yaml").read_text())
ok, bad = 0, []
for e in entries:
    m = re.match(r"(\d+[ab])(\d+)$", str(e["bekker"]))
    col, n = m.group(1), int(m.group(2))
    found = None
    own = [(i, u) for i, (c, u) in enumerate(segs) if c == col]
    for find in (_find_whole, _find_phrase):      # the whole phrase anywhere in the column first, as the pipeline
        found = next(((u, o) for i, u in own for o in [find(u["text"], e["at"].strip())] if o >= 0), None)
        if found: break
    if not found:
        for i, u in own:
            if i + 1 < len(segs):
                # a phrase that runs across the cut into the next column: the pipeline keeps it if it starts in this one
                mm = re.search(r"\s+".join(re.escape(w) for w in e["at"].split()), u["text"] + " " + segs[i + 1][1]["text"])
                if mm and mm.start() < len(u["text"]): found = (u, mm.start()); break
    if not found:
        bad.append(f"{e['bekker']}: phrase not in its column"); continue
    u, off = found
    ticks = [t for t in u["bekker"] if t["n"] == n]
    if any(t["offset"] == off and t.get("real") for t in ticks):
        ok += 1
    else:
        bad.append(f"{e['bekker']}: phrase at {off}, ticks {ticks}")
# order, independent of how the phrases were looked up: in each column, every tick's line number rises with its place
order_bad = []
cols = {}
for i, (c, u) in enumerate(segs):
    cols.setdefault(c, []).extend(((i, t["offset"]), t["n"]) for t in u["bekker"])
for c, ts in cols.items():
    ns = [n for _, n in sorted(ts)]
    if ns != sorted(ns): order_bad.append(f"{c}: lines in text order {ns}")
bad += order_bad
print(f"{work} {src}: {len(entries)} entries, {ok} real ticks on their phrase, {len(bad) - len(order_bad)} not; "
      f"{len(order_bad)} columns out of line order")
for b in bad[:40]: print("  ", b)
sys.exit(1 if bad or not entries else 0)
