import json,sys,shutil,pathlib
S=pathlib.Path(__import__('os').environ['DEBATES_SCRATCH']); out=S/'blind'/sys.argv[1]; (out/'txt').mkdir(parents=True,exist_ok=True)
L=[];Q=[]
for spec in sys.argv[2:]:
    r,i=spec.split('/'); w=json.load(open(S/'rec'/r/'works'/f'{i}.json'))
    shutil.copy(S/'rec'/r/'txt'/w['txt'],out/'txt'/w['txt'])
    L.append({k:w.get(k) for k in('id','author','title','year','container','read_extent','txt')})
    Q.append({'id':i,'questions':[p['question'] for p in w['positions']],'engages':[l['cites'] for l in w['links'] if l['stance']!='mentions'][:8]})
    print(i,len(w['positions']),w['read_extent'][:90]); print('   ',[p['question'] for p in w['positions']])
json.dump(L,open(out/'works.json','w'),ensure_ascii=False,indent=1); json.dump(Q,open(out/'QUESTIONS-open-second.json','w'),ensure_ascii=False,indent=1)
