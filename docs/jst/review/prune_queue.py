"""Take off a review page the cards John need not see, before he rules them.

    python3 docs/jst/review/prune_queue.py QDIR RULINGS.json [--write]

Run build_ledger.py first: it writes scan/work/ledger-lines.json (the lines its rows
correct, and the lines it takes for footnotes).  Cards RULINGS.json already rules are
never touched.  Every other card first takes VN's words on its line afresh from
cmp-kraken/lines.jsonl (a new line build can move them: find_unread.py's lines take the
words VN had for them off the lines beside), and is then dropped when
  - footnote: the ledger takes its line for a footnote (the notes track reads those);
  - heading:  its line is in capitals and VN and the print break the heading over two lines
              at different words (the longer side's rest opens the other's next line);
  - same:     VN's line now reads as the card's reader does;
  - ledger:   the ledger's rows on the line already make VN read as the reader does (never
              when a row on the line has a review note or a status starting "check");
  - split:    the only difference is where a word broken across the line end sits: the
              reader's "exhala-" against VN's whole word on the next line, or VN's whole
              word against the reader's first half (the next line in the print has the rest);
              or whole words (up to three) that VN and the print put on different sides of
              a line break, the rest of the line matching exactly.
Without --write it only counts, with a few of each.  With --write the dropped cards move to
queue.json's "pruned" list (with the reason) and the old file is kept as queue.pre-prune.json.
"""
import argparse, collections, json, re, shutil, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import line_review as LR  # noqa: E402

W = Path("sources/john-of-st-thomas-vetera-novis/scan/work")


def flat(s):
    """A line with no hyphen at its break, one space between words, and none at quotation
    marks ("« qui-" and "«qui-" are one reading; "ipsa met" and "ipsamet" are not)."""
    s = re.sub(r"\s+", " ", re.sub(r"[-‐¬]\s*$", "", s.strip()))
    return re.sub(r"\s*([«»„“”])\s*", r"\1", s)


def letters(s):
    return re.sub(r"[^\w]", "", s)


def split_only(vn, rd, prev_vn, next_vn, next_rd, prev_rd=""):
    """True when VN's line (vn) and the reader's (rd) differ only by where VN put a word
    at the line's end or start; the print's neighbouring line (the reader's) must not have
    the same letters too, or the print has them twice and VN once."""
    a, b = flat(vn), flat(rd)
    if a == b:
        return False
    nv, nr = letters(next_vn.split()[0]) if next_vn.split() else "", letters(next_rd.split()[0]) if next_rd.split() else ""
    pv = letters(prev_vn.split()[-1]) if prev_vn.split() else ""
    pr = letters(flat(prev_rd).split()[-1]) if prev_rd.split() else ""
    # the reader's first half, VN's whole word on the next line (and the print's next line has only the rest)
    rest = letters(b[len(a):])
    if b.startswith(a) and rd.rstrip().endswith("-") and len(rest) >= 2 and nv.startswith(rest) and not nr.startswith(rest):
        return True
    # VN's whole word on this line, the reader's first half; the print's next line starts with the rest
    rest = letters(a[len(b):])
    if a.startswith(b) and rd.rstrip().endswith("-") and not a[len(b):].startswith(" ") \
            and len(rest) >= 2 and nr.startswith(rest) and not nv.startswith(rest):
        return True
    # at the line's start: the reader has the tail of a word VN put whole at the end of the
    # line before ("tur" of educatur), the print's line before breaking it at a hyphen
    head = letters(b[: len(b) - len(a)])
    if b.endswith(a) and len(head) >= 2 and len(pv) > len(head) and pv.endswith(head) and not pr.endswith(head) \
            and prev_rd.split() and prev_rd.split()[-1].endswith(("-", "‐", "¬")):
        return True
    # whole words VN and the print put on different sides of a line break: the rest of the
    # line matches exactly, and the moved words (punctuation kept, case folded) open or close
    # the neighbouring line on the other side only
    wa, wb = a.split(), b.split()
    fold = lambda ws: [w.lower() for w in ws]
    edge = lambda text, k, end: fold(flat(text).split()[-k:] if end else flat(text).split()[:k])
    for k in (1, 2, 3):
        if len(wa) > k and wa[:-k] == wb and not rd.rstrip().endswith(("-", "‐", "¬")):       # (a) VN's end; the print's next line opens with them
            m = fold(wa[-k:])
            if edge(next_rd, k, False) == m and edge(next_vn, k, False) != m:
                return True
        if len(wb) > k and wb[:-k] == wa:       # (b) the reader's end; VN's next line opens with them
            m = fold(wb[-k:])
            if edge(next_vn, k, False) == m and edge(next_rd, k, False) != m:
                return True
        if len(wb) > k and wb[k:] == wa:        # (c) the reader's start; VN's line before ends with them
            m = fold(wb[:k])
            if edge(prev_vn, k, True) == m and edge(prev_rd, k, True) != m:
                return True
        if len(wa) > k and wa[k:] == wb:        # (d) VN's start; the print's line before ends with them
            m = fold(wa[:k])
            if edge(prev_rd, k, True) == m and edge(prev_vn, k, True) != m:
                return True
    return False


