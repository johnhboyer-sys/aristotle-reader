import json, collections, sys
keys = ["Top-pickard","SE-pickard","Poet-fyfe","Top-owen","SE-owen","EN-peters","Poet-butcher"]
def stats(rows):
    n = len(rows); c = collections.Counter(r.get("class", "x") for r in rows)
    ag = c["same"]+c["near"]
    sc = sum(1 for r in rows if r.get("same_clause") or r.get("class") == "same")
    return dict(n=n, same=c["same"], near=c["near"], differs=c["differs"], agree=ag, pct=round(100*ag/n, 1) if n else None,
                same_clause=sc, sc_pct=round(100*sc/n, 1) if n else None, exact=c["same"], exact_pct=round(100*c["same"]/n, 1) if n else None)
out = {}
for k in keys:
    rows = json.load(open(f"out/{k}.json"))
    ex = [r for r in rows if "class" in r]
    skipped = collections.Counter(r.get("status") for r in rows if "class" not in r)
    o = dict(ticks=len(rows), examined=len(ex), skipped=dict(skipped))
    o["all"] = stats(ex)
    o["real"] = stats([r for r in ex if r["real"]])
    o["interp"] = stats([r for r in ex if not r["real"]])
    o["not_first"] = stats([r for r in ex if not r["first_line"]])
    o["first"] = stats([r for r in ex if r["first_line"]])
    o["clean_notfirst"] = stats([r for r in ex if not r["first_line"] and not r["weak"] and not r["partial_line"]])
    o["clean_notfirst_real"] = stats([r for r in ex if not r["first_line"] and not r["weak"] and not r["partial_line"] and r["real"]])
    o["weak"] = sum(r["weak"] for r in ex); o["partial"] = sum(r["partial_line"] for r in ex)
    out[k] = o
    print(k, json.dumps({x: o[x] for x in ("ticks", "examined", "skipped", "weak", "partial")}))
    for x in ("all", "real", "interp", "not_first", "first", "clean_notfirst", "clean_notfirst_real"): print("   ", x, o[x])
json.dump(out, open("summary_o.json", "w"), indent=1)
