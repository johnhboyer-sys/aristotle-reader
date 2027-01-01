import json,os,shutil,re,sys
S='/tmp/claude-0/s/179854040096/scratchpad/'; P=S+'prev/'; D=P+'build/dist/EN/'; os.makedirs(D+'level',exist_ok=True); V=S+'dev-dist/'
b=json.load(open(V+'EN/book-06.json'))
for s in b['segments']:
    s['english']={'text':'','notes':[],'markers':[],'bekker':[]}; s.pop('third',None); s['overlays']={k:v for k,v in s.get('overlays',{}).items() if k=='peters'}
json.dump(b,open(D+'book-06.json','w'),ensure_ascii=False)
l=json.load(open(V+'EN/level/book-06.json')); l['t']={k:v for k,v in l['t'].items() if k in('secondary','overlay:peters')}; json.dump(l,open(D+'level/book-06.json','w'))
json.dump({},open(D+'footnotes.json','w'))
for f in ('chapters.json','manifest.json'): shutil.copy(V+'EN/'+f,D+f)
sys.path.insert(0,'/home/user/aristotle-reader/pipeline'); from aristotle_pipeline.word_card import dress
raw=json.load(open(S+'an/EN.json')); ks={t['k'] for s in b['segments'] for g in s['greek'] for t in g.get('tokens',[]) if t.get('k')}
an={k:dress(k,raw[k],work='EN') for k in ks if k in raw}; json.dump(an,open(D+'analyses.json','w'),ensure_ascii=False)
need={q for es in an.values() for e in es for q in [*e['lsj'],*([e['page']] if e.get('page') else [])]}
for f in ('lemmata.json','lsj-heads.json'): j=json.load(open(V+f)); json.dump({k:v for k,v in j.items() if k in need},open(P+'build/dist/'+f,'w'),ensure_ascii=False)
json.dump(sorted(need),open(S+'need.json','w')); print(len(ks),'forms',len(need),'entries')
keep=P+'app/src/pages/[work]/book/[n].astro'
for r,ds,fs in os.walk(P+'app/src/pages'):
    for f in fs:
        if os.path.join(r,f)!=keep: os.remove(os.path.join(r,f))
t=open(keep).read(); i=t.index('  return WORKS.flatMap'); j=t.index('\n}\n',i); open(keep,'w').write(t[:i]+"  return [{ params: { work: 'EN', n: '6' } }];"+t[j:])
w=P+'shared/lib/works.ts'; t=open(w).read(); i=t.index("    id: 'EN'"); j=t.index("    id: 'EE'"); e,n=re.subn(r"\n\s*\{ id: '(rackham|ostwald)'[^\n]*",'',t[i:j]); print('translations cut',n); open(w,'w').write(t[:i]+e+t[j:])
open(P+'app/src/components/Pwa.astro','w').write('')
c=P+'app/astro.config.mjs'; t=open(c).read(); assert "    sitemap(),\n" in t; open(c,'w').write(t.replace("    sitemap(),\n",""))
