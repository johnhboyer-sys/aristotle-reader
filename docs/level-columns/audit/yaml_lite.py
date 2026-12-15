import re
def load_anchors(path):
    out=[]; cur=None
    for ln in open(path, encoding="utf-8"):
        m=re.match(r'\s*-\s*bekker:\s*"?([^"\n]+?)"?\s*$', ln)
        if m: cur={"bekker":m.group(1)}; out.append(cur); continue
        m=re.match(r'\s*at:\s*(.*)$', ln)
        if m and cur is not None:
            v=m.group(1).strip()
            if v[:1]=='"' and v[-1:]=='"': v=v[1:-1].replace('\\"','"').replace('\\\\','\\')
            elif v[:1]=="'" and v[-1:]=="'": v=v[1:-1].replace("''","'")
            cur["at"]=v
    return out
