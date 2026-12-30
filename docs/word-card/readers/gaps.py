# After the final order: words that stand first (or are names left blank) and were on no sheet: python3 gaps.py <reader>
import json,sys,glob,collections,os
sys.path.insert(0,'tools');sys.path.insert(0,'/home/user/aristotle-reader/pipeline')
from ctx import index; from aristotle_pipeline.word_card import dress,DEFINITIONS,fault
r=sys.argv[1]; O=f'other/out/{r}/'; d=json.load(open(O+'data.json')); of=json.load(open(O+'order-final.json')); T=json.load(open('other/out/lsjtext.json')) if os.path.exists('other/out/lsjtext.json') else {}
if r=='aristotle': seen=set(DEFINITIONS); defs=DEFINITIONS; seen|={l.strip('{}, \n"') for l in ()}
else: seen={l.split('\t')[0] for f in glob.glob(O+'defs-?.txt') for l in open(f) if '\t×' in l}; defs={}
ix=index(r); first=collections.Counter(); ex=collections.defaultdict(collections.Counter); G={};K={}
for k,es in d['A'].items():
    if not es: continue
    n=d['tok'].get(k,0); e=dress(k,es,{},of)[0]; first[e['lemma']]+=n; ex[e['lemma']][k]+=n
    for x in es: G.setdefault(x['lemma'],x['gloss']); K.setdefault(x['lemma'],x['lsj'])
before=collections.Counter()
for k,es in d['A'].items():
    if es: before[es[0]['lemma']]+=d['tok'].get(k,0)
out=[l for l,n in first.most_common() if l and l not in seen and ((not l.startswith('*') and n>=2 and before[l]*2<=n) or (l.startswith('*') and n>=2 and not G[l].strip()) or (not l.startswith('*') and n and not G[l].strip()))]
with open(O+'gaps.txt','w') as f:
    for l in out:
        c=[]
        for k,_ in ex[l].most_common(2):
            h=ix.get(k,[]); 
            if h: c.append(f"{h[len(h)//2][1][:75]} [{h[len(h)//2][2]}]")
        f.write(f"{l}\t×{first[l]}\n now: {G[l] or '(blank)'}\n"+(f" aristotle: {DEFINITIONS[l]}\n" if r!='aristotle' and l in DEFINITIONS else '')+f" in: {' | '.join(c)}\n LSJ: {' || '.join(T.get(q,'')[:230] for q in K[l][:2])}\n")
print(r,len(out),os.path.getsize(O+'gaps.txt'),'names',sum(l.startswith('*') for l in out))
