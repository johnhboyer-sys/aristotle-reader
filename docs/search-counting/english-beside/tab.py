import json,sys,collections
R=json.load(open(sys.argv[1])); r=[x for x in R if 'none' not in x]
print(len(R),'drawn;',collections.Counter(x.get('none','judged') for x in R))
def line(name,x,c='3'):
    if not x: return
    A=[y['A'+c] for y in x]; B=[y['B'+c] or y['A'+c] for y in x]; cov=sum(y['B'+c] is not None for y in x)
    f=lambda Z:(sum(z['in']==1 for z in Z),sum(z['in']==-1 for z in Z))
    med=lambda Z:sorted(z.get('d',999) for z in Z)[len(Z)//2]; p90=lambda Z:sorted(z.get('d',999) for z in Z)[int(len(Z)*.9)]
    fixed=sum(a['in']!=1 and b['in']==1 for a,b in zip(A,B)); broke=sum(a['in']==1 and b['in']!=1 for a,b in zip(A,B))
    print(f"{name:28} n={len(x):6} A in {f(A)[0]/len(x):6.1%} (unloc {f(A)[1]}) med {med(A):4} p90 {p90(A):5} | B in {f(B)[0]/len(x):6.1%} (unloc {f(B)[1]}) med {med(B):4} p90 {p90(B):5} | B used {cov/len(x):.0%} fixed {fixed} broke {broke}")
# An `all` run measures three lines alone.
for c in (c for c in '31' if any('A'+c in x for x in r)):
    print('context',c); line('all',r,c)
    for k in sorted({x['src'] for x in r}): line('src '+k,[x for x in r if x['src']==k],c)
    for g in range(5): line(f'lines after tick {g}',[x for x in r if x['tickgap']==g],c)
    line('reordered (inv>=.4)',[x for x in r if x['inv']>=.4],c); line('column edge',[x for x in r if x['edge']],c); line('moved column',[x for x in r if x['moved']],c); line('literal only',[x for x in r if x['lit']],c)
if len(sys.argv)>2:
    for k in sorted({(x['w'],x['t']) for x in r}): line(' '.join(k),[x for x in r if (x['w'],x['t'])==k])
