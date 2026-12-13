"""Single-letter confusions and turned or wrong type in tome 1: a finder, never a fixer.

    python3 -I docs/jst/sweeps/letter_sweep.py             # writes $S/sweeps/letters/*.jsonl
    python3 -I docs/jst/sweeps/letter_sweep.py --selftest  # planted cases must be found

Every tome 1 line with text of ours is aligned word by word (difflib on folded word
lists) with kraken (line-status `print`), Opus (miskeyed rows skipped), and Calamari.
Folding drops case, accents, punctuation, and the hyphen; writes ae/oe for the
ligatures and i/u for j/v; it keeps digits and the letters a turned or wrong sort
can give (ſ, ə, ü). A word split at the line end is judged joined with the first
word of ours's next line in the same stream (body or notes), on every reading.

1. latin-settles / both-latin / neither-latin: a reading that differs from ours's
   word by one swap of a confusable group (GROUPS). Each side is "real" when
   Whitaker's Words knows it or VN's t1 has it elsewhere (count of the joined form,
   this occurrence left out). One real side: a proposal for that side. John has
   approved this only for c/e (cal_judge.ce_only); for every other pair it is a
   proposal for him.
2. turned: kraken or Calamari reads a form that is not real and is ours's real word
   with n/u, e/a, e/ə, or ff/fi/fl swapped once, while Opus reads ours's word. The
   engines transcribe turned type that Opus mends silently: a Reiser misprint
   candidate, to be seen in the ink.
3. hidden-words / hidden-fragments: every reading agrees on a word that is not in
   Whitaker and not elsewhere in VN's t1, one swap (GROUPS + e/a, e/ə) from a word VN
   has COMMON or more times. Agreement hides these; a misprint or a VN error.

The Fable verdicts that name turned type or a wrong sort are the answer key: each
place where Fable's ink word differs from ours's is looked up in the output.
"""
import argparse, difflib, glob, json, re, sys, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
S = ROOT / "sources/john-of-st-thomas-vetera-novis/scan/work"
OUT = S / "sweeps/letters"
CLASSES = ["latin-settles", "both-latin", "neither-latin", "turned", "hidden-words", "hidden-fragments"]
COMMON = 5
# Multi-letter groups first: fi against fl is the ligature, not i/l; ae against oe is æ/œ, not a/o.
GROUPS = [("ff/fi/fl", ["ff", "fi", "fl"]), ("æ/œ", ["ae", "oe"]), ("rn/m", ["rn", "m"]), ("in/m", ["in", "m"]),
          ("li/h", ["li", "h"]), ("cl/d", ["cl", "d"]), ("ii/ü/n", ["ii", "ü", "n"]),
          ("c/e", ["c", "e"]), ("c/o", ["c", "o"]), ("e/o", ["e", "o"]), ("n/u", ["n", "u"]), ("a/o", ["a", "o"]),
          ("i/l/1", ["i", "l", "1"]), ("f/ſ/s", ["f", "ſ", "s"]), ("b/h", ["b", "h"]), ("t/f", ["t", "f"])]
TURNED = [("ff/fi/fl", ["ff", "fi", "fl"]), ("n/u", ["n", "u"]), ("e/ə", ["e", "ə"]), ("e/a", ["e", "a"])]
NEAR = GROUPS + TURNED[2:]
READERS = ("kraken", "opus", "cal")
MARKS = re.compile(r"[†¹²³⁴⁵⁶⁷⁸⁹⁰*]")


def fold(w):
    w = (w or "").lower().replace("æ", "ae").replace("œ", "oe").replace("ü", "\0")
    w = "".join(c for c in unicodedata.normalize("NFD", w) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9ſəü]", "", w.replace("\0", "ü").replace("j", "i").replace("v", "u"))


def tokens(t):
    return re.findall(r"[^\W_]+(?:['’-][^\W_]+)*-?", MARKS.sub(" ", t or ""))


def subs(a, groups):
    """(group, form) for every single swap of a group member in a."""
    for name, mem in groups:
        for s1 in mem:
            i = a.find(s1)
            while i >= 0:
                for s2 in mem:
                    if s2 != s1:
                        yield name, a[:i] + s2 + a[i + len(s1):]
                i = a.find(s1, i + 1)


def swap(a, b, groups):
    if a == b or abs(len(a) - len(b)) > 1:
        return None
    return next((g for g, v in subs(a, groups) if v == b), None)


def stream(i):
    part = i.split("-")[3]
    return "head" if "+h" in part else "note" if part.startswith("n") else "body"


