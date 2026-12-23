"""Every line of the pages given as two pictures of one size, the overlay and the scan alone, with the place of
each letter. Run with the Python that has OCR-overlay-proof.   strips.py TYPE.npz OUT SCANS..."""
import sys,json,os
from pathlib import Path
import numpy as np
from PIL import Image
from overlay_proof import cli,check,picture,typefit as tf
ty=tf.Type.load(Path(sys.argv[1])); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
for s in map(Path,sys.argv[3:]):
    cols=cli._columns([s],None,None,lambda *a:None,1,None,None,[],ty.ratio); D={}
    for col,here in check.check(cols,ty):
        for l in col:
            im=picture.line_images(l,here); lo,_=tf.span(l,(tf.PAD,l['P'].shape[1]-tf.PAD)); x0=max(0,lo-20); n=f"{l['page']}-{l['id']}"
            for k in('both','ink'): Image.fromarray(np.uint8(255*np.clip(im[k],0,1))).save(f'{out}/{n}-{k}.png')
            D[l['id']]=dict(text=l['text'],ch=[str(c) for c in l['ch']],x=[int(v)-x0 for v in l['xi']],
                flags=[dict(kind=f['kind'],has=f['has'],fits=f['fits'],i=int(f['i']),x=int(f['x'])-x0,by=round(float(f['by']),2)) for f in check.flags(l,here,all_kinds=True)])
    json.dump(D,open(f'{out}/{s.stem}.json','w'),ensure_ascii=False); print(s.stem,len(D),flush=True)
