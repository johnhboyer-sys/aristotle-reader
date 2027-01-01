import json,glob,sys,os,subprocess,collections
S='/tmp/claude-0/s/179854040096/scratchpad/'; r=sys.argv[1]
repo,pkg={'plato':('plato-reader','plato_pipeline'),'homer':('homer-reader','homer_pipeline'),'plays':('greek-plays','drama_pipeline')}[r]
P=f'/home/user/{repo}/pipeline/{pkg}/'; O=f'{S}other/out/{r}/'
d=json.load(open(O+'data.json')); defs={}
for f in ('new-1','new-2','new-gaps','new-names-1','new-names-2','hidden-defs','fixes','new-rare-1','new-rare-2'):
    if os.path.exists(O+f+'.txt'):
        for l in open(O+f+'.txt'):
            if l.strip(): k,g=l.rstrip('\n').split('\t'); defs[k]=g
order=json.load(open(O+'order-final.json'))
if os.path.exists(O+'order-fixes.json'): order.update(json.load(open(O+'order-fixes.json')))
if os.path.exists(O+'hidden-order.txt'): order.update(l.rstrip('\n').split('\t') for l in open(O+'hidden-order.txt') if l.strip())
A=d['A']; F=lambda k:k.split(' ')[-1]; order={k:l for k,l in order.items() if l and A.get(F(k)) and l in [e['lemma'] for e in A[F(k)]] and (' ' in k or A[k][0]['lemma']!=l)}
defs={k:g for k,g in defs.items() if k in d['gloss'] and g!=d['gloss'][k][0][0] or len(d['gloss'].get(k,[]))>1}
sys.path.insert(0,'/home/user/aristotle-reader/pipeline'); from aristotle_pipeline.word_card import fault
print('faulty',{k:g for k,g in defs.items() if fault(k,g)},'long',[k for k,g in defs.items() if len(g)>64])
for f,t in (('word_definitions.json',defs),('reading_order.json',order)): open(P+f,'w').write('{\n'+',\n'.join(f'{json.dumps(k)}: {json.dumps(t[k],ensure_ascii=False)}' for k in sorted(t))+'\n}\n'); print(f,len(t))
# apply to live data and measure
D=f'{S}other/dist/{r}'; os.makedirs(D,exist_ok=True)
for f in glob.glob(f'{S}other/{r}/*.json'):
    w=os.path.basename(f)[:-5]; os.makedirs(f'{D}/{w}',exist_ok=True); open(f'{D}/{w}/analyses.json','w').write(open(f).read())
env={**os.environ,'PYTHONPATH':f'/home/user/{repo}/pipeline'}
for c in ('check','apply','check'): x=subprocess.run([sys.executable,'-m',pkg+'.word_card',c,D],env=env,capture_output=True,text=True); print(c,x.returncode,x.stdout.strip().split('\n')[0],x.stderr[-600:])
tok=d['tok']; new={}
for f in glob.glob(D+'/*/analyses.json'): new.update(json.load(open(f)))
blank=lambda X:sum(tok[k] for k in tok if X.get(k) and not X[k][0]['gloss'].strip())
print('running words whose first card is blank',blank(A),'→',blank(new),'| first word changes',sum(tok[k] for k in tok if A.get(k) and A[k][0]['lemma']!=new[k][0]['lemma']),'| first definition changes',sum(tok[k] for k in tok if A.get(k) and A[k][0]['gloss']!=new[k][0]['gloss']),'of',sum(tok.values()))
print('still blank:',[(tok[k],k,new[k][0]['lemma']) for k in sorted(tok,key=lambda k:-tok[k]) if new.get(k) and not new[k][0]['gloss'].strip()][:14])
