"""R5 lines by the number of closing words, and how often a reader found the fraction bad. python3 -I r5count.py OUT_PREFIX"""
import json,os,re,sys,unicodedata
H=os.path.dirname(os.path.abspath(__file__)); POST={"δε","γαρ","μεν","ουν","τε","γε","δη","αρα","τοινυν","μεντοι","αν","που","δητα","τοι","γουν","δηπου"}
norm=lambda t:re.sub("[^α-ω]","","".join(c for c in unicodedata.normalize("NFD",t.lower()) if not unicodedata.combining(c)))
STOP=re.compile("[)\\]>»”’\"]*\\s*[.\u00b7\u0387;\u037e]")
tot=[0,0]
for K in('DA','GC','Mete'):
    F={}
    for f in os.listdir(f'{H}/{K}'):
        if f.startswith('first-'): F.update({x['n']:x for x in json.load(open(f'{H}/{K}/{f}'))})
    big=[];small=0
    for r in json.load(open(f'{H}/{K}/result.json')):
        if r['rule']!='R5': continue
        m=STOP.search(r['greek']); head=[w for w in (r['greek'][:m.start()] if m else r['greek']).split() if norm(w) and norm(w) not in POST]
        if len(head)<=2: small+=1; continue
        x=F[r['n']]; obj=[v for v in 'ab' if x[v].get('objection')]; big.append((r['n'],len(head),'better '+str(r['better']['i']-r['i'])+' '+r['better']['w'] if r['better'] else '-','objected: '+''.join(obj)))
    tot[0]+=len(big); tot[1]+=sum(b[2]!="-" or len(b[3])>10 for b in big)
    print(K,'R5: one or two closing words',small,'; three or four',len(big),'; found bad',sum(b[2]!='-' or len(b[3])>10 for b in big)); [print('  ',*b) for b in big]
json.dump(dict(lines=tot[0],bad=tot[1]),open(f'{H}/r5.json','w'))
