# What a reader meets: per form in each work, weighted by running words where book tokens are at hand (EN VI) else by forms.
import json,re,collections,glob
rows=json.load(open('rows.json')); T=[r for r in rows if r[3].strip()]
tail=re.compile(r"\b(of|or|for|the|a|an|to|in|on|at|by|with|from|and|as|be|into|belonging|like|fit|one|who|which|that|made|suited|than|not|very|being|having|any|its|his|her|their|is|are|under|upon|between|concerning|against)\W*$",re.I)
b=sorted([r for r in T if tail.search(r[3])],reverse=True)
print('end on a dangling word',len(b)); print([ (r[0],r[1],r[3]) for r in b][:150])
F=re.compile(r"[\u0370-\u03ff\u1f00-\u1fff]")
g=sorted([r for r in T if F.search(r[3])],reverse=True); print('Greek inside',len(g),[(r[0],r[1],r[3]) for r in g][:60])
one=sorted([r for r in T if len(r[3])<=3],reverse=True); print('<=3 letters',len(one),[(r[0],r[1],r[3]) for r in one][:60])
tot=collections.Counter()
for f in glob.glob('an/*.json'):
    for k,es in json.load(open(f)).items():
        tot['forms']+=1
        if es and not any(a['gloss'].strip() for a in es): tot['name' if any(a['lemma'][0]=='*' for a in es) else 'blank']+=1
print(tot)
