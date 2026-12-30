import sys,json,re
sys.path.insert(0,'/home/user/aristotle-reader/pipeline'); from aristotle_pipeline.word_card import fault
S='/tmp/claude-0/s/179854040096/scratchpad/other/out/'; r,f=sys.argv[1:3]; d=json.load(open(f'{S}{r}/data.json'))['gloss']; seen={}; bad=0; sheet=[l.split('\t')[0] for l in open(f.replace('new-','defs-')) if '\t×' in l]
for i,l in enumerate(open(f),1):
    p=l.rstrip('\n').split('\t'); w=''
    if len(p)!=2: w='not two columns'
    elif p[0] not in d: w='unknown lemma'
    elif p[0] in seen: w='twice'
    elif len(p[1])>64: w=f'{len(p[1])} characters'
    else: w=fault(*p)
    if w: bad+=1; print(i,l.strip()[:90],'<-',w)
    seen[p[0]]=1
broken=[l for l in sheet if l not in seen and fault(l,d[l][0][0])]
print(len(seen),'lines,',bad,'faults;',len(broken),'broken words on the sheet still without a line:',' '.join(broken[:60]))
