import sys,json,re,os,io,contextlib,tempfile,pathlib,collections
W=sys.argv[1:]; sys.path.insert(0,'.')
from aristotle_pipeline import config
tmp=pathlib.Path(tempfile.mkdtemp()); 
import aristotle_pipeline.stage1_archive as A, aristotle_pipeline.stage1_english,aristotle_pipeline.stage1_greek,aristotle_pipeline.stage1_ostwald,aristotle_pipeline.stage1_ross
import aristotle_pipeline.__main__ as M
import aristotle_pipeline as pkg
(tmp/'stage1').mkdir()
for m in list(sys.modules.values()):
    if getattr(m,'__name__','').startswith('aristotle_pipeline') and hasattr(m,'BUILD_DIR'): m.BUILD_DIR=tmp
log=[]; cur=[None]
of,ow,oa,oc=A._find_phrase,A._find_whole,A.anchor_places,A._column_starts
def short(text,phrase,off):
    ws=phrase.split(); k=len(ws)
    while k and not re.match(r'\s+'.join(re.escape(w) for w in ws[:k]),text[off:]): k-=1
    pat=r'\s+'.join(re.escape(w) for w in ws[:k]); m=re.match(pat,text[off:])
    return 'words %d/%d'%(k,len(ws)),'times',len(re.findall(pat,text)),'atEnd' if not text[off+m.end():].strip() else 'MID'
def pre(text,off): return off>0 and text[off-1].isalpha() and text[off].isalpha()
def fp(text,phrase):
    off=of(text,phrase)
    if off>=0:
        cnt['anchors']+=1
        if text.find(phrase)<0 and ow(text,phrase)<0: log.append((cur[0],'SHORT',phrase,repr(text[off:off+len(phrase)+12]),*short(text,phrase,off)))
        if pre(text,off): log.append((cur[0],'INWORD',phrase,text[off-12:off+30]))
        e=off+len(phrase)
        if text.find(phrase)==off and e<len(text) and text[e].isalpha() and phrase[-1].isalpha(): log.append((cur[0],'ENDINWORD',phrase,text[off:e+10]))
    return off
def fw(text,phrase):
    off=ow(text,phrase)
    if off>=0 and pre(text,off): log.append((cur[0],'INWORD',phrase,text[off-12:off+30]))
    if off>=0: cnt['whole']+=1
    return off
def ap(rel,prose):
    pl=oa(rel,prose); cnt['places']+=len(pl)
    if not pl: log.append((cur[0],'EMPTY',rel))
    for k,off,c,n in pl:
        if pre(prose[k],off): log.append((cur[0],'INWORD-place',f'{c}{n}',prose[k][off-12:off+30]))
    return pl
def cs(rel,prose,*a,**k):
    am,br=oc(rel,prose,*a,**k); cnt['breaks']+=len(br)
    for key,v in am.items():
        kk=tuple(int(x) for x in key.split(':'))
        for x in v['anchors']:
            if pre(prose[kk],x['offset']): log.append((cur[0],'INWORD-break',x['citation'],prose[kk][x['offset']-12:x['offset']+30]))
    return am,br
A._find_phrase,A._find_whole,A.anchor_places,A._column_starts=fp,fw,ap,cs
for w in W:
    cur[0]=w; cnt=collections.Counter(); out=io.StringIO()
    try:
        with contextlib.redirect_stdout(out): M._stage1(config.Manifest.for_work(w, public=True))
    except BaseException as e: print(w,'ERR',type(e),e)
    un=[l.strip()[:200] for l in out.getvalue().splitlines() if 'unresolved' in l or 'outside' in l]
    print('OK',w,dict(cnt),*un,sep=' | ')
for l in log: print(*l,sep=' ¦ ')
