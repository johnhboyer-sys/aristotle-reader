"""Refined line-start placement: spillover skip.  Wraps ../linestart/ls.py.
Rule: let a = earliest English word of L's first 3 linked content tokens (as ls.py).
Split English into phrases at punctuation (F.B) and before conjunction/relative words (CONJ).
Count in a's phrase the words linked ONLY to the previous Greek line (P) and ONLY to L (Lc).
If P > Lc the phrase completes the previous line's clause (spillover): move forward to the
first following phrase (within MAXSKIP words) with Lc >= P and Lc >= 1; new anchor = its first
word linked only to L (the phrase start is passed over if it links only to L-1). Then snap back
over function words exactly as ls.py. No spillover -> unchanged. Reorder flags unchanged."""
import sys
sys.path.insert(0,"/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/audit/linestart")
import ls
from ls import *
CONJ={"and","but","or","nor","which","who","whom","whose","whereas","while","since","because","if","when","where","whence","that","so","yet","than"}
MAXSKIP=30
PRE=1
_orig=ls.place_line
def phrase_bounds(F,q):
    s=q
    while s>0 and not F.B[s] and F.W[s].lower() not in CONJ and F.span[s-1][0]==F.span[s][0]: s-=1
    e=q
    while e+1<len(F.W) and not F.B[e+1] and F.W[e+1].lower() not in CONJ and F.span[e+1][0]==F.span[e][0]: e+=1
    return s,e
def counts(wline,s,e,ln,prev):
    P=Lc=0
    for q in range(s,e+1):
        w=wline.get(q,set())
        if w=={prev}: P+=1
        elif w=={ln}: Lc+=1
    return P,Lc
def place_line2(F,tokw,wline,toks,ln,prev_ln):
    r=_orig(F,tokw,wline,toks,ln,prev_ln)
    if r is None or not prev_ln: return r
    r["pos0"]=r["pos"]
    lt=toks.get(ln,[]); cs=content(lt,tokw); nt=sum(1 for g,w in lt if norm(w) not in POST)
    r["sup"]=(len(cs),nt)
    a=r["raw"]; s,e=phrase_bounds(F,a)
    P,Lc=counts(wline,s,e,ln,prev_ln)
    r["spill"]=False
    pre=sum(1 for x in range(s,a) if wline.get(x,set())=={prev_ln})
    if P>=3 and 2*Lc<P and pre>=PRE:
        q=e+1; new=None
        while q<len(F.W) and q-a<=MAXSKIP:
            s2,e2=phrase_bounds(F,q); P2,L2=counts(wline,s2,e2,ln,prev_ln)
            if L2>=P2 and L2>=1:
                new=next(x for x in range(s2,e2+1) if wline.get(x,set())=={ln}); break
            q=e2+1
        if new is not None:
            r["spill"]=True; r["raw0"]=a; r["raw"]=new; q=new; st=0
            while st<3 and not F.B[q] and q>0 and F.span[q-1][0]==F.span[q][0] and F.W[q-1].lower() in FUNC and (not wline.get(q-1) or wline[q-1]=={ln}):
                q-=1; st+=1
            r["pos"]=q
    return r
def install(): ls.place_line=place_line2
def uninstall(): ls.place_line=_orig
