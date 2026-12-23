import sys,os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(__file__))+'/..']
import build, third_copy, re, difflib, collections
A,B=build.parse('en'),build.parse('la-en'); C=third_copy.third()
def w(s): 
    s=re.sub(r'\(\s*\d+\s*(?:[:;]\s*C?\s*[\d– -]+)?\)','',s); return re.findall(r"[a-z]+|\d+",s.lower().replace('’','').replace("'",''))
def txt(T,n): return '\n\n'.join(x[1] for x in T.get(n,[]))
if __name__=='__main__':
    rows=[]
    for n in build.LABELS:
        a,b,c=w(txt(A,n)),w(txt(B,n)),w(C.get(n,('',''))[1])
        r=lambda x,y: difflib.SequenceMatcher(None,x,y,autojunk=False).ratio() if x or y else 1
        rows.append((n,len(a),len(b),len(c),round(r(a,b),2),round(r(a,c),2),round(r(b,c),2)))
    bad=[x for x in rows if min(x[4:])<.9]; print(len(bad)); [print(x) for x in bad]