def fresh_page(page_lines):
    """Each line's card text as line_review.build makes it, over the whole page (it moves
    leading numbers and numbers the note marks page by page): {id: (vn, base, boxes)}."""
    ls = json.loads(json.dumps(page_lines))
    LR.lead_numbers(ls)
    ents = []
    for l in ls:
        if not l["vn"] or not l["ocr"]:
            continue
        by_box = {tuple(b): raw for raw, b in l["ocr"]}
        kept = [(d, b) for w, b in l["vn"] if (d := LR.diplomatic(w, by_box.get(tuple(b), "") if b else "")).strip()]
        if kept:
            ents.append({**l, "base": LR.guillemets(" ".join(w for w, _ in kept)), "_boxes": [b for _, b in kept]})
    LR.number_notes(ents)
    return {e["id"]: (e["vn"], e["base"], e["_boxes"]) for e in ents}


def heading_broken(base, rd, next_rd, next_vn):
    """A heading in capitals that VN and the print break over two lines at different words:
    the longer side's rest opens the other side's next line ("SUMMA TEXTUS LIBRI PRIMI" |
    "PHYSICORUM ARISTOTELIS" against VN's one line)."""
    a, b = flat(base).rstrip("†.¹²³⁴⁵⁶⁷⁸⁹⁰"), flat(rd).rstrip(".")
    for long, short, nxt in ((a, b, next_rd), (b, a, next_vn)):
        if short and long != short and long.startswith(short + " "):
            rest = letters(long[len(short):]).lower()
            if rest and letters(nxt).lower().startswith(rest):
                return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("qdir"); ap.add_argument("rulings"); ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    qp = Path(a.qdir) / "queue.json"
    q = json.load(open(qp))
    ruled = json.load(open(a.rulings)) if Path(a.rulings).exists() else {}
    led = json.load(open(W / "ledger-lines.json"))
    lines = [json.loads(l) for l in open(W / "cmp-kraken/lines.jsonl", encoding="utf-8")]
    if Path(led["made_from"]).resolve() != (W / "cmp-kraken/lines.jsonl").resolve():
        raise SystemExit(f"ledger-lines.json was made from {led['made_from']}: rerun build_ledger.py")
    by_id = {l["id"]: l for l in lines}
    order = sorted(lines, key=lambda l: (l["tome"], l["page"], l["col"], l["line"]))
    pos = {l["id"]: i for i, l in enumerate(order)}
    vtext = lambda l: " ".join(w for w, _ in l["vn"]) if l else ""
    rtext = lambda l: " ".join(w for w, _ in l["ocr"]) if l else ""
    foot = set(led["footnotes"])
    pages = collections.defaultdict(list)
    for l in lines:
        pages[(l["tome"], l["page"])].append(l)
    cache = {}
    refreshed = 0
    keep, gone, why = [], [], collections.Counter()
    for e in q["entries"]:
        if e["id"] in ruled or "gap" in e:
            keep.append(e); why["kept: ruled, or a gap card"] += 1
            continue
        ln = by_id.get(e["id"])
        if ln is None:
            keep.append(e); why["kept: line not in lines.jsonl (look)"] += 1
            continue
        # VN's words afresh, shown as line_review.build shows them
        pk = (ln["tome"], ln["page"])
        if pk not in cache:
            cache[pk] = fresh_page(pages[pk])
        vn, base, boxes = cache[pk].get(e["id"], ([], "", []))
        if base != e["base"]:
            why["VN's words changed by the new line build"] += 1
            if not e.get("crop_box"):
                keep.append(e); why["kept: VN changed but the card has no crop_box (look)"] += 1
                continue
            box = e["crop_box"]; w = box[2] - box[0]
            e["vn_x"] = [None if not b else [max(0, (b[0] - box[0]) / w), min(1, (b[2] - box[0]) / w)] for b in boxes]
            e["vn"], e["base"] = vn, base
            refreshed += 1
        rd = " ".join(w for w, _ in e["ocr"])
        i = pos[e["id"]]
        prv = order[i - 1] if i and order[i - 1]["tome"] == ln["tome"] else None
        nxt = order[i + 1] if i + 1 < len(order) and order[i + 1]["tome"] == ln["tome"] else None
        caps = [c for c in base if c.isalpha()]
        reason = None
        if e["id"] in foot:
            reason = "footnote"
        elif len(caps) >= 4 and all(c.isupper() for c in caps) and heading_broken(base, rd, rtext(nxt), vtext(nxt)):
            reason = "heading"
        elif not base.strip():
            reason = None
        elif flat(base) == flat(rd):
            reason = "same"
        elif split_only(base, rd, vtext(prv), vtext(nxt), rtext(nxt), rtext(prv)):
            reason = "split"
        else:
            t = base
            rows = led["rows"].get(e["id"], [])
            doubtful = any(r.get("review") or str(r.get("status") or "").startswith("check") for r in rows)
            for r in ([] if doubtful else rows):
                v = r["vn_reads"].replace("\\n", " ")
                pat = r"(?<!\w)" + re.escape(v) + r"(?!\w)"
                if v and re.search(pat, t):
                    t = re.sub(pat, lambda _: r["should_read"], t, count=1)
            if t != base and flat(t) == flat(rd):
                reason = "ledger"
        if reason:
            gone.append(dict(e, pruned=reason)); why["drop: " + reason] += 1
        else:
            keep.append(e); why["kept"] += 1
    for k, v in sorted(why.items()):
        print(f"{v:5d}  {k}")
    for r in ("footnote", "heading", "same", "ledger", "split"):
        for e in [e for e in gone if e["pruned"] == r][:3]:
            print(f"  {r:8s} {e['id']}: VN {e['base'][:55]!r} | reader {' '.join(w for w, _ in e['ocr'])[:55]!r}")
    if a.write and (gone or refreshed):
        shutil.copy(qp, Path(a.qdir) / "queue.pre-prune.json")
        q["entries"] = keep
        if gone:
            q["pruned"] = q.get("pruned", []) + gone
        qp.write_text(json.dumps(q, ensure_ascii=False, indent=0))
        print(f"wrote {qp}: {len(keep)} cards, {len(gone)} moved to 'pruned', {refreshed} refreshed")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        assert split_only("cometa generatur, magna copia", "cometa generatur, magna copia exhala-", "", "exhalationum maior", "")
        assert split_only("cometa generatur, magna copia exhalationum", "cometa generatur, magna copia exhala-", "", "", "tionum maior")
        assert split_only("est in materia", "tur est in materia", "educatur", "", "", "ex illa edu-")
        assert not split_only("ratio", "est ratio", "quae est", "", "", "quae est")   # the print has "est" twice
        assert heading_broken("SUMMA TEXTUS LIBRI PRIMI PHYSICORUM", "SUMMA TEXTUS LIBRI PRIMI", "PHYSICORUM ARISTOTELIS", "")
        assert not heading_broken("DE ANIMA RATIONALI", "DE ANIMA", "Quaeritur, an", "")
        assert not heading_broken("BONUM", "MALUM", "", "") and not heading_broken("NIHIL OMINUS", "NIHILOMINUS", "", "")
        assert not split_only("est in materia", "et est in materia", "educatur", "", "")
        assert not split_only("copia", "copia exhala-", "", "aliud", "")
        assert not split_only("cum ipsa met", "cum ipsa-", "", "", "met rei")   # VN's space may be the error
        assert flat("NIHIL OMINUS SIT") != flat("NIHILOMINUS SIT") and flat("quod « qui-") == flat("quod «qui")
        assert split_only("licet intentionaliter movent sensus, quod", "licet intentionaliter movent sensus,", "", "in ly motivum imbibitur, in re-", "quod in ly motivum imbibitur, in re-")  # (a)
        assert not split_only("licet movent quod", "licet movent", "", "quod in", "quod in")   # VN's next line has it too
        assert split_only("licet movent", "licet movent Sensus,", "", "sensus, quod", "in re-")   # (b), case folded
        assert not split_only("licet movent", "licet movent sensus", "", "sensus, quod", "sensus quod")
        assert split_only("quolibet alio obiecto simplici, illum", "aut quolibet alio obiecto simplici, illum", "operatio homine v. g. aut", "", "", "operatio homine v. g-")   # (c), t1-p0248-R-18
        assert not split_only("quolibet alio", "aut quolibet alio", "operatio aut", "", "", "operatio aut")
        assert split_only("aut quolibet alio", "quolibet alio", "x", "", "", "x aut")   # (d)
        assert not split_only("aut quolibet alio", "quolibet alio", "x aut", "", "", "x aut")
        assert not split_only("nem sensitivam", "tionem sensitivam", "operatio-", "", "", "operatio-")   # the print's line before has the letters too
        assert not split_only("est ratio", "et est ratio", "haberet", "", "", "haberetica")   # a word's tail is not the word
        assert not split_only("a b c d e", "a b", "", "c d e x", "c d e x")   # more than three words
        print("selftest ok")
    else:
        main()