def align(o, r):
    """ours position -> reader token, over equal blocks and same-length replaced blocks."""
    rf = [fold(t) for t in r]
    out = {}
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, o, rf, autojunk=False).get_opcodes():
        if tag == "equal" or tag == "replace" and i2 - i1 == j2 - j1:
            out.update({i1 + k: r[j1 + k] for k in range(i2 - i1)})
    return out


def run(lines, ok):
    seen, got = Counter(), {c: [] for c in CLASSES}
    prep = [(ln, tokens(ln["ours"])) for ln in lines]
    prep = [(ln, ot) for ln, ot in prep if any(fold(t) for t in ot)]
    seen["lines"] = len(prep)
    last, nxt = {}, {}
    for k, (ln, ot) in enumerate(prep):
        st = stream(ln["id"])
        if st in last and prep[last[st]][1][-1].endswith("-"):
            nxt[last[st]] = k
        last[st] = k
    prv = {k: j for j, k in nxt.items()}

    def joiner(k, i):
        ot = prep[k][1]
        pre = fold(prep[prv[k]][1][-1]) if i == 0 and k in prv else ""
        post = fold(prep[nxt[k]][1][0]) if i == len(ot) - 1 and k in nxt else ""
        frag = "end" if post else "start" if pre else None
        return frag, (lambda f: pre + f + post)

    vn = Counter()
    for k, (ln, ot) in enumerate(prep):
        for i, t in enumerate(ot):
            frag, J = joiner(k, i)
            if frag != "start" and J(fold(t)):
                vn[J(fold(t))] += 1
    for k, (ln, ot) in enumerate(prep):
        of_ = [fold(t) for t in ot]
        present = [r for r in READERS if (ln.get(r) or "").strip()]
        al = {r: align(of_, tokens(ln[r])) for r in present}
        seen["readings"] += len(present)
        for i, o in enumerate(ot):
            of = of_[i]
            if not of:
                continue
            seen["positions"] += 1
            frag, J = joiner(k, i)
            rd = {r: fold(al[r][i]) for r in present if i in al[r] and fold(al[r][i])}
            raw = {"ours": o, **{r: al[r].get(i) for r in present}}

            def ev(f):
                w = J(f)
                lat = bool(w) and not re.search(r"[0-9ſəü]", w) and ok(w)
                return {"form": w, "latin": lat, "vn_t1": vn[w] - (w == J(of))}
            real = lambda e: e["latin"] or e["vn_t1"] > 0
            base = {"id": ln["id"], "pos": i, "word": o, "frag": frag, "readings": raw}
            eo = ev(of)
            for X in sorted(set(rd.values()) - {of}):
                g = swap(of, X, GROUPS)
                if not g:
                    continue
                ex = ev(X)
                row = {**base, "pair": g, "ours": of, "other": X, "read_by": [r for r in rd if rd[r] == X],
                       "evidence": {"ours": eo, "other": ex}}
                if real(eo) != real(ex):
                    side = "ours" if real(eo) else "other"
                    e1, e2 = (eo, ex) if side == "ours" else (ex, eo)
                    row.update(proposed=of if side == "ours" else X, side=side,
                               why=f"{e1['form']} {'is Latin' if e1['latin'] else 'is not in Whitaker'}, "
                                   f"{e1['vn_t1']} times elsewhere in VN t1; {e2['form']} is neither")
                    got["latin-settles"].append(row)
                else:
                    got["both-latin" if real(eo) else "neither-latin"].append(row)
            if rd.get("opus") == of and real(eo):
                by = defaultdict(list)
                for e in ("kraken", "cal"):
                    X = rd.get(e)
                    if X and X != of:
                        by[X].append(e)
                for X, engines in sorted(by.items()):
                    g = swap(of, X, TURNED)
                    ex = ev(X)
                    if g and not real(ex):
                        got["turned"].append({**base, "pair": g, "engine_form": X, "engines": engines,
                                              "joined": {"ours": J(of), "engine": J(X)}, "evidence": {"ours": eo, "engine": ex},
                                              "proposed": f"ink may read {J(X)} (turned or wrong sort): a Reiser misprint candidate; sense wants {J(of)}"})
            if (frag != "start" and "kraken" in present and len(present) >= 2 and all(rd.get(r) == of for r in present)):
                w = eo["form"]
                if len(w) >= 3 and not re.search(r"[0-9]", w) and not eo["latin"] and eo["vn_t1"] <= 0:
                    nb = sorted({y: (g, vn[y]) for g, y in subs(w, NEAR) if vn[y] >= COMMON}.items(), key=lambda x: -x[1][1])
                    if nb:
                        cls = "hidden-fragments" if frag else "hidden-words"
                        got[cls].append({**base, "joined": w, "cap": o[:1].isupper(), "proposed": [y for y, _ in nb],
                                         "evidence": {"ours": eo, "neighbours": [{"form": y, "pair": g, "vn_t1": n, "latin": ok(y)}
                                                                                for y, (g, n) in nb]}})
    return got, seen


