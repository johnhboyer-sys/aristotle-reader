"""Claim the next prompts, whole chapters together: Ross, Rackham, Peters, then Roberts, Freese.

  python3 -I next.py <fable|opus> <max prompts>    # prints the claimed stems; opus gets only the changed chapters
  python3 -I next.py <fable|opus> --reset          # forget claims that have no output
  python3 -I next.py <fable|opus> --left           # count what is unclaimed and unwritten, per translation
"""
import collections, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; model, cmd = sys.argv[1:3]
claimed_f = HERE / "scratch" / f"claimed-{model}.txt"
done = {f.name.rsplit("-", 1)[0] for f in (HERE / "out").glob(f"*-{model}.json")}
if cmd == "--reset": claimed_f.write_text("".join(s + "\n" for s in sorted(done))); print(len(done), "kept"); sys.exit()
claimed = set(claimed_f.read_text().split()) if claimed_f.exists() else set()
changed = json.loads((HERE / "changed.json").read_text())["changed"]
def key(s):
    slot = s.rsplit("-", 2)[1]; w = s[:2]
    return (["ENross", "ENenglish", "ENpeters", "Rhross", "Rhenglish"].index(w + slot), [int(x) for x in re.findall(r"\d+", s)])
stems = sorted((p.stem for p in (HERE / "prompts").glob("*.txt") if model == "fable" or p.stem.rsplit("-p", 1)[0] in changed), key=key)
if cmd == "--left":
    c = collections.Counter(); w = collections.Counter(); t = collections.Counter()
    for s in stems: k = "Ross Rackham Peters Roberts Freese".split()[key(s)[0]]; t[k] += 1; c[k] += s in done; w[k] += s not in done and s in claimed
    print("; ".join(f"{k} {c[k]}/{t[k]}" + (f" (+{w[k]} claimed)" if w[k] else "") for k in t)); sys.exit()
cap, out = int(cmd), []
for s in (s for s in stems if s not in claimed and s not in done):
    if out and s.rsplit("-p", 1)[0] != out[-1].rsplit("-p", 1)[0]:
        ch = sum(x.rsplit("-p", 1)[0] == s.rsplit("-p", 1)[0] for x in stems)
        if len(out) >= cap or (len(out) >= cap - 2 and len(out) + ch > cap + 2): break
    if len(out) >= 9: break
    out.append(s)
with claimed_f.open("a") as f: f.writelines(s + "\n" for s in out)
print("\n".join(out))
