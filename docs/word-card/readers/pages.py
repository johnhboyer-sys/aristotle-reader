# Lexicon headwords that lose every use, or gain a first one, when the order changes: python3 pages.py <reader>
import json,sys,collections; r=sys.argv[1]; S='/tmp/claude-0/s/179854040096/scratchpad/'
import glob
if r=='aristotle': tok=json.load(open(S+'tok.json')); A=json.load(open(S+'allan.json')); O=json.load(open('/home/user/aristotle-reader/pipeline/aristotle_pipeline/reading_order.json'))
else:
    d=json.load(open(S+f'other/out/{r}/data.json')); tok,A=d['tok'],d['A']; O=json.load(open(glob.glob('/home/user/'+dict(plato='plato-reader',homer='homer-reader',plays='greek-plays')[r]+'/pipeline/*/reading_order.json')[0]))
b=collections.Counter(); a=collections.Counter(); ch=0
for k,n in tok.items():
    if A.get(k): o=A[k][0]['lemma']; w=O.get(k,o); b[o]+=n; a[w]+=n; ch+=n*(o!=w)
lost=[l for l in b if not a[l]]; new=[l for l in a if not b[l]]
print(r,'words',sum(tok.values()),'changed',ch,'| pages lost',len(lost),'gained',len(new),'| biggest lost',sorted(((b[l],l) for l in lost),reverse=True)[:6])
