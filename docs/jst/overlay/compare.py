"""Two types side by side (John, 2026-12-17): the one in use, and one learned from five corrected pages.

    KRAKEN_PYTHON docs/jst/overlay/compare.py pick      choose the pages (compare/pages.json)
    KRAKEN_PYTHON docs/jst/overlay/compare.py learn     the five-page type (compare/type-5.npz)
    KRAKEN_PYTHON docs/jst/overlay/compare.py test      the same planted errors for both (compare/result.json)

A corrected page here is one where every line is vouched for: our text, kraken and Opus have the same
letters, or John ruled the line right.  The test pages were drawn by lot from pages neither type learned
from and no setting of the program was tried on.  kraken's letter places for them go to
compare/places.jsonl, not to the shared file, so that learn.py never learns from them."""
import collections, copy, glob, json, multiprocessing as mp, random, re, subprocess, sys, time
import numpy as np
import columns as C, measure as M, pick, type_fit as tf, learn as L

O = C.OUT / "compare"
NOW, FIVE = C.OUT / "type-now-1124.npz", O / "type-5.npz"
KINDS = ("letter", "comma", "stop", "mark", "digit", "accent")
MARKS = {";": ":", ":": ";", "«": "„", "„": "«", "»": "”", "”": "»"}
ACCENT = dict(zip("aeiou", "áéíóú"))


def ruled() -> dict:
    """{line id: the text John passed}"""
    out = {}
    for p in glob.glob(str(C.ROOT / "docs/jst/rulings/vn-adj-*.json")):
        if "flags" not in p:
            out |= {i: v.get("detail") or "" for i, v in json.load(open(p)).items() if isinstance(v, dict) and v.get("verdict") == "accept"}
    for p in glob.glob(str(C.ROOT / "docs/jst/rulings/quick-check-p*.json")):
        d = json.load(open(p))
        if "fixes" in p or not d.get("checked_at"):
            continue
        q = json.load(open(glob.glob(str(C.S / f"john-q/p{re.search(r'p(\d+)', p)[1]}-*/queue.json"))[0]))
        bad = {*d["wrong"], *(d.get("flagged") or [])}
        out |= {e["id"]: e["text"] for e in q["entries"] if e["id"] in set(d["rows"]) - bad}
    return out


def bare(s: str) -> str:
    return "".join(C.joined(s).replace("ae", "æ").replace("Ae", "Æ").replace("AE", "Æ").replace("†", "").split())


def choose():
    O.mkdir(exist_ok=True)
    john, op, page = ruled(), C.opus(), collections.defaultdict(lambda: [0, 0, ""])
    for l in open(C.S / "line-status-t1.jsonl", encoding="utf-8"):
        r = json.loads(l)
        if not (r["ours"].strip() or r["print"].strip()):
            continue
        p = page[int(r["id"][4:8])]; p[0] += 1; p[2] += bare(r["ours"])
        p[1] += r["id"] in john or (r["status"] == "same" and bare(r["ours"]) == bare(r["print"]) == bare(op.get(r["id"], "")))
    full = {p: collections.Counter(t) for p, (n, ok, t) in page.items() if n >= 90 and ok == n and p not in pick.PILOT}
    five, have = [], collections.Counter()
    for _ in range(5):            # the pages that bring most letters and marks to five samples
        best = max(sorted(set(full) - set(five)), key=lambda p: sum(min(5, v) for v in (have + full[p]).values()))
        five.append(best); have += full[best]
    seen = {int(i[4:8]) for i in C.places()}
    free = sorted(p for p, (n, ok, _) in page.items() if n >= 90 and ok >= .9 * n and p not in seen | set(five) | pick.PILOT)
    test = sorted(random.Random(20261217).sample(free, 12))
    (O / "pages.json").write_text(json.dumps({"five": sorted(five), "test": test, "fully vouched": sorted(full), "free": len(free)}))
    print("five", sorted(five), "of", len(full), "fully vouched pages; test", test, "drawn from", len(free))
    subprocess.run([sys.executable, str(C.ROOT / "docs/jst/overlay/read_places.py"), str(O / "places.jsonl"), *map(str, sorted(five) + test)], check=True)


