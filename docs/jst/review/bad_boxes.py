import json,glob,sys,statistics as St
from collections import defaultdict,Counter
sys.path.insert(0,'docs/jst/compare'); import compare_vn_ocr as C
K='sources/john-of-st-thomas-vetera-novis/scan/work'
lines=[json.loads(l) for l in open(K+'/cmp-kraken/lines.jsonl')]
fw={f"{t}-p{int(p):04d}" for t,p in json.load(open(K+'/adj-out/fullwidth-pages.json'))}
col=defaultdict(list)
for r in lines: col[(r['tome'],r['page'],r['col'])].append(r)
op={}
for f in glob.glob(K+'/opus-read/adj/chunk-*.jsonl'):
    for l in open(f): x=json.loads(l); op[x['id']]=x
mach={json.loads(l)['id']:json.loads(l) for l in open('docs/jst/rulings/machine-vn-wrong-1.jsonl')}
onpage={e['id']:e for d in glob.glob(K+'/john-q/p??') for e in json.load(open(d+'/queue.json'))['entries']}
short,intr=set(),set()
for (t,p,c),rs in col.items():
    if f'{t}-p{p:04d}' in fw or len(rs)<6: continue
    x0=St.median(r['lbox'][0] for r in rs); x1=St.median(r['lbox'][2] for r in rs)
    other={r['line']:r for r in col.get((t,p,'L' if c=='R' else 'R'),[])}
    for r in rs:
        v=[C.fold(w) for w,_ in r['vn']]; o=[C.fold(w) for w,_ in r['ocr']]
        v=[w for w in v if w]; o=[w for w in o if w]
        if not v or not o: continue
        b=r['lbox']
        # short: the box stops before the column edge and the reading ends on a fragment of VN's word, or VN runs on past the box
        unboxed_tail=any(bb is None for _,bb in r['vn'][-1:])
        if b[2] < x1-12 and (unboxed_tail or (o[-1]!=v[-1] and v[-1].startswith(o[-1]))): short.add(r['id'])
        if b[0] > x0+12 and not r['vn'][0][1] and o[0]!=v[0] and v[0].endswith(o[0]): short.add(r['id'])
        # intruding: the box reaches past the column edge into the gutter and the reading has an extra edge word VN lacks
        if c=='R' and b[0] < x0-12 and o[0]!=v[0] and o[1:2]==v[:1]: intr.add(r['id'])
        if c=='L' and b[2] > x1+12 and o[-1]!=v[-1] and o[-2:-1]==v[-1:]: intr.add(r['id'])
bad=short|intr
print(len(lines),'lines;',len(short),'short boxes;',len(intr),'boxes into the next column')
print('machine verdicts on a bad box:',sorted(i for i in bad if i in mach))
for i in sorted(bad):
    if i in mach: print('  ',i,mach[i]['class'],mach[i]['vn'],'->',mach[i]['print'])
print('cards on pages with a bad box:',sum(i in onpage for i in bad))
lab=Counter((e.get('alt_name'), e['id'] in op) for e in onpage.values()); print('card row label vs Opus read exists:',lab)
json.dump(sorted(bad),open('sources/john-of-st-thomas-vetera-novis/scan/work/adj-out/badbox-lines.json','w'))
