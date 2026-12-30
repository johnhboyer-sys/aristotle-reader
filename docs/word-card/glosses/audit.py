# The same audit on any reader's analyses: python3 audit.py <dir of analyses json>
import json,glob,re,sys,collections
gk=re.compile(r"[\u0370-\u03ff\u1f00-\u1fff]"); D={'attic','epic','doric','ionic','aeolic','homeric'}
stop=set('of or for a an the to be in'.split())
L={};F=collections.Counter();bad=collections.defaultdict(list);n=0;files=0
A={}
for f in glob.glob(sys.argv[1]+'/*.json'):
    files+=1; A.update(json.load(open(f)))
for k,es in A.items():
    if not es: continue
    n+=1
    for a in es: L.setdefault(a['lemma'],a['gloss'])
    if not any(a['gloss'].strip() for a in es): F['all blank'+(' (name)' if es[0]['lemma'].startswith('*') else '')]+=1
for l,g in L.items():
    if l.startswith('*'): continue
    g=g.strip(); w=re.findall('[a-z]+',g.lower())
    if not g: bad['blank'].append(l)
    elif gk.search(g): bad['greek'].append((l,g))
    elif w and all(x in stop for x in w) and l not in('e)n','h)/1','o(','o(1','h)=1','ga/r','ei)mi/'): bad['cut'].append((l,g))
def show(l): return [L.get(x,'—') for x in l]
print(sys.argv[1],'files',files,'forms',n,dict(F),{k:len(v) for k,v in bad.items()}); print('  cut:',bad['cut'][:9]); print('  greek:',bad['greek'][:5])
for f in ["yuxh=s","trei=s","h(me/ras","nou=n","u(/pnon","pa/sas","e)/th","a)/riston"]:
    if f in A: print('  ',f,[ (a['lemma'],a['gloss']) for a in A[f]][:1], end='')
print()
