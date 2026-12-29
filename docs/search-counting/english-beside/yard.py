"""Yardstick: every word match, moved onto the English of this branch's build.
yard/<Work>-<book>.json = {key: {"col|line|tok": [[lit word ordinals],[loose]]}}; ordinals count WORD over the
translation's text in segment order (footnote/section markers removed). A key has no standing: where a number stands
twice in a column, the two lines share it, and the tools here count its words apart."""
import json,re,sys,glob,difflib,collections,os
from pathlib import Path
from multiprocessing import Pool
R=str(Path(__file__).resolve().parents[3])+'/'; P=R+'docs/mockups/2026-11-18-word-hover/production/'
S=sys.argv[1]   # holds 11-23/, 12-04/, 12-06/ and 12-11/, each a deploy release's data/ folder
DIST=R+'build/dist'
SRC={k:f'{S}/{k}' for k in ('12-11','11-23','12-04','12-06')}
WORD=re.compile(r"[A-Za-z’'-]+"); FN=re.compile(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]")
_b={}
def book(src,w,n):
    k=(src,w,n)
    if k not in _b:
        f=f'{src}/{w}/book-{n:02d}.json'
        _b[k]=json.load(open(f)) if os.path.exists(f) else None
    return _b[k]
def pieces(s,key):
    if key=='english': return [(None,(s.get('english') or {}).get('text',''))]
    if key=='secondary': ps=s.get('ross') or s.get('secondary') or []
    elif key=='third': ps=s.get('third') or []
    else: ps=(s.get('overlays') or {}).get(key.split(':')[1]) or []
    return [(str(p['chapter']),p.get('text','')) for p in ps]
def W(t): return WORD.findall(FN.sub('',t))
def flat(b,key):
    out=[]
    for si,s in enumerate(b['segments']):
        for _,t in pieces(s,key): out+= [(w,si) for w in W(t)]
    return out
def cut(b,chs,key):
    segs=b['segments']; st=[(si,c['beforeLine'],c['wordIndex'],c.get('engOffset'),str(c['chapter'])) for si,s in enumerate(segs) for c in s.get('chapterStarts') or []]
    f=[x for x in st if x[4]==chs[0]]
    if not f: return None
    f=f[0]; after=next((x for x in st if x[:3]>f[:3] and x[4] not in chs),None)
    ids=[]
    for si,s in enumerate(segs):
        for l in s['greek']:
            for i,_ in enumerate(l['tokens']):
                if (si,l['n'],i)>=f[:3] and (after is None or (si,l['n'],i)<after[:3]): ids.append((si,f"{s['id'].split(':')[1]}{l['n']}{l.get('sub','')}.{i}"))
    words=[]
    if key=='english':
        for si,s in enumerate(segs):
            e=s.get('english') or {}
            if not e or si<f[0] or (after and si>after[0]): continue
            lo=f[3] if si==f[0] else 0; hi=after[3] if after and si==after[0] else len(e['text'])
            if lo<hi: words+=W(e['text'][lo:hi])
    else:
        for s in segs:
            for ch,t in pieces(s,key):
                if ch in chs: words+=W(t)
    return ids,words
def colcut(b,col,key):
    for si,s in enumerate(b['segments']):
        if s['id'].split(':')[1]==col:
            return [(si,f"{col}{l['n']}{l.get('sub','')}.{i}") for l in s['greek'] for i,_ in enumerate(l['tokens'])], [w for _,t in pieces(s,key) for w in W(t)]
TR={('Cat','edghill'):'english',('Cat','taylor'):'secondary',('Cat','owen'):'overlay:owen',('Int','edghill'):'english',('Int','taylor'):'secondary',('Int','owen'):'overlay:owen',
 ('APr','jenkinson'):'english',('APr','owen'):'secondary',('APo','mure'):'english',('APo','bouchier'):'secondary',('APo','owen'):'third',
 ('Top','pickard'):'english',('Top','owen'):'secondary',('SE','pickard'):'english',('SE','owen'):'secondary',('Poet','fyfe'):'english',('Poet','butcher'):'secondary',('EN','ross'):'secondary',('EN','peters'):'overlay:peters'}
def jobs():
    J=collections.defaultdict(list)
    def add(work,n,chs,col,key,files,srcs): J[(work,n)].append((chs,col,key,files,srcs))
    g=collections.defaultdict(list)
    for d in ('fable','ethics','topse','poetics'):
        for f in glob.glob(P+d+'/out/*.json'):
            m=re.match(r'(.+)-p(\d+)-(opus|fable)\.json',os.path.basename(f)); 
            if m: g[(d,m[1])].append((int(m[2]),f))
    seen=set()
    for (d,stem),fs in sorted(g.items()):
        fs=list({k:f for k,f in sorted(fs,reverse=True)}.values())
        if d=='fable':
            w,b,c,slot=stem.split('-')
            if w=='EN': continue          # the Rackham slot: left out
            add(w,int(b),[str(int(c))],None,'secondary' if slot=='ross' else 'english',fs,['12-11'])
        elif d=='poetics':
            _,c,t=stem.split('-'); add('Poet',1,[str(int(c))],None,TR['Poet',t],fs,['12-04','12-06','11-23','12-11'])
        else:
            m=re.match(r'([A-Za-z]+)(\d+)-([\d-]+)-(\w+)$',stem)
            add(m[1],int(m[2]),[str(int(c)) for c in m[3].split('-')],None,TR[m[1],m[4]],fs,['11-23','12-04','12-06','12-11'])
    for f in sorted(glob.glob(P+'organon/merged/*.json')):
        st=os.path.basename(f)[:-5]; m=re.match(r'([A-Za-z]+)(\d*)-(\w+)-(\w+)$',st)
        add(m[1],int(m[2] or 1),None,m[3],TR[m[1],m[4]],[f],['11-23','12-04','12-06','12-11'])
    return J
