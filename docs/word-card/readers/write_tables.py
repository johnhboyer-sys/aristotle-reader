import json
S='/tmp/claude-0/s/179854040096/scratchpad/';P='/home/user/aristotle-reader/pipeline/aristotle_pipeline/'
a=json.load(open(S+'all.json'));o=json.load(open(S+'order.json'));A=json.load(open(S+'allan.json'))
a['pla/ths']='(name) Plates, father of Pamphile of Cos'; a['pu/rra']='(name) Pyrrha, a town on Lesbos'
F=lambda k:k.split(' ')[-1]      # 'EN filh/sei': for that work alone
o={k:l for k,l in o.items() if F(k) in A and any(e['lemma']==l for e in A[F(k)]) and (' ' in k or A[k][0]['lemma']!=l)}
json.dump(a,open(S+'all.json','w'),ensure_ascii=False);json.dump(o,open(S+'order.json','w'),ensure_ascii=False)
for f,d in (('word_definitions.json',a),('reading_order.json',o)): open(P+f,'w').write('{\n'+',\n'.join(f'{json.dumps(k)}: {json.dumps(d[k],ensure_ascii=False)}' for k in sorted(d))+'\n}\n'); print(f,len(d))
