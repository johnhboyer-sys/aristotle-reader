"""Deal the prompts still to be read into worker lists: scratch/briefs/<f|o><nnn>.txt, one stem a line.

  python3 -I briefs.py fable|opus     # Fable: every prompt; Opus: the changed chapters (changed.json)

Order: Metaphysics, then Jowett, then Ellis. A list holds 6 to 9 prompts, fewer than 9 once it is long to read.
Stems with an output, or already on a list, are not dealt again; to deal afresh after a stop, delete scratch/briefs/.
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent; model = sys.argv[1]; tag = {"fable": "f", "opus": "o"}[model]
B = HERE / "scratch" / "briefs"; B.mkdir(parents=True, exist_ok=True)
changed = json.loads((HERE / "changed.json").read_text())
gone = {f.stem.rsplit("-", 1)[0] for f in (HERE / "out").glob(f"*-{model}.json")} | {s for f in B.glob(f"{tag}*.txt") for s in f.read_text().split()}


def key(s):
    w, b, c, slot, p = re.fullmatch(r"(.+?)-(\d+)-(\d+)-(\w+?)-p(\d+)", s).groups()
    return (w, slot, int(b), int(c), int(p))


todo = sorted((f.stem for f in (HERE / "prompts").glob("*.txt") if f.stem not in gone
               and (model == "fable" or f.stem.rsplit("-p", 1)[0] in changed)), key=key)
lists, cur, size = [], [], 0
for s in todo:
    n = (HERE / "prompts" / f"{s}.txt").stat().st_size
    if cur and (len(cur) == 9 or (len(cur) >= 6 and size + n > 330_000) or key(s)[:2] != key(cur[0])[:2]): lists.append(cur); cur, size = [], 0
    cur.append(s); size += n
if cur: lists.append(cur)
start = len(list(B.glob(f"{tag}*.txt")))
for i, l in enumerate(lists, start + 1): (B / f"{tag}{i:03d}.txt").write_text("\n".join(l) + "\n")
print(f"{len(todo)} prompts in {len(lists)} lists: {tag}{start + 1:03d} to {tag}{start + len(lists):03d}")
