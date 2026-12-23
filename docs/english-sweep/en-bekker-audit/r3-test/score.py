"""python3 -I score.py READ KEY.json OUT.json : R3 and R4 against John's own word, by who placed the line and how."""
import collections, json, sys
RD, KEY, OUT = sys.argv[1:4]; cards = json.load(open(KEY)); A = {f'{p}{x}': {y['n']: y for y in json.load(open(f'{RD}/answers/{p}-{x}.json'))} for p in ('m1', 'm2') for x in 'ab'}
rows = []
for c in cards:
    n = c['key']; off = lambda i: None if i is None else min(abs(i - j) for j in c['john']); h, k = A['m1a'][n], A['m1b'][n]; oa, ob = h.get('objection'), k.get('objection'); fr = c['rule_every'] if c['rule_every'] is not None else c['rule_stop']
    agreed = min(oa['i'], ob['i']) if oa and ob and abs(oa['i'] - ob['i']) <= 2 else None; pick = c['script'][0] if c.get('script') else c['rule_stop']; pick2 = c['script'][2] if c.get('script') else c['rule_stop']
    base = c['rule_stop'], c['rule_every']; w = [A['m2a'][n]['i'], A['m2b'][n]['i']]; real = agreed if agreed is not None else (h['i'] if abs(h['i'] - k['i']) <= 2 else None)
    rows.append(dict(id=c['id'], n=c['n'], label=c['label'], kind=c['kind'], set=c['set'], john=c['john'], rule_stop=c['rule_stop'], rule_every=c['rule_every'], first=c['first'], without=w, with_rule=[h['i'], k['i']], with_rule_used=[h['rule'], k['rule']], objections=[o and o['i'] for o in (oa, ob)], agreed=agreed, combined=real, off=dict(rule_stop=off(c['rule_stop']), rule_every=off(c['rule_every']), first=off(c['first']), without_a=off(w[0]), without_b=off(w[1]), with_a=off(h['i']), with_b=off(k['i']), combined=off(real)), words={k2: ' '.join(c['words'][i - c['lo']:i - c['lo'] + 4]) if i is not None and 0 <= i - c['lo'] < len(c['words']) else None for k2, i in (('john', c['john'][0]), ('rule', fr), ('without a', w[0]), ('without b', w[1]), ('agreed', agreed))}))
json.dump(rows, open(OUT, 'w'), ensure_ascii=False, indent=0)
def line(rs, name):
    f = lambda k: f"{sum(r['off'][k] is not None and r['off'][k] <= 2 for r in rs)}/{sum(r['off'][k] is not None for r in rs)}"; m = lambda k: round(sum(r['off'][k] for r in rs if r['off'][k] is not None) / max(1, sum(r['off'][k] is not None for r in rs)), 1)
    print(f'{name:58}', ' '.join(f'{k} {f(k)} (mean {m(k)})' for k in ('rule_stop', 'rule_every', 'first', 'without_a', 'without_b', 'combined')), '| both object and agree', sum(r['agreed'] is not None for r in rs), '| combined open', sum(r['combined'] is None for r in rs))
for kind in ('R3', 'R4'):
    R = [r for r in rows if r['kind'] == kind]; print(kind, len(R))
    for s in dict.fromkeys(r['set'] for r in R): line([r for r in R if r['set'] == s], '  ' + s)
    line([r for r in R if 'used to' not in r['set'] and 'Smith' not in r['set']], '  ruled after the rule was made, not picked for doubt'); line([r for r in R if 'used to' not in r['set']], '  all but the lines the rule was made from'); line(R, '  all')
print('where they differ (over two words from John on some way, not on all):')
for r in rows:
    o = r['off']; v = [o['rule_every'] if o['rule_every'] is not None else o['rule_stop'], o['without_a'], o['without_b'], o['combined']]; g = [x is not None and x <= 2 for x in v]
    if any(g) and not all(g): print(' ', r['kind'], r['label'], r['n'], '|', r['set'][:7], '| off: rule', v[0], 'without', v[1:3], 'combined', v[3], '| John “%s” rule “%s” without “%s” / “%s”' % tuple(r['words'][k] for k in ('john', 'rule', 'without a', 'without b')), '| agreed', r['words']['agreed'])