def ours_only():
    C.PLACES = O / "places.jsonl"
    return json.loads((O / "pages.json").read_text())


def learn5():
    pages, t0 = ours_only(), time.time()
    log = lambda *a: print(*a, f"{time.time() - t0:.0f}s", flush=True)
    john, cols, n = ruled(), [], collections.Counter()
    for p in pages["five"]:
        base = C.texts(p)
        for side in "LR":
            col, off = C.column(p, side)
            n["not placed"] += len(off)
            heavy = [float(l["P"][tf.EDGE + 10:tf.EDGE + tf.UP + 4].sum()) / max(1, len("".join(l["ch"]))) for l in col]
            for l, h in zip(col, heavy):
                n["lines"] += 1
                if l["id"] in john:
                    n["John's"] += 1
                    if bare(john[l["id"]]) != bare(base[l["id"]]):
                        print("  John's reading is not our text:", l["id"], john[l["id"]], "|", base[l["id"]]); l["use"] = False; continue
                caps = C.CAPITALS.search(" ".join(w for k, w in enumerate(l["text"].split()) if k not in l["sc"]))
                l["use"] = not caps and h < 1.2 * np.median(heavy)      # learn.py's own rule, for a text known right
            n["learned from"] += sum(l["use"] for l in col); cols.append(col)
    log(dict(n))
    plain = copy.deepcopy(cols)
    ty = tf.learn(cols, log=log); ty.T = tf.tidy(ty.T)
    lack = {s for c in plain for l in c if l["use"] for s in l["ch"] if s[-1] not in tf.STYLES} - set(ty.sorts)
    for c in plain:
        for l in c:
            l["rest"] = l["use"]; l["use"] = l["use"] and not any(s[-1] in tf.STYLES for s in l["ch"])
    need = [c for c in plain if any(l["use"] and lack & set(l["ch"]) for l in c)]
    if need:
        ty = tf.extend(ty, need, log=log); ty.T = tf.tidy(ty.T)
    for c in plain:
        for l in c:
            l["use"] = l["rest"]
    styled = [c for c in plain if any(l["use"] and any(s[-1] in tf.STYLES and s[:-1] in ty.idx and s not in ty.idx for s in l["ch"]) for l in c)]
    if styled:
        ty = tf.restyle(ty, styled, log=log)
    ty.save(FIVE); L.sheet(ty, O / "type-5-sheet.png")
    log(len(ty.sorts), "sorts from", int(ty.count.sum()), "letters:", " ".join(f"{s}{int(c)}" for s, c in zip(ty.sorts, ty.count)))


def plant(text, kind, rng):
    if kind in ("letter", "digit"):
        return M.plant(text, kind, rng)
    put = {"comma": {",": "."}, "stop": {".": ","}, "mark": MARKS, "accent": ACCENT}[kind]
    at = [i for i, c in enumerate(text) if c in put]
    if not at:
        return None
    i = rng.choice(at)
    return text[:i] + put[text[i]] + text[i + 1:], i, f"{text[i]}->{put[text[i]]}"


def unseen(l, ty):
    """Its other answer: a letter the type lacks, or has from fewer than five samples, and so cannot judge."""
    return [f for f in tf.flags(l, tf.score(l, ty), count=ty.count) if f["kind"] == "unseen"]


