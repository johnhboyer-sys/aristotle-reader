# Capitalised lemmas that stand first and are in no table: python3 names.py <reader> [parts]
import json,sys
S='/tmp/claude-0/s/179854040096/scratchpad/'; sys.path.insert(0,S+'tools'); from ctx import index
r=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 1
ix=index(r); J=json.load(open(S+f'bare-{r}.json')); oth={}
for q in ('aristotle/caps','plato/fixes','homer/new-gaps','homer/fixes','plays/new-gaps','plays/fixes','plato/new-gaps','plato/new-1','plato/new-2','homer/new-1','homer/new-2','plays/new-1','plays/new-2'):
    a=q.split('/')[0]
    if a!=r:
        for l in open(S+'other/out/'+q+'.txt'):
            if l.startswith('*'): k,g=l.rstrip('\n').split('\t'); oth.setdefault(k,f'{a}: {g}')
D=json.load(open(S+'all.json'))
if r!='aristotle':
    for k,g in D.items():
        if k.startswith('*'): oth.setdefault(k,'aristotle: '+g)
rows=[]
for l,c,g,fm in J:
    if not l.startswith('*'): continue
    h=[]
    for k,_ in fm:
        x=ix.get(k,[]); m=2 if len(fm)<3 else 1
        h+=[x[i*len(x)//m] for i in range(min(m,len(x)))]
    rows.append(f"{l}\t×{c}\n now: {g or '(blank)'}\n"+(f" {oth[l]}\n" if l in oth else '')+''.join(f" {a}: {t[:80]} [{w}]\n" for a,t,w in h[:4]))
for i in range(n):
    f=S+f'other/out/{r}/names-{i+1}.txt'; part=rows[i::n]; open(f,'w').write(''.join(part)); print(f,len(part),sum(map(len,part)))
