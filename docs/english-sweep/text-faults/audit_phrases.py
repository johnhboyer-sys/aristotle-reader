"""Which phrases in the Bekker audits' proposed files (on their own branches) these
corrections touch. Reads the branches; changes nothing.
usage (repo root): python3 docs/english-sweep/text-faults/audit_phrases.py <old.json> <new.json>   (docs/english-sweep/apply/snapshot.py)"""
import json, re, subprocess, sys
import yaml
old, new = (json.load(open(p, encoding='utf-8')) for p in sys.argv[1:3])
git = lambda *a: subprocess.run(['git', *a], capture_output=True, text=True).stdout
flat = lambda d, k: re.sub(r'\s+', ' ', ' '.join(d[k].values()))
T = {k.split('|')[0]: (flat(old, k), flat(new, k)) for k in old}
T = {d: t for d, t in T.items() if t[0] != t[1]}
seen = 0
for b in 'politics ga-ha metaphysics physics-caelo wallace-gc-mete rhetoric pa-parva ethics'.split():
    br = f'origin/claude/bekker-audit-{b}'
    for f in git('diff', '--name-only', f'origin/main...{br}').split('\n'):
        if not f.endswith(('.yaml', '.yml')): continue
        rows = yaml.safe_load(git('show', f'{br}:{f}')) or []
        rows = [r for r in rows if isinstance(r, dict) and r.get('at')] if isinstance(rows, list) else []
        if not rows: continue
        fit = {d: sum(' '.join(str(r['at']).split()) in t[0] for r in rows[:60]) for d, t in T.items()}
        d = max(fit, key=fit.get)
        if fit[d] < 0.7 * min(60, len(rows)): continue
        seen += 1
        c = lambda i, r: T[d][i].count(' '.join(str(r['at']).split()))
        hit = [(r['bekker'], r['at']) for r in rows if c(0, r) == 1 and c(1, r) != 1]
        print(f'{b} {f.split("/")[-1]} ({d}): {len(rows)} phrases, {len(hit)} to re-read')
        for h in hit: print('   ', *h)
print(seen, 'proposed files read')
sys.exit(not seen)
