"""Lines where a form occurs: python3 ctx.py <aristotle|plato|homer|plays> <form in Beta Code> [max lines]"""
import json,glob,os,sys,pickle,collections
S='/tmp/claude-0/s/179854040096/scratchpad/'
def index(r):
    p=f'{S}other/out/ctx-{r}.pkl'
    if os.path.exists(p): return pickle.load(open(p,'rb'))
    ix=collections.defaultdict(list)
    for f in sorted(glob.glob(f'{S}bk/*/*.json' if r=='aristotle' else f'{S}other/bk/{r}/*.json')):
        w=f.split('/')[-2] if r=='aristotle' else os.path.basename(f)[:-8]; b=f[-7:-5]
        for s in json.load(open(f))['segments']:
            for l in s['greek']:
                for t in l.get('tokens') or []:
                    if t.get('k'): ix[t['k']].append((f"{w} {b}.{s.get('column','')}.{l.get('n','')}",l['text'],t['t']))
    pickle.dump(dict(ix),open(p,'wb')); return ix
if __name__=='__main__':
    h=index(sys.argv[1]).get(sys.argv[2],[]); print(len(h),'places')
    for c,x,t in h[:int(sys.argv[3]) if len(sys.argv)>3 else 12]: print(f"{c}\t{x}\t[{t}]")
