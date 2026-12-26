"""Greek units that light exactly the same two or more English words: usually one phrase cut in two.
  python3 -I docs/word-links/tools/same_english.py <build/dist> <book>"""
import collections, json, sys
for g in json.load(open(f"{sys.argv[1]}/EN/word-links/ostwald-{int(sys.argv[2]):02d}.json"))["groups"]:
    by = collections.defaultdict(list)
    for u in g["units"]:
        ws = sorted((n, w) for k in u[1:] for n, w in k)
        if len(ws) > 1: by[tuple(ws)].append(f"{u[0][0][0]}.{u[0][0][1]} " + " ".join(t for *_, t in u[0]))
    for ws, us in by.items():
        if len(us) > 1: print("-".join(g["chapters"]), " + ".join(us), "=", " ".join(w for _, w in ws))
