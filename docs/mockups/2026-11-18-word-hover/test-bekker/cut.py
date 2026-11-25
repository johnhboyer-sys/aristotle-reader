"""Cut NE Book I into chunks for Haiku: runs of whole Greek sentences of at most
~MAXTOK tokens, each with the span of Ostwald's English that renders it, in
test-i3/i3.json format (greek, lines, english, words, ticks, translator) plus
chapter, offset (the chunk English's offset in its chapter English) and keys
(the book-wide token key of each Greek token).

  python3 -I cut.py          # writes cuts/<chapter>-<n>.json and cuts/index.json
  python3 -I cut.py --show   # also prints the Greek and English either side of every cut

A Greek cut sits after a token followed by . · or ; (the line text's punctuation),
and never touches a gold line: neither token beside it may belong to a line with a
gold tick, so no gold line is split and none starts or ends a chunk. Its English
cut is the English sentence boundary (after . ? ! ; : or a paragraph break)
nearest the position interpolated from the corpus's live ticks, kept only when
it is within TOL characters and no other boundary is nearly as close. Where no
cut qualifies, the chapter (or what is left of it) stays one chunk.
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from book import WORD, load, word_starts

MAXTOK = 120
TOL = 90        # chars between the interpolated position and the English boundary
MARGIN = 40     # the next-nearest boundary must be this much farther away
# Cuts read and found wrong (2026-11-22, by reading the --show output): the
# English boundary is one sentence off the Greek one. Key = first token after the cut.
REJECT = {   # in each, the English for the Greek named falls on the wrong side of the English cut
    "1099a29.7": "ἅπαντα γὰρ ὑπάρχει ταῦτα ταῖς ἀρίσταις ἐνεργείαις (before the Greek cut) is rendered after the English cut",
    "1099b18.1": "εἴη δ' ἂν καὶ πολύκοινον (after the Greek cut) is rendered before the English cut",
    "1102b15.8": "ὀρθῶς γὰρ καὶ ἐπὶ τὰ βέλτιστα παρακαλεῖ (after the Greek cut) is rendered before the English cut",
    "1102b28.2": "πάντα γὰρ ὁμοφωνεῖ τῷ λόγῳ (after the Greek cut) is rendered before the English cut",
}
BOUND = re.compile(r"(?:[.?!;:][’”')\]]*\s+|\n\s*)(?=\S)")


def interp(anchors, k):
    for (k0, e0), (k1, e1) in zip(anchors, anchors[1:]):
        if k0 <= k <= k1:
            return e0 + (e1 - e0) * (k - k0) / max(1, k1 - k0)
    return anchors[-1][1]


def main(show):
    gold = {c["chapter"]: {g["citation"] for g in c["gold"]}
            for c in json.loads((HERE / "gold-book1.json").read_text())["chapters"]}
    out = HERE / "cuts"
    out.mkdir(exist_ok=True)
    for f in out.glob("*.json"): f.unlink()
    index, stats = [], {"rejected_far": 0, "rejected_ambiguous": 0, "blocked_gold_line": 0}
    for ch in load():
        T, E, G = ch["tokens"], ch["english"], gold.get(ch["chapter"], set())
        n = len(T)
        first_tok = {}
        for k, t in enumerate(T):
            first_tok.setdefault(t["cit"], k)
        anchors = [(0, 0)]
        for t in sorted(ch["ticks"], key=lambda t: t["off"]):
            k = first_tok.get(t["cit"])
            if k is None or not T[k]["key"].endswith(".0") or k == 0: continue
            if k > anchors[-1][0] and t["off"] > anchors[-1][1]: anchors.append((k, t["off"]))
        anchors.append((n, len(E)))
        bounds = [m.end() for m in BOUND.finditer(E)]
        ok = {}    # Greek cut index -> English cut offset
        for k in range(1, n):
            if not T[k - 1]["stop"]: continue
            if T[k]["key"] in REJECT: continue
            if T[k - 1]["cit"] in G or T[k]["cit"] in G:
                stats["blocked_gold_line"] += 1; continue
            p = interp(anchors, k)
            near = sorted(bounds, key=lambda b: abs(b - p))
            if not near or abs(near[0] - p) > TOL:
                stats["rejected_far"] += 1; continue
            if len(near) > 1 and abs(near[1] - p) < abs(near[0] - p) + MARGIN:
                stats["rejected_ambiguous"] += 1; continue
            ok[k] = near[0]
        cuts, s = [], 0
        while n - s > MAXTOK:
            fit = [k for k in ok if s < k <= s + MAXTOK and ok[k] > (ok.get(s, 0))]
            over = [k for k in ok if k > s + MAXTOK and ok[k] > (ok.get(s, 0))]
            k = max(fit) if fit else (min(over) if over else None)
            if k is None: break
            cuts.append(k); s = k
        edges = [0] + cuts + [n]
        eedges = [0] + [ok[k] for k in cuts] + [len(E)]
        for j, (a, b) in enumerate(zip(edges, edges[1:])):
            e0, e1 = eedges[j], eedges[j + 1]
            raw = E[e0:e1]
            text = raw.strip()
            off = e0 + len(raw) - len(raw.lstrip())
            toks = T[a:b]
            ids = [t["id"] for t in toks]
            assert len(set(ids)) == len(ids), f"ch {ch['chapter']} chunk {j}: token ids repeat"
            starts = word_starts(text)
            assert [w + off for w in starts] == [w for w in word_starts(E) if e0 <= w < e1], "word split at a cut"
            name = f"{int(ch['chapter']):02d}-{j}"
            used = []
            for t in toks:
                if t["cit"] not in used: used.append(t["cit"])
            d = {"greek": [[t["id"], t["t"]] for t in toks],
                 "lines": {re.sub(r"^\d+", "", c): ch["lines"][c] for c in used},
                 "english": text,
                 "words": [m.group() for m in WORD.finditer(text)],
                 "ticks": [[t["cit"], t["off"] - off, t["real"]] for t in ch["ticks"] if e0 <= t["off"] < e1],
                 "translator": "Martin Ostwald, 1962",
                 "chapter": ch["chapter"], "offset": off, "keys": [t["key"] for t in toks]}
            (out / f"{name}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))
            index.append({"chunk": name, "chapter": ch["chapter"], "tokens": len(toks), "words": len(starts),
                          "gold_lines": sorted({t["cit"] for t in toks} & G)})
        if show:
            for k in cuts:
                g0 = " ".join(t["t"] for t in T[max(0, k - 6):k]); g1 = " ".join(t["t"] for t in T[k:k + 6])
                e = ok[k]
                print(f"ch {ch['chapter']:>2} cut @{T[k]['key']:<12} {g0} ‖ {g1}\n{'':28}{E[max(0, e - 60):e]!r} ‖ {E[e:e + 60]!r}")
    (out / "index.json").write_text(json.dumps(index, indent=1))
    sizes = [c["tokens"] for c in index]
    print(f"{len(index)} chunks, {sum(sizes)} Greek tokens; sizes min {min(sizes)} median {sorted(sizes)[len(sizes)//2]} max {max(sizes)}")
    print(f"chunks over {MAXTOK}: {[(c['chunk'], c['tokens']) for c in index if c['tokens'] > MAXTOK]}")
    print(f"chunks carrying gold lines: {sum(bool(c['gold_lines']) for c in index)}; candidate cuts {stats}")


if __name__ == "__main__":
    main("--show" in sys.argv)
