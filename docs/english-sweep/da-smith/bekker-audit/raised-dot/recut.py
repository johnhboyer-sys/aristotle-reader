import subprocess,sys,re,json,os,glob
from concurrent.futures import ThreadPoolExecutor
D='../dist-before';H='home/Developer/word-hover-cuts/';jobs=[]
def add(work,b,stem,chs,slot,lab,out): jobs.append([sys.executable,'-I','wh/cut.py',f'{D}/{work}/book-{b:02d}.json',f'{out}/{stem}.json','--chapters',*chs,'--slot',slot,'--translator',lab])
st=lambda d,suf:sorted({re.sub(suf,'',os.path.basename(f)) for f in glob.glob(d)})
for s in st('wh/topse/out/*-opus.json',r'-p\d+-opus\.json$'):
    m=re.fullmatch(r'(Top|SE)(\d+)-(\d+)-(owen|pickard)',s); add(m[1],int(m[2]),s,[str(int(m[3]))],{'owen':'ross','pickard':'english'}[m[4]],m[4],H+'top-se/cuts')
for s in st('wh/poetics/out/*-opus.json',r'-p\d+-opus\.json$'):
    m=re.fullmatch(r'Poet-(\d+)-(butcher|fyfe)',s); add('Poet',1,s,[str(int(m[1]))],{'butcher':'ross','fyfe':'english'}[m[2]],m[2],H+'poetics/cuts')
for s in st('wh/ethics/out/*-opus.json',r'-p\d+-opus\.json$'):
    m=re.fullmatch(r'EN(\d+)-([\d-]+)-(ross|peters)',s); add('EN',int(m[1]),s,[str(int(x)) for x in m[2].split('-')],m[3],m[3],H+'ethics-ross-peters')
for s in st('wh/out/en-*claude-opus-5-5.json',r'-p\d+-claude.*$'):
    m=re.fullmatch(r'en-(\d+)-([\d-]+)',s); add('EN',int(m[1]),s,m[2].split('-'),'third','Ostwald','wh/cuts')
def go(j):
    r=subprocess.run(j,capture_output=True,text=True); return (j[4],r.stderr[-200:]) if r.returncode else None
with ThreadPoolExecutor(6) as ex: bad=[x for x in ex.map(go,jobs) if x]
print(len(jobs),'cuts,',len(bad),'failed',bad[:5])
# every link must fall on a token and a word of its cut
def chk(cuts,outs,pat):
    tot=miss=wbad=0
    for f in glob.glob(cuts+'/*.json'):
        c=json.load(open(f));s=os.path.basename(f)[:-5];G={g for g,_ in c['greek']};U=[]
        for k in range(1,len(c['parts'])+1):
            p=f'{outs}/{s}-p{k}-{pat}.json'
            if os.path.exists(p): U+=json.load(open(p))['units']
            else: miss+=1
        got={g for u in U for g in u['g']}; mw=max((w for u in U for x in ('lit','loose','sup') for w in u[x]),default=0)
        tot+=1; wbad+= got!=G or mw>=len(c['words'])
        if got!=G or mw>=len(c['words']): print('  ',s,len(got-G),len(G-got),mw,len(c['words'])) if wbad<9 else 0
    print(cuts,tot,'cuts; parts without links',miss,'; cuts whose tokens or words disagree',wbad)
for a in ((H+'top-se/cuts','wh/topse/out','opus'),(H+'poetics/cuts','wh/poetics/out','opus'),(H+'ethics-ross-peters','wh/ethics/out','opus'),('wh/cuts','wh/out','claude-opus-5-5')): chk(*a)
