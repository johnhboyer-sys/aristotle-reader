"""Claim the next prompts for a Fable worker, in John's order (natural philosophy, then the Metaphysics,
then the rest), whole chapters together.

  python3 -I next.py <max prompts>     # prints the claimed stems, one per line; records them in scratch/claimed.txt

Skips stems already claimed or already with an out/<stem>-<model>.json (Fable or Opus). After an interruption, drop the
unfinished stems from scratch/claimed.txt (or run `next.py --reset`, which keeps only finished ones).
"""
import re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORDER = ["Phys", "Cael", "GC", "Mete", "DA", "Sens", "Mem", "Somn", "Insomn", "DivSomn", "Long", "Juv",
         "HA", "PA", "MA", "IA", "GA", "Meta",
         "Pol", "Rhet", "EE", "MM", "EN", "Oec", "AthPol", "Isa",
         "Spir", "Plant", "Col", "Aud", "Lin", "Mech", "Mirab", "Phgn", "MXG", "VV", "Vent", "DM", "RhetAl", "Prob"]
claimed_f = HERE / "scratch" / "claimed.txt"; claimed_f.parent.mkdir(exist_ok=True)
done = {f.name.rsplit("-", 1)[0] for f in (HERE / "out").glob("*.json")}  # any model: -fable or -opus
if sys.argv[1] == "--reset":
    claimed_f.write_text("".join(s + "\n" for s in sorted(done))); print(len(done), "kept"); sys.exit()
claimed = set(claimed_f.read_text().split()) if claimed_f.exists() else set()
stems = [p.stem for p in (HERE / "prompts").glob("*.txt")]
rank = {w: i for i, w in enumerate(ORDER)}
def key(s):
    w, b, c, slot, p = re.fullmatch(r"(.+?)-(\d+)-(\d+)-(\w+?)-p(\d+)", s).groups()
    return (rank.get(w, len(ORDER)), w, slot, int(b), int(c), int(p))
import os
upto = os.environ.get("NEXT_UPTO")  # e.g. Meta: claim nothing past that work
only = set(os.environ.get("NEXT_ONLY", "").split(","))-{""}  # e.g. Rhet,EE,EN,AthPol: claim only these works
todo = sorted((s for s in stems if s not in claimed and s not in done
               and (not upto or key(s)[0] <= rank[upto]) and (not only or key(s)[1] in only)), key=key)
cap = int(sys.argv[1]); out = []
for s in todo:
    if len(out) >= cap and s.rsplit("-p", 1)[0] != out[-1].rsplit("-p", 1)[0]: break
    out.append(s)
with claimed_f.open("a") as f: f.writelines(s + "\n" for s in out)
print("\n".join(out))