def one(job):
    p, side = job
    ours_only()
    out, cols = {"page": p, "side": side, "trials": [], "false": {}, "lines": 0}, {}
    for name, path in (("now", NOW), ("five", FIVE)):
        ty, rng = tf.Type.load(path), random.Random(f"{p}{side}")
        col, off = C.column(p, side)
        here = tf.set_column(col, ty)
        agreed = [l for l in col if l["use"]]
        out["lines"], out["all lines"], out["off"] = len(agreed), len(col), len(off)
        F = [(l["id"], f["kind"], f["has"], f["fits"]) for l in agreed for f in M.flags(l, here)]
        out["false"][name] = {"agreed": F, "all": sum(len(M.flags(l, here)) for l in col),
                              "unseen": [f["has"] for l in agreed for f in unseen(l, here)]}
        n = 0
        for l in agreed:
            text = l["text"]
            M.reset(l, text, here); own, blind = M.flags(l, here), unseen(l, here)
            for kind in KINDS:
                g = plant(text, kind, rng)
                if not g:
                    continue
                M.reset(l, g[0], here)
                x = [l["xi"][k] for k in M.changed(text, g[0], l.get("loose", ()))]
                hit = any(min(abs(f["x"] - v) for v in x) <= M.NEAR for f in M.fresh(M.flags(l, here), own))
                cant = any(min(abs(f["x"] - v) for v in x) <= 8 for f in M.fresh(unseen(l, here), blind))
                if name == "now":
                    out["trials"].append({"id": l["id"], "kind": kind, "what": g[2], "now": hit, "now can't": cant})
                else:
                    t = out["trials"][n]
                    if (t["id"], t["kind"], t["what"]) != (l["id"], kind, g[2]):
                        raise SystemExit(f"the two types were not given the same error: {t} {l['id']} {kind} {g[2]}")
                    t["five"], t["five can't"] = hit, cant
                n += 1
            M.reset(l, text, here)
    return out


def test():
    pages, t0 = ours_only(), time.time()
    now = set(json.loads((C.OUT / "learned.json").read_text()))
    if not pages["test"] or set(pages["test"]) & (now | set(pages["five"])):
        raise SystemExit("a test page was learned from")
    jobs, res = [(p, s) for p in pages["test"] for s in "LR"], []
    with mp.get_context("spawn").Pool(3) as pool:
        for r in pool.imap(one, jobs):
            res.append(r); print(r["page"], r["side"], r["lines"], "lines", len(r["trials"]), "errors", f"{time.time() - t0:.0f}s", flush=True)
    (O / "result.json").write_text(json.dumps(res, ensure_ascii=False))
    T = [t for r in res for t in r["trials"]]
    if not T:
        raise SystemExit("nothing was planted")
    print(len(res), "columns,", sum(r["lines"] for r in res), "agreed lines of", sum(r["all lines"] for r in res), "; not placed", sum(r["off"] for r in res))
    for k in KINDS:
        t = [x for x in T if x["kind"] == k]
        miss = lambda n: collections.Counter(x["what"] + (" (said: never seen)" if x[n + " can't"] else "") for x in t if not x[n]).most_common(8)
        print(f"{k:7} with 'never seen' counted: now {sum(x['now'] or x['now can' + chr(39) + 't'] for x in t)} five {sum(x['five'] or x['five can' + chr(39) + 't'] for x in t)}")
        print(f"{k:7} {len(t):4} planted | now {sum(x['now'] for x in t)} five {sum(x['five'] for x in t)} | only now {sum(x['now'] and not x['five'] for x in t)} only five {sum(x['five'] and not x['now'] for x in t)} | now missed {miss('now')} | five missed {miss('five')}")
    for n in ("now", "five"):
        U = [u for r in res for u in r["false"][n]["unseen"]]
        print(f"{n}: 'never seen' said {len(U)} times on agreed lines with nothing planted, {len(U) / len(res):.2f} a column", collections.Counter(U).most_common(20))
        F = [f for r in res for f in r["false"][n]["agreed"]]
        per = sorted(len(r["false"][n]["agreed"]) for r in res)
        print(f"{n}: {len(F)} false flags on agreed lines, {len(F) / len(res):.2f} a column (columns {per}); all lines {sum(r['false'][n]['all'] for r in res) / len(res):.2f}; {collections.Counter(f[1] for f in F)} {collections.Counter(f'{f[2]}→{f[3]}' for f in F).most_common(8)}")


if __name__ == "__main__":
    {"pick": choose, "learn": learn5, "test": test}[sys.argv[1]]()
