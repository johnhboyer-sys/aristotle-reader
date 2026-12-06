"""check.py: every submitted chapter's Haiku parts, concatenated, against its cut. Says how many it examined."""
import json, glob, re
from pathlib import Path
H = Path(__file__).parent
sent = {s for f in glob.glob(str(H / "batches/haiku-[1-5].json")) for s in json.load(open(f))["requests"]}
chapters = sorted({re.sub(r"-p\d+$", "", s) for s in sent})
full = part = nopart = 0; bad_range = 0; gaps = []; covered = total = 0
for st in chapters:
    cut = json.loads((H / "cuts" / f"{st}.json").read_text()); ids = [g for g, _ in cut["greek"]]; nw = len(cut["words"])
    parts = sorted(s for s in sent if re.sub(r"-p\d+$", "", s) == st)
    seen = set(); missing_parts = []
    for p in parts:
        f = H / "out" / f"{p}-claude-haiku-5-5.json"
        u = json.loads(f.read_text()).get("units") if f.exists() else None
        if not u: missing_parts.append(p); continue
        for x in u:
            seen |= set(x["g"]) & set(ids)
            bad_range += sum(1 for k in ("lit", "loose", "sup") for w in x.get(k, []) if not (isinstance(w, int) and 0 <= w < nw))
    c = sum(g in seen for g in ids); covered += c; total += len(ids)
    if c == len(ids): full += 1
    else:
        part += 1; gaps.append((st, len(ids) - c, missing_parts))
print(f"examined {len(chapters)} chapters, {len(sent)} parts, {total:,} Greek tokens")
print(f"fully covered {full}; with gaps {part}; tokens covered {covered:,} ({covered / total:.2%}); English numbers out of range {bad_range}")
print("gaps from failed parts:", [(s, n) for s, n, m in gaps if m])
print("gaps within good parts (tokens dropped):", sum(n for s, n, m in gaps if not m), "in", sum(1 for s, n, m in gaps if not m), "chapters; largest", sorted([(n, s) for s, n, m in gaps if not m], reverse=True)[:5])
