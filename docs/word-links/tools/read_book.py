import json,sys,re,random,glob
import os;S=os.environ['WL_WORK'];P=os.getcwd()+'/docs/mockups/2026-11-18-word-hover/production'
# the three aligners' files, known here by a letter: their names are in the file names only
AL=dict(zip('ocg',sorted({f.rsplit('.',1)[0].split('-p',1)[1].split('-',1)[1] for f in glob.glob(P+'/out/*-p*-*.json')})))
def load(b,c):
    n=f'en-{b}-{c}';d=json.load(open(f'{S}/cuts/{n}.json'));m=json.load(open(f'{P}/merged3/{n}.json'))['units']
    pos={g:i for i,(g,_) in enumerate(d['greek'])};oth={}
    for a in('c','g','o'):
        for f in glob.glob(f'{P}/out/{n}-p*-{AL[a]}.json'):
            for u in json.load(open(f))['units']:
                for g in u['g']: oth.setdefault(a,{})[g]=u
    return d,m,pos,oth
def sents(d):
    G=[];s=0;by={}
    for g,f in d['greek']: by.setdefault(g.rsplit('.',1)[0],[]).append((g,f))
    for lid,ts in by.items():
        t=d['lines'][lid];p=0
        for g,f in ts:
            k=t.find(f,p);p=(k if k>=0 else p)+len(f);G.append(s)
            if re.match(r'\s*[.·;·;]',t[p:]): s+=1
    sp=[m.span() for m in re.finditer(r"[A-Za-z’'-]+",d['english'])];E=[];k=0
    for i,(a,b) in enumerate(sp):
        E.append(k)
        if re.search(r'[.?!]',d['english'][b:sp[i+1][0] if i+1<len(sp) else None]):k+=1
    return G,E,sp
W=lambda d,ws:' '.join(f"{d['words'][w]}{w}" for w in ws)
def line(d,u,oth):
    f=dict(d['greek']);t=' '.join(f[g] for g in u['g'])
    L=set(u['lit']);dis=''
    for a in oth:
        o=set().union(*(oth[a][g]['lit'] for g in u['g'] if g in oth[a]))
        if o!=L: dis+=f' {a.upper()}:'+(','.join(f"+{d['words'][w]}{w}" for w in sorted(o-L))+','.join(f"-{d['words'][w]}{w}" for w in sorted(L-o)))
    r=f"{u['g'][0]} {t} = {W(d,u['lit'])}"
    if u['loose']: r+=f" | L {W(d,u['loose'])}"
    if u['sup']: r+=f" | S {W(d,u['sup'])}"
    return r+('  «'+dis.strip()+'»' if dis else '')
def chapter(b,c):
    d,m,pos,oth=load(b,c);G,E,sp=sents(d);out=[f'##### {b}.{c}'];last=-1
    used={w for u in m for k in('lit','loose','sup') for w in u[k]}
    cur=0;txt=d['english']
    # english by sentence with numbers every word
    es={}
    for i,(a,z) in enumerate(sp): es.setdefault(E[i],[]).append(i)
    shown=set()
    for u in m:
        s=G[pos[u['g'][0]]]
        if s!=last:
            last=s;sent=[x for x in m if G[pos[x['g'][0]]]==s];need=sorted({E[w] for x in sent for k in('lit','loose','sup') for w in x[k]}-shown)
            for e in need:
                shown.add(e);w=es[e];out.append('  EN '+re.sub(r'\s+',' ',txt[sp[w[0]][0]:sp[w[-1]][1]]))
        out.append(line(d,u,oth))
    un=[w for w in range(len(d['words'])) if w not in used];out.append('UNLINKED '+W(d,un));return '\n'.join(out)
def terse(b,c):
    d,m,pos,oth=load(b,c);G,E,sp=sents(d);out=[f'##### {b}.{c}'];txt=d['english'];words=d['words'];es={}
    for i in range(len(sp)): es.setdefault(E[i],[]).append(i)
    used={}
    for n,u in enumerate(m):
        for k in('lit','loose','sup'):
            for w in u[k]: used.setdefault(w,[]).append(n)
    f=dict(d['greek'])
    def w1(w):
        s=es[E[w]];same=[x for x in s if words[x].lower()==words[w].lower()]
        return words[w]+(str(same.index(w)+1) if len(same)>1 else '')
    def ws(l):
        r=[]
        for w in l:
            r.append(w1(w))
        return ' '.join(r)
    last=None;shown=set();buf=[]
    def flush():
        if buf: out.append(' / '.join(buf));buf.clear()
    for u in m:
        s=G[pos[u['g'][0]]]
        if s!=last:
            flush();last=s;need=sorted({E[w] for x in m if G[pos[x['g'][0]]]==s for k in('lit','loose','sup') for w in x[k]}-shown)
            for e in need:
                shown.add(e);w=es[e];o=[x for x in w if x not in used];out.append(f'EN{e} '+re.sub(r'\s+',' ',txt[sp[w[0]][0]:sp[w[-1]][1]]).strip()+(f"  [UNLINKED {ws(o)}]" if o else ''))
        r=u['g'][0][4:]+' '+' '.join(f[g] for g in u['g'])+'='+ws(u['lit'])
        if u['loose']: r+=' ~'+ws(u['loose'])
        if u['sup']: r+=' +'+ws(u['sup'])
        L=set(u['lit']);
        for a,q in(('o','o'),('c','c'),('g','g')):
            if a in oth:
                o=set().union(*(oth[a][g]['lit'] for g in u['g'] if g in oth[a]))-L-set(u['loose'])-set(u['sup'])
                if o and (q=='o' or any(w not in used for w in o)): r+=f" «{q}:{ws(sorted(o))}»"
        buf.append(r)
    flush();return '\n'.join(out)
if __name__=='__main__' and sys.argv[1]=='t':
    print('\n'.join(terse(int(sys.argv[2]),c) for c in sys.argv[3:]));sys.exit()
if __name__=='__main__':
    if sys.argv[1]=='sample':
        b=int(sys.argv[2]);n=int(sys.argv[3]);pool=[]
        for f in sorted(glob.glob(f'{P}/merged3/en-{b}-*.json')):
            c=f.split(f'en-{b}-')[1][:-5];d,m,pos,oth=load(b,c);pool+=[(c,i) for i in range(len(m))]
        print(len(pool),'units')
        for c,i in sorted(random.Random(20261224+b).sample(pool,n),key=lambda x:([int(y) for y in x[0].split('-')],x[1])):
            d,m,pos,oth=load(b,c);G,E,sp=sents(d);u=m[i];s=G[pos[u['g'][0]]]
            near=[w for x in m[max(0,i-2):i+3] for k in('lit','loose','sup') for w in x[k]];es=sorted({E[w] for w in u['lit']+u['loose']+u['sup']} or {E[w] for w in near[:1]})
            print(f"[{c}]",'GR',' '.join(f for (g,f),q in zip(d['greek'],G) if q==s));
            for e in es: ws=[w for w in range(len(E)) if E[w]==e];print('   EN',re.sub(r'\s+',' ',d['english'][sp[ws[0]][0]:sp[ws[-1]][1]]))
            print('   >>',line(d,u,oth))
    else:
        for c in sys.argv[2:]: print(chapter(int(sys.argv[1]),c))
