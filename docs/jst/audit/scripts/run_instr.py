import sys, json, collections, pickle
from pathlib import Path
ROOT = Path("/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn")
SCR = Path("/private/tmp/claude-501/-Users-johnboyer-Developer-aristotle-reader/7651045c-d82a-4913-b41f-600727ddb95d/scratchpad/audit")
sys.path.insert(0, str(ROOT / "docs/jst/corrections"))
import build_ledger as B
B.OUT = SCR / "out"
LOG = []
class RC(collections.Counter):
    def __setitem__(self, k, v):
        if isinstance(k, str) and (k.startswith("skip") or k.startswith("number")):
            f = sys._getframe(1)
            loc = f.f_locals
            rec = {"reason": k, "func": f.f_code.co_name}
            try:
                win = loc.get("win")
                if win is None and f.f_back is not None:
                    win = f.f_back.f_locals.get("win")
                    if "ruled_li" in loc: rec["ruled_li_rs"] = sorted(loc["ruled_li"])
                P = loc.get("P"); V = loc.get("V")
                if win is not None:
                    rec["win"] = [w["id"] for w in win]
                if "u" in loc and isinstance(loc["u"], dict):
                    u = loc["u"]; rec["u"] = {kk: u.get(kk) for kk in ("text", "key", "lines", "parts")}
                for nm in ("i1","i2","j1","j2","i","j","lid"):
                    if nm in loc and isinstance(loc[nm], (int,str)): rec[nm] = loc[nm]
                if V is not None and P is not None:
                    i1 = loc.get("i1", loc.get("i")); i2 = loc.get("i2", (i1+1) if isinstance(i1,int) else None)
                    j1 = loc.get("j1", loc.get("j")); j2 = loc.get("j2", (j1+1) if isinstance(j1,int) else None)
                    if isinstance(i1,int) and isinstance(i2,int):
                        rec["V"] = [x["text"] for x in V[max(i1-3,0):i2+3]]; rec["Vspan"]=[x["text"] for x in V[i1:i2]]
                    if isinstance(j1,int) and isinstance(j2,int):
                        rec["P"] = [x["text"] for x in P[max(j1-3,0):j2+3]]; rec["Pspan"]=[x["text"] for x in P[j1:j2]]
                        rec["Plines"] = [P[j]["lines"] for j in range(j1,j2)] if j2>j1 else [P[j]["lines"] for j in (j1-1,j1) if 0<=j<len(P)]
                    rec["ruled_li"] = sorted(loc.get("ruled_li", [])) if loc.get("ruled_li") is not None else None
                    if "vruled" in loc and isinstance(i1,int) and isinstance(i2,int):
                        rec["vruled"] = [loc["vruled"](x) for x in range(i1, max(i2,i1+1)) if x < len(V)]
                if "r" in loc and isinstance(loc["r"], dict) and "id" in loc["r"]:
                    rec["rec"] = {kk: loc["r"].get(kk) for kk in ("id","vn","print","source")}
                if "row" in loc and isinstance(loc["row"], dict):
                    rec["row"] = {kk: loc["row"].get(kk) for kk in ("print_location","vn_reads","should_read","lines")}
            except Exception as e:
                rec["err"] = repr(e)
            LOG.append(rec)
        super().__setitem__(k, v)
B.collections.Counter = RC
ST = {"ruled": {}, "lines": {}, "vn": {}}
_ct = B.compare_tome
def ct(tome, vn, lines, ruled, *a, **k):
    ST["ruled"].update(ruled); ST["lines"][tome] = lines; ST["vn"][tome] = {"toks": vn.toks, "units": vn.units, "vt2tok": vn.vt2tok}
    return _ct(tome, vn, lines, ruled, *a, **k)
B.compare_tome = ct
_st = B.self_test
def st(rows, mis, vnb):
    ST["rows"] = [{k: v for k, v in r.items()} for r in rows]; ST["mis"] = [dict(r) for r in mis]
    return _st(rows, mis, vnb)
B.self_test = st
rc = B.main()
import pickle
pickle.dump(ST, open(SCR / "state.pkl", "wb"))
B.collections.Counter = collections.Counter
json.dump(LOG, open(SCR / "skiplog.json", "w"), ensure_ascii=False, default=str)
print("logged", len(LOG), "rc", rc)
