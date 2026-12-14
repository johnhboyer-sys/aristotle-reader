"""Score Haiku's word links as Bekker ticks against Ostwald's printed margin.

  python3 -I score.py            # self-test, live baseline, and Haiku (out/<chunk>.json) when present
  python3 -I score.py selftest   # self-test and baseline only

For each gold line (gold-book1.json) the tick is predicted from the links of the
line's Greek tokens three ways (test-i3/bekker_ticks.py predict(): first, min,
bulk), the predicted English word becomes its character offset in the chapter,
and the offset is scored as pipeline/tools/model_test.py score_interval does:
in the printed line [start, end), early, or late, with the distance outside the
line in characters. A gold line with no prediction counts as missing (it stays
in the denominator). Baseline: the corpus's live ticks (third[].bekker).

Self-test: a fake output linking every Greek token of each gold line to the
English words inside that line must score 100% in-line; the same links moved
one printed line later must score 0%.
"""
import ast, json, statistics, sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from book import load, word_starts

# predict() and GAP from bekker_ticks.py, without running that script's top level
_src = (HERE.parent / "test-i3" / "bekker_ticks.py").read_text()
_ns = {}
for node in ast.parse(_src).body:
    if (isinstance(node, ast.FunctionDef) and node.name == "predict") or \
       (isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "GAP" for t in node.targets)):
        exec(compile(ast.Module([node], []), "bekker_ticks.py", "exec"), _ns)
predict = _ns["predict"]
METHODS = ("first", "min", "bulk")


def setup():
    gold = {c["chapter"]: c["gold"] for c in json.loads((HERE / "gold-book1.json").read_text())["chapters"]}
    index = json.loads((HERE / "cuts" / "index.json").read_text())
    cuts = {c["chunk"]: json.loads((HERE / "cuts" / f"{c['chunk']}.json").read_text()) for c in index}
    return {ch["chapter"]: ch for ch in load()}, gold, cuts


def links_from(outputs, chapters, cuts):
    """{chapter: {token key: {chapter word index}}} from per-chunk outputs (units)."""
    links = {}
    for name, units in outputs.items():
        d = cuts[name]
        E = chapters[d["chapter"]]["english"]
        widx = {s: i for i, s in enumerate(word_starts(E))}
        cstarts = word_starts(d["english"])
        key = dict(zip((g for g, _ in d["greek"]), d["keys"]))
        L = links.setdefault(d["chapter"], {})
        for u in units:
            ws = {widx[d["offset"] + cstarts[w]] for w in set(u["lit"]) | set(u["loose"]) | set(u.get("sup", []))
                  if 0 <= w < len(cstarts)}
            for g in u["g"]:
                if g in key: L[key[g]] = ws
    return links


def score_rows(placed, chapters, gold):
    """placed: {(chapter, citation): char offset or None}. Returns score_interval's numbers."""
    rows, missing = [], 0
    for chap, gl in gold.items():
        for g in gl:
            p = placed.get((chap, g["citation"]))
            if p is None:
                missing += 1; continue
            side = "early" if p < g["start"] else "late" if p >= g["end"] else "in"
            dist = g["start"] - p if side == "early" else p - g["end"] + 1 if side == "late" else 0
            rows.append({"side": side, "dist": dist})
    total = len(rows) + missing
    pct = lambda k: round(100 * k / total, 1) if total else 0.0
    return {"n": len(rows), "missing": missing,
            "in_line_pct": pct(sum(r["side"] == "in" for r in rows)),
            "early_pct": pct(sum(r["side"] == "early" for r in rows)),
            "late_pct": pct(sum(r["side"] == "late" for r in rows)),
            "median_dist": statistics.median(r["dist"] for r in rows) if rows else None}


def predicted(links, chapters, gold):
    out = {m: {} for m in METHODS}
    for chap, gl in gold.items():
        ch = chapters[chap]
        starts = word_starts(ch["english"])
        L = links.get(chap, {})
        for g in gl:
            toks = [t["key"] for t in ch["tokens"] if t["cit"] == g["citation"]]
            p = predict(L, toks, len(starts))
            for m in METHODS:
                out[m][(chap, g["citation"])] = None if p is None else starts[p[m]]
    return out


