"""Write VN's Latin as grammar-sweep chunks: scan/work/grammar/gN.txt, about
15,000 words each, every paragraph prefixed [section.paragraph]; the chunk list
is grammar/chunks.json.  Usage: python grammar_chunks.py (from the worktree root)."""
import glob, json, re
from pathlib import Path
VN = Path("sources/john-of-st-thomas-vetera-novis")
OUT = VN / "scan/work/grammar"


def walk(xs):
    for s in xs:
        yield s
        yield from walk(s.get("children") or [])


paras = []
for f in sorted(glob.glob(str(VN / "*.la-en.json"))):
    for s in walk(json.load(open(f))["sections"]):
        t = (s.get("texts") or {}).get("la") or ""
        for n, p in enumerate(re.split(r"\n\s*\n", t)):
            if p.strip():
                paras.append((s["id"], n, p.strip()))
chunks, cur, words = [], [], 0
for p in paras:
    cur.append(p); words += len(p[2].split())
    if words >= 15000:
        chunks.append(cur); cur, words = [], 0
if cur:
    chunks.append(cur)
OUT.mkdir(parents=True, exist_ok=True)
json.dump([[[s, n] for s, n, _ in c] for c in chunks], open(OUT / "chunks.json", "w"))
for k, c in enumerate(chunks):
    with open(OUT / f"g{k}.txt", "w") as f:
        for s, n, t in c:
            f.write(f"[{s}.{n}] {t}\n\n")
print(len(chunks), "chunks,", len(paras), "paragraphs")