def run(a):
    (work,n),items=a; rep=[]; out=collections.defaultdict(dict)
    nb=book(DIST,work,n)
    if not nb: return work,n,[('no current book',)]
    gid={}
    for si,s in enumerate(nb['segments']):
        for l in s['greek']:
            for i,_ in enumerate(l['tokens']): gid[f"{s['id'].split(':')[1]}{l['n']}{l.get('sub','')}.{i}"]=(si,f"{s['column']}|{l['n']}{l.get('sub','')}|{i}")
    fl={}
    for chs,col,key,files,srcs in items:
        units=[u for f in files for u in json.load(open(f))['units']]
        ug={g for u in units for g in u['g']}; mx=max([x for u in units for k in ('lit','loose','sup') for x in u.get(k,[])],default=-1)
        best=None
        for sname in srcs:
            b=book(SRC[sname],work,n)
            c=b and (cut(b,chs,key) if chs else colcut(b,col,key))
            if not c or mx>=len(c[1]): continue
            ids={i for _,i in c[0]}; cov=len(ug&ids)/max(1,len(ug|ids))
            # anchors of the published level file made from this run
            lv=f"{SRC['12-11']}/{work}/level/book-{n:02d}.json"; ok=tot=0
            if os.path.exists(lv) and srcs!=['12-11']:
                if (lv) not in _b: _b[lv]=json.load(open(lv))
                an={f"{x[0]}{x[1]}.{x[2]}":x[5] for x in _b[lv]['t'].get(key,{'a':[]})['a']}
                for u in units:
                    if u['g'][0] in an and u['lit']: tot+=1; ok+= c[1][min(u['lit'])].lower()==an[u['g'][0]].lower()
            sc=(ok/tot if tot else 1)*cov
            if best is None or sc>best[0]: best=(sc,sname,c,ok,tot,cov)
            if sc>.995: break
        if not best: rep.append((work,n,chs or col,key,'NOCUT')); continue
        rep.append((work,n,chs or col,key,round(best[0],3),best[1],best[3],best[4],round(best[5],3)))
        if best[0]<.9: continue
        if key not in fl: fl[key]=flat(nb,key)
        F=fl[key]; words=best[2][1]
        sis=[gid[g][0] for g in ug if g in gid]
        if not sis or not F: continue
        lo,hi=min(sis)-1,max(sis)+1
        win=[j for j,r in enumerate(F) if lo<=r[1]<=hi]
        mp={}
        for blk in difflib.SequenceMatcher(a=[w.lower() for w in words],b=[F[j][0].lower() for j in win],autojunk=False).get_matching_blocks():
            for k in range(blk.size): mp[blk.a+k]=win[blk.b+k]
        for u in units:
            lit=[mp[x] for x in u['lit'] if x in mp]; loose=[mp[x] for x in u.get('loose',[]) if x in mp]
            for g in u['g']:
                if g in gid: out[key][gid[g][1]]=[lit,loose]
    if work=='EN':
        wl=json.load(open(f'{DIST}/EN/word-links/ostwald-{n:02d}.json')); F=flat(nb,'third'); byc=collections.defaultdict(list); j=0
        for s in nb['segments']:
            for ch,t in pieces(s,'third'):
                for w in W(t): byc[ch].append(j); j+=1
        bad=t=0
        for g in wl['groups']:
            js=[x for c in g['chapters'] for x in byc[c]]
            for gr,lit,loose,sup in g['units']:
                for i,w in lit: t+=1; bad+=F[js[i]][0].replace("’","'")!=w.replace("’","'")
                for ln,i,form in gr:
                    m=re.match(r'(\d+[ab])(\d+\w*)',ln)
                    out['third'][f'{m[1]}|{m[2]}|{i}']=[[js[x] for x,_ in lit],[js[x] for x,_ in loose]]
        rep.append(('EN',n,'ostwald','third',1-bad/t,'wordlinks',bad,t,1))
    os.makedirs('yard',exist_ok=True); json.dump(out,open(f'yard/{work}-{n}.json','w'))
    return work,n,rep
if __name__=='__main__':
    J=jobs(); 
    with Pool(4) as p: res=p.map(run,sorted(J.items(),key=lambda x:-len(x[1])),chunksize=1)
    rows=[r for _,_,rp in res for r in rp]; json.dump(rows,open('yard-report.json','w'))
    bad=[r for r in rows if len(r)<6 or r[4]<.98]; print(len(rows),'chapters;',len(bad),'below .98'); print(*bad[:40],sep='\n')
