# Forms in -σει that are a verb in one place and the dative of a noun in -σις in another: dative.py <reader>
import json,sys,re,unicodedata,collections; S='/tmp/claude-0/s/179854040096/scratchpad/'; sys.path.insert(0,S+'tools'); from ctx import index
r=sys.argv[1]; ix=index(r); import glob
if r=='aristotle': A=json.load(open(S+'allan.json')); O=json.load(open('/home/user/aristotle-reader/pipeline/aristotle_pipeline/reading_order.json'))
else: A=json.load(open(S+f'other/out/{r}/data.json'))['A']; O=json.load(open(glob.glob('/home/user/'+dict(plato='plato-reader',homer='homer-reader',plays='greek-plays')[r]+'/pipeline/*/reading_order.json')[0]))
ART=re.compile(r"(?:^|[\s(\[])(?:τῇ|τῆι|ἐν|σὺν|ξὺν|ταύτῃ|αὐτῇ|ἐπὶ|πρὸς|ἅμα|τε|τινι|πάσῃ|μιᾷ|οἰκείᾳ)\s+(?:\S+\s+){0,2}$")
n=0
for f,es in A.items():
    L=[e['lemma'] for e in es]
    if not re.search(r"(sei|cei|yei)$",f) or not any(re.search(r'(s|c|y)is\d?$',l) for l in L) or all(re.search(r'(s|c|y)is\d?$',l) for l in L): continue
    first=O.get(f,L[0]); noun=bool(re.search(r'(s|c|y)is\d?$',first)); by=collections.defaultdict(list)
    for w,x,t in ix.get(f,[]):
        i=x.find(t); by[w.split()[0]].append((bool(ART.search(x[:i])),x[max(0,i-34):i+len(t)+18],w))
    if noun: continue                       # opens on the noun already: a wrong one would be a bare future, listed below
    for w,l in by.items():
        if any(a for a,_,_ in l): n+=1; print(f"{f}\t{first}\t{w}\t{sum(a for a,_,_ in l)}/{len(l)}\t"+' || '.join(s for a,s,_ in l if a)[:200])
print('##',r,n)
