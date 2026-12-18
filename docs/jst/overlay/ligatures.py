"""The places in tome 1 where a rule, not a reading, decides whether our page prints two letters joined:
œ for our oe (columns.JOINED), o e kept apart, and a e kept apart (line_review.AE_KEEP).  Each as a crop
of the word and its neighbours on a quick-check page, for John to tap any the ink does not bear out.

    KRAKEN_PYTHON docs/jst/overlay/ligatures.py build OUT N1 N2     # OUT/pN1-ligatures, OUT/pN2-ligatures
    KRAKEN_PYTHON docs/jst/overlay/ligatures.py --selftest
    python3 -I docs/jst/review/quick_check.py serve --queue OUT/pN1-ligatures/queue.json --rulings docs/jst/rulings/quick-check-pN1.json --port P

Page N1: the words printed with œ.  Page N2: the words with o e apart, then a e apart.  A word a rule
turns to æ (15,600 of them) is not here: the overlay page shows those against the ink.
No machine rules these.  Where Opus read the word otherwise the row's tag says "Opus differs" and the row comes
first in its group.  A word with no box of its own is shown on its whole line."""
import collections, difflib, json, re, sys
from pathlib import Path
import columns as C

LR, QC, S = C.LR, C.QC, C.S
LS = QC.LS
GROUPS = {"œ": "œ", "oe": "o e apart", "ae": "a e apart"}        # what our page prints; short, to fit a phone


def core(w: str) -> str:
    return re.sub(r"^[^A-Za-zÆŒæœ]+|[^A-Za-zÆŒæœ]+$", "", w.replace("*", ""))      # a note's mark is not the word


def targets(ours: str) -> dict:
    """{word number: group} for the words of our line a joining rule decides."""
    out = {}
    for n, w in enumerate(ours.split()):
        c = core(w)
        if C.joined(c) != c:
            out[n] = "œ"
        elif "oe" in c.lower():
            out[n] = "oe"
        elif "ae" in c.lower() and LR.AE_KEEP.match(c):
            out[n] = "ae"
    return out


def partners(words: list[str], other: list[str]) -> list:
    """For each of our words, the number of the same word in another list of the line's words, or None."""
    out = [None] * len(words)
    sm = difflib.SequenceMatcher(None, [LS.key(w) for w in words], [LS.key(w) for w in other], autojunk=False)
    for tag, a0, a1, b0, b1 in sm.get_opcodes():
        if tag == "equal" or (tag == "replace" and a1 - a0 == b1 - b0):
            for k in range(a1 - a0):
                out[a0 + k] = b0 + k
    return out


def shown(w: str, kraken: str) -> str:
    """Our word as the page prints it."""
    return C.joined(LR.diplomatic(w, kraken))


def rows() -> tuple[list[dict], dict]:
    """One row for a line and a group, and what was counted."""
    rec = {(r := json.loads(x))["id"]: r for x in open(S / "cmp-kraken/lines.jsonl", encoding="utf-8")}
    opus, out, n = C.opus(), [], collections.Counter()
    for x in open(S / "line-status-t1.jsonl", encoding="utf-8"):
        st = json.loads(x)
        words = st.get("ours", "").split()
        n["lines read"] += 1
        hit = targets(" ".join(words))
        if not hit:
            continue
        r = rec.get(st["id"])
        if r is None or not r.get("lbox"):
            n["no line box, left out"] += 1; n[f"left out: {st['id']}"] += 1
            continue
        vn, ocr = [w for w, _ in r.get("vn", [])], [w for w, _ in r.get("ocr", [])]
        pv, po = partners(words, vn), partners(words, ocr)
        text = [shown(w, ocr[po[k]] if po[k] is not None else "") for k, w in enumerate(words)]
        ow = {core(w) for w in opus.get(st["id"], "").split()}
        for g in GROUPS:
            at = [k for k in hit if hit[k] == g]
            if not at:
                continue
            n[g + " rows"] += 1; n[g + " words"] += len(at)
            lo, hi = max(0, min(at) - 1), min(len(words) - 1, max(at) + 1)
            boxes = [r["vn"][pv[k]][1] if pv[k] is not None else None for k in range(lo, hi + 1)]
            if any(b is None for b in boxes) or any(a[2] > b[0] + 4 for a, b in zip(boxes, boxes[1:])):
                lo, hi, boxes = 0, len(words) - 1, None      # the words have no boxes in order: the whole line
                n["shown on the whole line"] += 1
            other = st["id"] in opus and [core(text[k]) for k in at if core(text[k]) not in ow]
            out.append({"id": st["id"], "group": g, "lo": lo, "at": [k - lo for k in at], "text": text[lo:hi + 1], "boxes": boxes,
                        "lbox": r["lbox"], "page": r["page"], "word": LS.key(words[at[0]]),
                        "opus": "no Opus read" if st["id"] not in opus else "Opus differs" if other else ""})
    return out, n


