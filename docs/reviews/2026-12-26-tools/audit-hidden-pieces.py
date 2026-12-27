import json,glob,re,os,yaml
D='build/dist/'; n=0; bad=[]
for p in sorted(glob.glob(D+'*/book-*.json')):
    b=json.load(open(p))
    if b.get('turnFlow'): print('turnflow',p); continue
    for s in b['segments']:
        st=sorted(s.get('chapterStarts') or [],key=lambda c:(c['beforeLine'],c.get('wordIndex',0)))
        ch={c['chapter'] for c in st}
        g=[l['n'] for l in s['greek']]
        if st:
            f=st[0]; idx=g.index(f['beforeLine']) if f['beforeLine'] in g else next((i for i,x in enumerate(g) if x>f['beforeLine']),len(g))
            nullblock=idx>0 or f.get('wordIndex',0)>0 or f['engOffset']>0
        else: nullblock=True
        slots={'secondary':s.get('secondary') or s.get('ross'),'third':s.get('third'),**(s.get('overlays') or {})}
        for name,ps in slots.items():
            ps=ps or []; shown=set()
            if nullblock:
                c=next((i for i,x in enumerate(ps) if x.get('cont')),None)
                if c is None: c=next((i for i,x in enumerate(ps) if x['chapter'] not in ch),None)
                if c is not None: shown.add(c)
            for k in ch:
                c=next((i for i,x in enumerate(ps) if not x.get('cont') and x['chapter']==k),None)
                if c is not None: shown.add(c)
            for i,x in enumerate(ps):
                n+=1
                if i not in shown and x['text'].strip(): bad.append((p[11:],s['id'],name,x['chapter'],x.get('cont'),len(x['text'].split()),x['text'][:50]))
print('pieces',n,'not shown',len(bad)); [print(x) for x in bad]
