import json,sys,pathlib
S=pathlib.Path(__import__('os').environ['DEBATES_SCRATCH']); b=S/'blind'/sys.argv[1]
src={w['id']:w for w in json.load(open(b/'answers.json'))}
for w in json.load(open(b/'works.json')):
    i=w['id']; f=next(p for r in sys.argv[2] for p in [S/'rec'/r/'works'/f'{i}.json'] if p.exists()); first=json.load(open(f)); sec=src[i]
    print('\n###',i)
    for k,(p,a) in enumerate(zip(first['positions'],sec['answers'])): print(f" Q{k} {p['question']}\n   1: {p['claim'][:330]}\n   2: {str(a['answer'])[:420]}")
    en=[l for l in first['links'] if l['stance']!='mentions'][:8]
    for l,e in zip(en,sec.get('engages',[])): print(f"   E {l['cites'][:50]} | 1:{l['stance']} | 2:{e['stance']} ({str(e.get('who'))[:30]})")