def load():
    st = [json.loads(l) for l in open(S / "line-status-t1.jsonl")]
    cal = {}
    for f in ("t1.jsonl", "t1-252.jsonl"):
        for l in open(S / "read-cal" / f):
            r = json.loads(l)
            cal[r["id"]] = r["text"]
    bad = {i for r in json.load(open(S / "llm-read/t1/audit/miskeyed.json"))["rows"] for i in r["ids"]}
    op, skipped = {}, 0
    for l in open(S / "llm-read/t1/read.jsonl"):
        r = json.loads(l)
        ids = r.get("ids") or [r["id"]]
        if bad & set(ids):
            skipped += 1
            continue
        for i in ids:
            op[i] = r["text"]
    lines = [{"id": r["id"], "ours": r["ours"], "kraken": r["print"], "opus": op.get(r["id"]), "cal": cal.get(r["id"])}
             for r in st if r["ours"].strip()]
    return lines, len(st), skipped


def answer_key(got, lines):
    """Fable's ink words that differ from ours's, on verdicts naming turned type or a wrong sort."""
    ours = {ln["id"]: ln["ours"] for ln in lines}
    keys = []
    for d in ("judge-cal-6", "judge-cal"):
        items = {(r := json.loads(l))["n"]: r["id"] for l in open(S / d / "items.jsonl")}
        for f in sorted(glob.glob(str(S / d / "verdicts/batch-*.jsonl"))):
            for l in open(f):
                v = json.loads(l)
                if not re.search(r"turned|upside down|wrong sort", v["reason"], re.I):
                    continue
                i = items[v["n"]]
                ot = tokens(ours.get(i, ""))
                of_ = [fold(t) for t in ot]
                al = align(of_, tokens(v["ink"]))
                diffs = [(p, ot[p], al[p]) for p in range(len(ot)) if p in al and fold(al[p]) != of_[p]
                         and not fold(al[p]).isdigit()]
                if not diffs:
                    keys.append({"id": i, "judge": d, "n": v["n"], "ink": v["ink"], "diff": None})
                for p, o, k in diffs:
                    kf = fold(k)
                    keys.append({"id": i, "judge": d, "n": v["n"], "pos": p, "ours": o, "ink_word": k,
                                 "pair": swap(fold(o), kf, NEAR) or "not one swap",
                                 "turned_found": any(r["id"] == i and r["pos"] == p and r["engine_form"] == kf for r in got["turned"]),
                                 "class_found": next((c for c in CLASSES[:3] for r in got[c]
                                                      if r["id"] == i and r["pos"] == p and r["other"] == kf), None)})
    return keys


