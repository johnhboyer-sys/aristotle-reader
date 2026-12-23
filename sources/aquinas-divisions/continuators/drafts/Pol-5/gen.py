"""Builds Pol.json and Pol.notes.json from tree1.txt, tree2.txt, and notes.txt.
A broad line nests by the column of its "b"; any other line hangs on the last broad line, and nests by the column of its first bar."""
import json, os
H=os.path.dirname(os.path.abspath(__file__))
lec={p['k']:(p['lectio'],p['by']) for p in json.load(open(H+'/../../in/Pol.json'))}
out=[];broad=[];stack=[];tags={};cnt={}
for f in('tree1.txt','tree2.txt'):
    for ln in open(H+'/'+f,encoding='utf-8').read().split('\n'):
        if not ln.strip(): continue
        t=ln.strip()
        if t[0]=='~':
            k,v=t[1:].split(' ',1); assert k in('unsure','note'); out[-1][k]=v; continue
        x=[c.strip() for c in ln.split('|')]
        flag=x[0]
        use=broad if flag=='b' else stack
        ind=ln.index('b' if flag=='b' else '|')
        while use and use[-1][0]>=ind: use.pop()
        par=use[-1][1] if use else broad[-1][1] if flag!='b' and broad else 'W'
        c=cnt.setdefault(par,[0,0])
        if flag=='a': c[1]+=1; n=f'a{c[1]}'
        else: c[0]+=1; n=str(c[0])
        i=('P5:' if par=='W' else par+'.')+n
        use.append((ind,i))
        if flag=='b': stack=[]
        en,la,said,first=x[1:5]; ibi=x[5] if len(x)>5 and x[5] else None
        if len(x)>6: tags[x[6].lstrip('#')]=i
        d=dict(id=i,parent=par,en=en,la=la,said=said,first=first,ibi=ibi,lectio=lec[first][0],broad=flag=='b',by=lec[first][1])
        if flag=='a': d['arg']=True
        out.append(d)
json.dump(out,open(H+'/Pol.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
notes=[]
if os.path.exists(H+'/notes.txt'):
    for ln in open(H+'/notes.txt',encoding='utf-8'):
        if not ln.strip(): continue
        x=[c.strip() for c in ln.split('|')]
        d=dict(k=x[0],kind=x[1],la=x[2],note=x[3])
        if x[1]=='pointer': d['en']=x[4]; d['under']=tags[x[5].lstrip('#')]
        notes.append(d)
json.dump(notes,open(H+'/Pol.notes.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
