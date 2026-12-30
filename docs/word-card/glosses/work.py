import json,re
R=json.load(open('rank.json')); F=R['front']; A=R['any']; G=R['gloss']; B=R['blank']
done=dict(l.rstrip('\n').split('\t') for l in open('glosses.txt'))
gk=re.compile(r"[\u0370-\u03ff\u1f00-\u1fff]")
stop=set('of the for a an to in on at by with from or and be is as it that who which one'.split())
name=lambda l:l.startswith('*') or not l
top=[l for l in sorted(F,key=lambda l:-F[l]) if not name(l)][:1000]
g=lambda l:G[l][0][0]
def why(l):
    x=g(l).strip()
    if not x: return 'blank' if B.get(l) else ''
    if gk.search(x): return 'greek'
    w=re.findall('[a-z]+',x.lower())
    if not w or all(i in stop for i in w): return 'little'
    if re.search(r"\b(a|an|the)\W*$",x) or re.search(r"[^\x00-\x7f\u02bc\u2019\u2018\u201c\u201d\u00c0-\u024f]",x): return 'cut'
    return ''
broken=[l for l in A if not name(l) and why(l)]
print('top',len(top),'broken',len(broken),{k:sum(why(l)==k for l in broken) for k in('blank','greek','little','cut')},'broken in top',len(set(top)&set(broken)))
rest=sorted(set(broken)-set(top)-set(done),key=lambda l:-A[l])
todo=[l for l in top if l not in done]; print('to write: top',len(todo),'rest',len(rest))
json.dump({'top':todo,'rest':rest,'why':{l:why(l) for l in set(top)|set(broken)}},open('work.json','w'))
print(' | '.join(f"{l} {g(l) or '∅'}" for l in todo))