def selftest():
    sys.path.insert(0, str(S / "ww"))
    import wwlex
    lex = wwlex.Lex()
    fill = [{"id": f"t1-p0001-L-{n:02d}", "ours": "significare significat sit continet et", "kraken": "significare significat sit continet et",
             "opus": "significare significat sit continet et", "cal": "significare significat sit continet et"} for n in range(6)]
    L = lambda i, o, k, op, c: {"id": f"t1-p0002-L-{i:02d}", "ours": o, "kraken": k, "opus": op, "cal": c}
    lines = fill + [
        L(0, "componuntur, possunt componi", "componuntur, possunt componi", "componuntur, possunt componi", "componuntur, possuut componi"),
        L(1, "affirmativa et ne-", "affirmativa et ne-", "affirmativa et ne-", "affirmativa ct ne-"),
        L(2, "gatio fit sic", "gatio sit sic", "gatio fit sic", "gatio fit sic"),
        L(3, "qxzn est", "qxzn est", "qxzn est", "qxzu est"),
        L(4, "dicitur siguificare per", "dicitur siguificare per", "dicitur siguificare per", "dicitur siguificare per"),
        L(5, "ita sigui-", "ita sigui-", "ita sigui-", "ita sigui-"),
        L(6, "ficat con-", "ficat con-", "ficat con-", "ficat cou-"),
        L(7, "tinet possunt", "tinet possuut", "tinet possuut", "tinet possunt"),   # Opus agrees with the engine: no turned row
        L(8, "non est", "nou est", "non est", "non est"),                         # nou is in Whitaker: not a turned row
    ]
    got, seen = run(lines, lex.ok)
    fails = []
    def want(cls, pred, what, n=1):
        hits = [r for r in got[cls] if pred(r)]
        if len(hits) != n:
            fails.append(f"{cls}: {what}: want {n}, got {len(hits)}")
    want("latin-settles", lambda r: r["id"].endswith("L-00") and r["ours"] == "possunt" and r["pair"] == "n/u" and r["proposed"] == "possunt", "possuut settles to possunt")
    want("latin-settles", lambda r: r["ours"] == "et" and r["pair"] == "c/e" and r["proposed"] == "et", "ct settles to et")
    want("both-latin", lambda r: r["ours"] == "fit" and r["pair"] == "f/ſ/s", "fit against sit")
    want("neither-latin", lambda r: r["ours"] == "qxzn", "qxzn against qxzu")
    want("turned", lambda r: r["id"].endswith("L-00") and r["engine_form"] == "possuut", "possuut, Opus reads possunt")
    want("turned", lambda r: r["id"].endswith("L-06") and r["joined"]["engine"] == "coutinet", "cou- joined with the next line")
    want("turned", lambda r: r["id"].endswith("L-07"), "Opus reads the engine's form", 0)
    want("turned", lambda r: r["id"].endswith("L-08"), "the engine's form is Latin", 0)
    want("turned", lambda r: r["id"].endswith("L-02"), "f/s is not a turned letter", 0)
    want("hidden-words", lambda r: r["word"] == "siguificare" and "significare" in r["proposed"], "agreed siguificare")
    want("hidden-fragments", lambda r: r["joined"] == "siguificat" and r["id"].endswith("L-05"), "agreed sigui-|ficare")
    want("hidden-words", lambda r: r["word"] == "significare", "a common Latin word", 0)
    if seen["positions"] == 0:
        fails.append("examined no word positions")
    empty, seen0 = run([], lex.ok)
    if seen0["lines"] or any(empty.values()):
        fails.append("an empty input produced output")
    if fails:
        raise SystemExit("selftest FAILED:\n  " + "\n  ".join(fails))
    print(f"selftest ok ({seen['lines']} lines, {seen['positions']} word positions examined)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    if ap.parse_args().selftest:
        return selftest()
    sys.path.insert(0, str(S / "ww"))
    import wwlex
    lex = wwlex.Lex()
    lines, n_status, skipped = load()
    got, seen = run(lines, lex.ok)
    if not seen["positions"]:
        raise SystemExit("examined nothing")
    print(f"{n_status} line-status records; {seen['lines']} lines with text of ours; {seen['readings']} reader lines aligned; "
          f"{seen['positions']} word positions examined; {skipped} miskeyed Opus rows skipped")
    OUT.mkdir(parents=True, exist_ok=True)
    for c in CLASSES:
        with open(OUT / f"{c}.jsonl", "w") as f:
            for r in got[c]:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    pairs = [g for g, _ in GROUPS]
    print(f"\n{'pair':10} {'settles':>8} {'both':>6} {'neither':>8}")
    for g in pairs:
        n = [sum(r["pair"] == g for r in got[c]) for c in CLASSES[:3]]
        print(f"{g:10} {n[0]:8} {n[1]:6} {n[2]:8}")
    print(f"{'all':10} " + f"{len(got['latin-settles']):8} {len(got['both-latin']):6} {len(got['neither-latin']):8}")
    print("\nturned: " + ", ".join(f"{g} {sum(r['pair'] == g for r in got['turned'])}" for g, _ in TURNED)
          + f" (kraken {sum('kraken' in r['engines'] for r in got['turned'])}, Calamari {sum('cal' in r['engines'] for r in got['turned'])})")
    print(f"hidden: {len(got['hidden-words'])} whole words ({sum(r['cap'] for r in got['hidden-words'])} capitalised), "
          f"{len(got['hidden-fragments'])} line-end fragments")
    keys = answer_key(got, lines)
    with open(OUT / "answer-key.jsonl", "w") as f:
        for k in keys:
            f.write(json.dumps(k, ensure_ascii=False) + "\n")
    print(f"\nanswer key: {len(keys)} rows from Fable verdicts naming turned type or a wrong sort")
    for k in keys:
        if k.get("diff", 1) is None:
            print(f"  {k['id']} (#{k['n']}): ink word equals ours (damaged type, not a misprint)")
        else:
            print(f"  {k['id']} {k['ours']} -> {k['ink_word']} [{k['pair']}]: turned {'FOUND' if k['turned_found'] else 'missed'}, "
                  f"class {k['class_found'] or 'none'}")
    print(f"-> {OUT}")


if __name__ == "__main__":
    main()
