"""If the repairs go live before the numbers: which numbers stand further from their settled place than today?
usage: uv run --project pipeline python docs/bekker-rehearsal/worse.py TODAY BETWEEN FINAL     (three copies of build/dist)
Lists every audited number that is over two words further off in BETWEEN than TODAY, or is lost there."""
import re, sys
from pathlib import Path
import yaml
sys.path[:0] = ['pipeline', str(Path(__file__).resolve().parent)]
import apply as A
import landed as L
today, between, final = sys.argv[1:4]
doc, files = A.load_config()
seen = worse = better = 0
for f in files:
    slot = L.slot_name(f, yaml.safe_load(Path('manifests', f['manifest']).read_text(encoding='utf-8')))
    a, b, c = (L.read(d, f['work'])[slot] for d in (today, between, final))
    fold = lambda x, m: {n: m(p) for n, p, _ in x[1]}
    A_, B_, C_ = fold(a, L.carry(a[0], c[0])), fold(b, L.carry(b[0], c[0])), fold(c, lambda i: i)
    for n in sorted(set(A_) & set(C_), key=L.key):
        seen += 1
        off = lambda x: abs(x - C_[n]) / 4.6                       # letters to words, near enough
        if n not in B_:
            print(f"{f['dir']:22}{n:9} lost; today {off(A_[n]):.0f} words off")
            worse += 1
        elif off(B_[n]) > off(A_[n]) + 2:
            print(f"{f['dir']:22}{n:9} {off(A_[n]):.0f} -> {off(B_[n]):.0f} words off")
            worse += 1
        elif off(A_[n]) > off(B_[n]) + 2:
            better += 1
print(seen, 'numbers compared;', worse, 'worse,', better, 'better')
sys.exit(not seen)