def fake_outputs(chapters, gold, cuts, shift):
    """Link each gold line's tokens to the chunk words inside the line (shift=0) or
    inside the next printed line's worth of text (shift=1; the previous line's
    when the next runs past the chunk)."""
    outs, outside = {}, 0
    for name, d in cuts.items():
        gl = {g["citation"]: g for g in gold.get(d["chapter"], [])}
        cstarts = [d["offset"] + s for s in word_starts(d["english"])]
        span = (d["offset"], d["offset"] + len(d["english"]))
        units = []
        for (gid, _), key in zip(d["greek"], d["keys"]):
            cit = key.rsplit(".", 1)[0]
            ws = []
            if cit in gl:
                g = gl[cit]
                if not (span[0] <= g["start"] and g["end"] <= span[1]): outside += 1
                lo, hi = (g["start"], g["end"]) if not shift else (g["end"], 2 * g["end"] - g["start"])
                ws = [i for i, s in enumerate(cstarts) if lo <= s < hi]
                if shift and not ws:   # the next line is past the chunk's end: use the line before
                    ws = [i for i, s in enumerate(cstarts) if 2 * g["start"] - g["end"] <= s < g["start"]]
            units.append({"g": [gid], "lit": ws, "loose": [], "sup": []})
        outs[name] = units
    return outs, outside


def show(label, res):
    print(f"  {label:<28} in-line {res['in_line_pct']:>5}%  early {res['early_pct']:>5}%  late {res['late_pct']:>5}%"
          f"  median {res['median_dist']} chars  (n {res['n']}, missing {res['missing']})")


def main(selftest_only):
    chapters, gold, cuts = setup()
    ngold = sum(len(g) for g in gold.values())
    print(f"{ngold} gold lines, {len(cuts)} chunks")

    print("Self-test (fake alignments through the same chunk mapping):")
    for shift, want in ((0, 100.0), (1, 0.0)):
        outs, outside = fake_outputs(chapters, gold, cuts, shift)
        pred = predicted(links_from(outs, chapters, cuts), chapters, gold)
        for m in METHODS:
            r = score_rows(pred[m], chapters, gold)
            show(f"{'exact' if not shift else 'shifted one line'} / {m}", r)
            assert r["in_line_pct"] == want and r["missing"] == 0, f"self-test failed: {m} shift {shift}"
        if not shift:
            print(f"  gold-line tokens whose printed line lies outside their chunk's English: {outside}")
    print("  self-test passed")

    live = {}
    for chap, gl in gold.items():
        ticks = {t["cit"]: t["off"] for t in chapters[chap]["ticks"]}
        for g in gl:
            live[(chap, g["citation"])] = ticks.get(g["citation"])
    print("Baseline, live corpus ticks:")
    show("live", base := score_rows(live, chapters, gold))
    result = {"gold_lines": ngold, "live": base}

    outdir = HERE / "out"
    files = sorted(outdir.glob("*.json")) if outdir.exists() else []
    if selftest_only or not files:
        if not selftest_only: print("No Haiku output in out/ yet.")
        return
    outs, bad = {}, []
    for f in files:
        r = json.loads(f.read_text())
        if r.get("units") is None: bad.append((f.stem, r.get("stop_reason") or r.get("error")))
        else: outs[f.stem] = r["units"]
    print(f"Haiku: {len(outs)} chunk outputs, {len(bad)} without units {bad}; "
          f"{len(set(cuts) - set(outs) - {b[0] for b in bad})} chunks with no file")
    pred = predicted(links_from(outs, chapters, cuts), chapters, gold)
    for m in METHODS:
        show(f"Haiku / {m}", res := score_rows(pred[m], chapters, gold))
        result[f"haiku_{m}"] = res
    (HERE / "scores.json").write_text(json.dumps(result, indent=1))


if __name__ == "__main__":
    main("selftest" in sys.argv[1:])
