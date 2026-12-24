"""The De Interpretatione 13 table in level-shift.json: each phrase of the old text, read across the columns, to its own column.
usage (repo root), after level.py --record: python3 docs/english-sweep/text-faults/table.py <old.json> <new.json>"""
import json,re,sys
W=re.compile(r"[A-Za-z’'-]+")
O=[w.lower() for w in W.findall(json.load(open(sys.argv[1]))['int-edghill|part|False']['1:13'])];N=[w.lower() for w in W.findall(json.load(open(sys.argv[2]))['int-edghill|part|False']['1:13'])]
old='A|B|A1:it may be|B1:it cannot be|A2:it is contingent|B2:it is not contingent|A3:it is not impossible|B3:it is impossible that it|A3r:that it should be|B3r:should be|A4:it is not necessary|B4:it is necessary that it|A4r:that it should be|B4r:should not be|C|D|C1:it may not be|D1:it cannot not be|C2:it is contingent that it|D2:it is not contingent that|C2r:should not be|D2r:it should not be|C3:it is not impossible|D3:it is impossible that it|C3r:that it should not be|D3r:should not be|C4:it is not necessary that|D4:it is necessary that it|C4r:it should not be|D4r:should be'.split('|')
seg={};i=O.index('table')+1;st=[]
for x in old:
    k,_,t=x.partition(':'); t=(t or k).lower().split(); assert O[i:i+len(t)]==t,(x,O[i:i+6]); seg[k]=(i,t); st.append(k); i+=len(t)
end=i; j=N.index('table')+1; new={}
order=[z for L in 'ABCD' for z in (L,L+'1',L+'2',L+'2r',L+'3',L+'3r',L+'4',L+'4r') if z in seg]
for k in order:
    t=seg[k][1]; assert N[j:j+len(t)]==t,(k,N[j:j+6]); new[k]=j; j+=len(t)
assert j==end
p='docs/english-sweep/text-faults/level-shift.json';D=json.load(open(p));c=D['translations']['int-edghill']['chapters']['1:13']
lo,hi=O.index('table')+1,end
keep=[r for r in c['runs'] if r[1]<=lo or r[0]>=hi]; mid=[r for r in c['runs'] if not(r[1]<=lo or r[0]>=hi)]; assert all(lo<=r[0] and r[1]<=hi for r in mid),mid
c['runs']=sorted(keep+[[seg[k][0],seg[k][0]+len(seg[k][1]),new[k],new[k]+len(seg[k][1]),seg[k][1]] for k in st])
c['by hand']='The table was read across its columns; each phrase is sent to its own column.'
open(p,'w').write(json.dumps(D,ensure_ascii=False,indent=1)+'\n'); print(len(keep),len(mid),c['was'],c['now'])
