"""Build the Fable-vs-Opus judging page for six natural-philosophy chapters.

  python3 -I build.py        # writes page-out/index.html (gitignored)

Reads ../cuts/<stem>.json, ../out/<stem>-pK-fable.json and out/<stem>-pK-opus.json.
There is no reference reading here, so the page groups Greek tokens into regions: tokens
that either model put in the same unit fall in one region. A region where both models
made the same units with the same English is "same"; the rest are shown for judging.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent; FAB = HERE.parent
CHAPTERS = [("Phys-02-09-english", "Physics II.9"), ("Phys-04-02-english", "Physics IV.2"),
            ("Cael-01-04-english", "De Caelo I.4"), ("GC-02-02-english", "GC II.2"),
            ("Mete-04-08-english", "Meteorology IV.8"), ("DA-03-01-english", "De Anima III.1")]


def load(path):
    return [{k: sorted(u[k]) for k in ("g", "lit", "loose", "sup")} for u in json.loads(path.read_text())["units"]]


def chapter(stem, title):
    cut = json.loads((FAB / "cuts" / f"{stem}.json").read_text())
    form = {i: f for i, f in cut["greek"]}; order = {i: n for n, (i, _) in enumerate(cut["greek"])}
    runs = {"fable": [], "opus": []}
    for k in range(1, len(cut["parts"]) + 1):
        runs["fable"] += load(FAB / "out" / f"{stem}-p{k}-fable.json")
        runs["opus"] += load(HERE / "out" / f"{stem}-p{k}-opus.json")
    parent = {t: t for t in form}
    def find(t):
        while parent[t] != t: parent[t] = parent[parent[t]]; t = parent[t]
        return t
    for us in runs.values():
        for u in us:
            for t in u["g"][1:]: parent[find(t)] = find(u["g"][0])
    groups = {}
    for t in sorted(form, key=order.get): groups.setdefault(find(t), []).append(t)
    regions = []
    for toks in sorted(groups.values(), key=lambda g: order[g[0]]):
        ts = set(toks); r = {"g": toks}
        for m, us in runs.items():
            r[m] = sorted(([sorted(u["g"], key=order.get), u["lit"], u["loose"], u["sup"]] for u in us if ts & set(u["g"])),
                          key=lambda x: order[x[0][0]])
        r["same"] = r["fable"] == r["opus"]
        f, o = r["fable"], r["opus"]
        r["kind"] = ("same" if r["same"] else "split" if [u[0] for u in f] != [u[0] for u in o]
                     else "labels" if [sorted(u[1] + u[2] + u[3]) for u in f] == [sorted(u[1] + u[2] + u[3]) for u in o] else "words")
        regions.append(r)
    return {"ch": stem, "title": title, "translator": cut["translator"], "form": form, "words": cut["words"], "regions": regions}


data = [chapter(s, t) for s, t in CHAPTERS]
html = (HERE / "page.html").read_text().replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("<", "\\u003c"))
(HERE / "page-out").mkdir(exist_ok=True); (HERE / "page-out" / "index.html").write_text(html)
print("page-out/index.html", len(html), "bytes")
for c in data:
    n = len(c["regions"]); d = sum(not r["same"] for r in c["regions"])
    print(f"  {c['title']}: {d} of {n} regions differ")
