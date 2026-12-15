"""Score round-3 rulings against answer-key.json.
Usage: python3 score.py db-snapshot.json   (snapshot: {id: {choice, word?, text?}} from db_list round3)
Word positions follow the page: non-space tokens of the case's English segments, markers skipped;
a marker's position is the index of the word right after it."""
import json, re, sys, collections
here = __file__.rsplit("/", 1)[0] or "."
R = json.load(open(sys.argv[1]))
K = json.load(open(here + "/answer-key.json"))
D = {d["id"]: d for d in json.loads(re.search(r"const D = (\[.*?\]);\n", open(here + "/index.v4.html").read(), re.S).group(1))}
assert set(K) == set(D), "key and page cases differ"
missing = [i for i in R if i not in K]
assert not missing, f"rulings for unknown cases: {missing}"

def marks(d):
    i, out, words = 0, {}, []
    for s in d["seg"]:
        if "m" in s: out[s["m"]] = i
        else:
            for w in s["t"].split(): words.append(w); i += 1
    return out, words

rows = []
for cid, r in sorted(R.items()):
    k, d = K[cid], D[cid]
    m, words = marks(d)
    if r["choice"] == "neither":
        assert words[r["word"]] == r["text"], f"{cid}: word {r['word']} is {words[r['word']]!r}, db says {r['text']!r}"
    if k["type"] == "check":
        res = "right" if r["choice"] == "A" else "wrong"
        dm = r["word"] - m["A"] if r["choice"] == "neither" else None
        rows.append(dict(id=cid, type="check", genre=k["genre"], tr=k["translation"], res=res, d_method=dm, d_other=None))
        continue
    meth, oth = k["method"], ("B" if k["method"] == "A" else "A")
    if r["choice"] == meth: res = "method"
    elif r["choice"] == oth: res = "other"
    elif r["choice"] == "both": res = "both"
    else: res = "neither"
    dm = r["word"] - m[meth] if res == "neither" else None
    do = r["word"] - m[oth] if res == "neither" else None
    rows.append(dict(id=cid, type=k["type"], genre=k["genre"], tr=k["translation"], res=res, d_method=dm, d_other=do,
                     flags=k.get("flags", [])))

def table(field):
    T = collections.defaultdict(collections.Counter)
    for x in rows: T[x[field]][x["res"]] += 1
    cols = ["method", "other", "both", "neither", "right", "wrong"]
    print(f"\nby {field}:".ljust(22) + "".join(c.rjust(9) for c in cols) + "    n")
    for g, c in sorted(T.items()):
        print(f"  {g}".ljust(22) + "".join(str(c[x] or "").rjust(9) for x in cols) + f"{sum(c.values()):5}")

print(f"{len(R)} ruled of {len(K)}")
table("type"); table("genre"); table("tr")
print("\nNeither / wrong-check cases (tapped minus marker, in words; + = later):")
for x in rows:
    if x["d_method"] is not None:
        print(f"  {x['id']:14} {x['type']:9} {x['tr']:14} method/current {x['d_method']:+4}" +
              (f"   other {x['d_other']:+4}" if x["d_other"] is not None else ""))
json.dump(rows, open(here + "/score-rows.json", "w"), indent=1, ensure_ascii=False)