def build(out: Path, n1: int, n2: int) -> None:
    from PIL import Image
    all_, n = rows()
    pdf = next(p for p in QC.SCAN.glob("*.pdf") if re.search(r"\]-1-", p.name))
    order = lambda r: (list(GROUPS).index(r["group"]), r["opus"] != "Opus differs", r["word"], r["id"])
    pages = [(n1, [r for r in all_ if r["group"] == "œ"], "joined œ"), (n2, [r for r in all_ if r["group"] != "œ"], "o e, a e apart")]
    for k, (num, rs, what) in enumerate(pages):
        d = out / f"p{num}-ligatures"
        (d / "crops").mkdir(parents=True, exist_ok=True)
        seen, entries = collections.Counter(), []
        for r in sorted(rs, key=order):
            seen[r["id"]] += 1
            if seen[r["id"]] > 1:           # one line in two groups of a page: the page has one row a line
                n[f"second group on one line, not shown: {r['id']} {r['group']}"] += 1
                continue
            im = Image.open(LR.page_image(pdf, r["page"], S / "john-q/pages"))
            x0, y0, x1, y1 = r["lbox"]
            if r["boxes"]:
                x0, x1 = r["boxes"][0][0], r["boxes"][-1][2]
            X0, X1, Y0, Y1 = max(0, x0 - 12), min(im.width, x1 + 12), max(0, y0 - 8), min(im.height, y1 + 8)
            im.crop((X0, Y0, X1, Y1)).save(d / "crops" / f"{r['id']}.png")
            e = {"id": r["id"], "label": QC.label(r["id"]), "text": " ".join(r["text"]), "crop": [X1 - X0, Y1 - Y0],
                 "bin": GROUPS[r["group"]] + (" · " + r["opus"] if r["opus"] else ""), "before": [], "after": [], "doubt": r["at"]}
            if r["boxes"]:
                e["wx"] = [[round((b[0] - X0) / (X1 - X0), 4), round((b[2] - X0) / (X1 - X0), 4)] for b in r["boxes"]]
            entries.append(e)
        q = {"page": num, "index": k + 1, "of": len(pages), "title": f"JST · {what}",
             "rows": [e["id"] for e in entries], "entries": entries}
        QC.check_queue(q)
        (d / "queue.json").write_text(json.dumps(q, ensure_ascii=False, indent=0), encoding="utf-8")
        print(f"p{num}: {len(entries)} rows ({what}) -> {d / 'queue.json'}")
    if not all_:
        raise SystemExit("no row: nothing was examined")
    for key, v in sorted(n.items()):
        print(f"  {key}: {v}")


def selftest() -> None:
    t = targets("coelum, coexistens *aer* hæc Aethiops prooem- quae Noe poenitet")
    assert t == {0: "œ", 1: "oe", 2: "ae", 4: "ae", 5: "œ", 7: "oe", 8: "œ"}, t
    assert targets("hæc quae et") == {} and targets("") == {}
    assert shown("coelum,", "") == "cœlum," and shown("aer", "") == "aer" and shown("quae", "") == "quæ" and shown("coexistens", "") == "coexistens"
    assert core("Boetii¹") == core("*Boetii*†") == "Boetii" and core("«Aethiops") == "Aethiops"
    assert partners(["a", "coelum", "b"], ["a", "cœlum", "b"]) == [0, 1, 2] and partners(["a"], []) == [None]
    print("selftest ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    elif len(sys.argv) == 5 and sys.argv[1] == "build":
        build(Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
    else:
        raise SystemExit(__doc__)
