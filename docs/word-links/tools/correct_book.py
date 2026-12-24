import json,sys,collections,glob
sys.argv=[sys.argv[0]]+sys.argv[1:];import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import read_book as dump
OUT=os.getcwd()+'/pipeline/data/word-links/EN/ostwald-corrections.json'
book=int(sys.argv[1]);spec=json.load(open(sys.argv[2]))   # {"override":{"c|greek|word#":[to,why,(greek2)]}, "extra":[[c,greek,"EN|word#",to,why]]}
rows=[];left=collections.OrderedDict()
seen=set()
for f in sorted(glob.glob(f'{dump.P}/merged3/en-{book}-*.json'),key=lambda p:[int(x) for x in p.split('/en-')[1][:-5].split('-')]):
    c=f.split(f'en-{book}-')[1][:-5];d,m,pos,oth=dump.load(book,c);G,E,sp=dump.sents(d);W=d['words'];chs=d['chapters']
    used={w for u in m for k in('lit','loose','sup') for w in u[k]};base=oth['claude-opus-5-5']
    def lab(w):
        same=[x for x in range(len(W)) if E[x]==E[w] and W[x].lower()==W[w].lower()];return W[w]+(str(same.index(w)+1) if len(same)>1 else '')
    for u in m:
        o=sorted({w for g in u['g'] for w in base[g]['lit']}-used)
        by={}
        for w in o:
            key=f"{c}|{u['g'][0][4:]}|{lab(w)}";ov=spec['override'].get(key);seen.add(key) if ov else None
            to,why,g=(ov+[None])[:3] if ov else ('lit','one model gave it and the vote dropped it; read and restored',None)
            if to=='skip': left.setdefault(c,[]).append(lab(w));continue
            if g: g=next(x for x in pos if x[4:]==g)
            by.setdefault((g or u['g'][0],to,why),[]).append([w,W[w]])
        for (g,to,why),ws in by.items(): rows.append({'book':book,'chapters':chs,'greek':g,'to':to,'words':ws,'why':why})
    for x in spec['extra']:
        if x[0]!=c: continue
        en,wl=x[2].split('|');ws=[next(w for w in range(len(W)) if E[w]==int(en) and lab(w)==q) for q in wl.split()]
        rows.append({'book':book,'chapters':chs,'greek':next(g for g in pos if g[4:]==x[1]),'to':x[3],'words':[[w,W[w]] for w in ws],'why':x[4]})
    got={w for r in rows if r['chapters']==chs for w,_ in r['words'] if r['to']!='none'}
    r=[lab(w) for w in range(len(W)) if w not in used and w not in got]
    if r: left[c]=r
assert seen==set(spec['override']),set(spec['override'])-seen
try: old=[r for r in json.load(open(OUT))['corrections'] if r['book']!=book]
except FileNotFoundError: old=[]
allr=sorted(old+rows,key=lambda r:r['book'])
open(OUT,'w').write('{"v":1,"work":"EN","translation":"ostwald","corrections":[\n'+',\n'.join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in allr)+'\n]}\n')
print(len(rows),'rows',sum(len(r['words']) for r in rows),'words',collections.Counter(r['to'] for r in rows for _ in r['words']),'still unlinked',dict(left))
