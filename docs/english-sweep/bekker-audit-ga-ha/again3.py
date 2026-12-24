"""The reread numbers still apart or unsettled, for one deciding reader: python3 -I again3.py WORK READ SETS OUT, as `GA READ 12 9`: sets rGA-1 and rGA-2 to rGA-9. Writes packet rWORK-OUT: again.py's blocks with what the two readers said."""
import glob, json, re, sys
W, R, IN, OUT = sys.argv[1:5]; G, B = {}, {}
for f in glob.glob(f'{R}/answers/r{W}-[{IN}]-[ab].json'): G.setdefault(f[-6], {}).update({x['n']: x for x in json.load(open(f))})
for f in glob.glob(f'{R}/packets/r{W}-[{IN}].md'):
    for b in re.split(r'(?m)^(?=## )', open(f).read()):
        if b.strip(): B[b.split()[1]] = b.rstrip()
ns = [n for n in B if abs(G['a'][n]['i'] - G['b'][n]['i']) > 2 or not (G['a'][n]['settled'] and G['b'][n]['settled'])]
say = lambda x: f"- {x['i']} “{x['w']}” ({x['rule']}): {x['why']}" + (f" Other word: {x['better']['i']} “{x['better']['w']}”." if x.get('better') else '')
open(f'{R}/packets/r{W}-{OUT}.md', 'w').write('\n\n'.join(B[n] + '\n\nTwo readers said:\n' + say(G['a'][n]) + '\n' + say(G['b'][n]) for n in ns)); json.dump(ns, open(f'{R}/packets/r{W}-{OUT}.json', 'w')); print(len(ns), ns)
