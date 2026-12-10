"""Footnotes: VN's note words against the ink (align_check on notes_lines.py's lines),
kraken's reading and Opus's cold reading, by align_adjudicate.decide.

    python3 -I docs/jst/sweeps/notes_ink_adjudicate.py

Inputs: scan/work/notes-ink/lines.jsonl, the align_check run in notes-ink/run (Kaggle
kernel jst-notes), Opus's readings (opus-read/notes*/chunk-*.jsonl), and the earlier
three-way comparison (sweeps/notes-adj.jsonl: 41 vn-wrong, 359 john).
0. A line where under SHARE of VN's words are in kraken's reading is placement, not VN's
   text (body lines at a column's foot filed as notes); a low word at a line's edge that
   kraken read on the neighbouring line spilled there. decide() is followed by numbers():
   a citation number or roman numeral both readers read as another of its length. Neither is decided.
1. Each VN word scored below 0.5 (letters or digits; the print's note number is not
   VN's) goes to decide(): vn-right, vn-wrong (a verdict), john (a card); on a line
   Opus has not read, to the list for a cold read (notes-ink/need-opus.json).
2. The earlier comparison's places: a word VN has that the ink supports (0.5 or more)
   settles a "john" place for VN; an earlier vn-wrong whose VN word the ink supports
   goes to a card (the readers against the ink); a place where VN lacks the print's word
   stays a card (the ink check scores VN's words, so it cannot see a word VN lacks).
Writes notes-ink/adj-*.jsonl and docs/jst/rulings/notes-vn-wrong-1.jsonl ({id, pos, vn,
print, ...}: the ledger finds VN's word by its place in the note), and prints the counts.
"""
import collections, glob, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import align_adjudicate as AA  # noqa: E402
import badbox_triage as BT  # noqa: E402
sys.path.insert(0, str(HERE.parent / "compare"))
import compare_vn_ocr as C  # noqa: E402

W = AA.W
ROOT = W.parents[3]
NI = W / "notes-ink"
BASIS = "machine: footnotes, ink check, kraken and Opus against VN (not spot-checked)"
NUM = re.compile(r"[\dIl]{1,2}\)|[es]\)")
WIDE = {"notes4", "notes5"}   # Opus reads from page-wide note crops (notes_lines.py); the rest are column-width
SHARE = 0.6   # under this share of VN's words in kraken's reading, VN's words are not this line's


def share(vn_words, read):
    k = collections.Counter(AA.core(w) for w in read.split() if AA.core(w))
    v = [AA.core(w) for w in vn_words if AA.core(w)]
    hit = 0
    for c in v:
        if k[c] > 0:
            k[c] -= 1; hit += 1
    return hit / len(v) if v else 0.0


ROMAN = re.compile(r"[ivxlc]+")


def numbers(x, opus, cls, p):
    """decide()'s likeness test means nothing for numbers: VN's 13 and the print's 18 are
    as unlike as 13 and 77. A citation number or roman numeral that kraken and Opus both
    read as one other of its kind and length, Opus sure: VN wrong."""
    v = AA.core(x["vn"])
    kind = (lambda w: w.isdigit()) if v.isdigit() else (lambda w: bool(ROMAN.fullmatch(w))) if ROMAN.fullmatch(v) else None
    if not kind:
        return cls, p
    ow = {AA.core(w): w for w in opus["text"].split()}
    unsure = {AA.core(w) for w in opus.get("unsure", [])}
    vn_line = {AA.core(w) for w in x["vn_line"].split()}
    hits = {AA.core(w) for w in x["kraken"].split()} - vn_line
    hits = [h for h in hits if h in ow and h not in unsure and kind(h) and len(h) == len(v) and h != v]
    return ("vn-wrong", ow[hits[0]]) if len(hits) == 1 else (cls, p)


def misprint(vn, pr, lex):
    """A verdict on a word (three letters or more) is John's: the print's word may be Reiser's
    misprint that VN mended (apnd for apud; substantis, a Latin form, for the title's
    substantiis). Digits, numerals, and column letters stay machine; so does cœl- for VN's
    cael-/cæl-, which John ruled a VN error."""
    v, q = C.fold(vn), C.fold(pr or "")
    if len(v) < 3 or re.fullmatch(r"[ivxlc]+", v):
        return False
    return not (re.match(r"c(ae|æ)l", vn.lower()) and pr.lower().startswith("cœl"))


def neighbour_ids(i):
    t, p, c, n = i.split("-")
    return f"{t}-{p}-{c}-n{int(n[1:]) - 1:02d}", f"{t}-{p}-{c}-n{int(n[1:]) + 1:02d}"


def main():
    AA.selftest()
    t = {"vn": "13.", "kraken": "1) c. 18.", "vn_line": "1) c. 13."}
    assert numbers(t, {"text": "1) c. 18.", "unsure": []}, "john", None) == ("vn-wrong", "18.")
    assert numbers(dict(t, vn="c."), {"text": "1) c. 18.", "unsure": []}, "john", None) == ("john", None)
    t = {"vn": "II.", "kraken": "(Le VI. 333.", "vn_line": "(Le II. 333."}
    assert numbers(t, {"text": "(Le VI. 333.", "unsure": []}, "john", None) == ("vn-wrong", "VI.")
    lines = {l["id"]: l for l in map(json.loads, open(NI / "lines.jsonl", encoding="utf-8"))}
    run = BT.load(NI / "run")
    if set(run) != set(lines):
        raise SystemExit(f"run has {len(run)} lines, notes_lines.py {len(lines)}: examined nothing")
    opus = {}
    for f in sorted(glob.glob(str(W / "opus-read/notes*/chunk-*.jsonl"))):   # notes4 last: it wins
        wide = Path(f).parent.name in WIDE
        for l in open(f, encoding="utf-8"):
            try:
                r = json.loads(l); opus[r["id"]] = dict(r, wide=wide)
            except (ValueError, KeyError):
                pass
    out, need, tally = collections.defaultdict(list), set(), collections.Counter()
    lex = C.load_lexicon(C.LEXICON)
    score = {}   # (line, VN word core) -> lowest score of that word on the line
    for i, l in lines.items():
        words = run[i].get("words")
        if not words:
            tally["lines kraken did not score"] += 1; continue
        if len(words) != len(l["vn"]):
            raise SystemExit(f"{i}: {len(words)} scored words, {len(l['vn'])} VN words")
        kr = run[i].get("read") or ""
        vn_line = " ".join(w for w, _ in l["vn"])
        if share([w for w, _ in l["vn"]], kr) < SHARE:
            # a body line at the column's foot filed as a note, or VN's notes set off by a
            # line: placement, not VN's text
            tally["lines whose VN words are not kraken's (placement)"] += 1
            for w in words:
                if AA.core(w["w"]):
                    score.setdefault((i, AA.core(w["w"])), None)
            continue
        up, dn = neighbour_ids(i)
        near = {e: {AA.core(x) for x in (run.get(n, {}).get("read") or "").split()} for e, n in (("first", up), ("last", dn))}
        for k, (w, pos) in enumerate(zip(words, l["vn_pos"])):
            c = AA.core(w["w"])
            if not c or (k == 0 and pos is None and NUM.fullmatch(l["vn"][0][0])):
                continue
            s = w["score"] if w["score"] is not None else 1.0
            score[(i, c)] = min(score.get((i, c), 1.0), s)
            if s >= 0.5:
                continue
            kcores = {AA.core(x) for x in kr.split()}
            # a run of VN's words past the last (or before the first) word kraken read here,
            # read by kraken on the next (or last) line: VN's words spilled across the break
            inside = [j for j, ww in enumerate(words) if AA.core(ww["w"]) in kcores]
            edge = "first" if inside and k < inside[0] else "last" if inside and k > inside[-1] else None
            if edge and c not in kcores and c in near[edge]:
                tally["low: VN's word spilled from the next or last line"] += 1; continue
            tally["low VN words"] += 1
            x = {"id": i, "vn": w["w"], "pos": pos, "kraken": kr, "vn_line": vn_line}
            if i not in opus:
                need.add(i); out["need-opus"].append(x); continue
            cls, p = AA.decide(x, opus[i])
            if cls == "john":
                cls, p = numbers(x, opus[i], cls, p)
            if cls == "vn-wrong" and pos is None:
                cls = "john"   # half of a split word: no place in VN's note to edit
            if cls == "vn-wrong" and misprint(x["vn"], p, lex):
                cls = "john"; tally["vn-wrong on a word, held for John"] += 1
            if cls == "john" and not opus[i]["wide"]:
                # Opus read this line from a column-width crop, which stops at the gutter
                # where the note runs on: read it again from the page-wide crop
                need.add(i); out["need-opus"].append(x); continue
            out[cls].append(dict(x, opus=opus[i]["text"], print=p))
    # the earlier three-way comparison's places
    for x in map(json.loads, open(W / "sweeps/notes-adj.jsonl", encoding="utf-8")):
        vws = [AA.core(w) for w in x["vn"].split() if AA.core(w)]
        got = [score.get((i, v)) for v in vws for i in x["lines"] if score.get((i, v)) is not None]
        if not vws:
            out["earlier-card"].append(dict(x, why="VN lacks the print's words: the ink check cannot see it"))
        elif not got:
            out["earlier-card"].append(dict(x, why="VN's word not on the lines the ink check scored"))
        elif min(got) >= 0.5:
            out["earlier-vn-right" if x["class"] == "john" else "earlier-card"].append(
                dict(x, why="the ink supports VN's word" + ("" if x["class"] == "john" else ", against two readers")))
        else:
            out["earlier-low"].append(x)   # decided in step 1 with the same line's reading
    recs = [{"id": x["id"], "pos": x["pos"], "vn": x["vn"].strip(AA.STOPS), "print": x["print"].strip(AA.STOPS),
             "opus_line": x["opus"], "class": "note", "basis": BASIS,
             "verdict": "machine: ink check (VN word scored below 0.5), kraken and Opus read the print otherwise"}
            for x in out["vn-wrong"]]
    (ROOT / "docs/jst/rulings/notes-vn-wrong-1.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs))
    for k, v in out.items():
        with open(NI / f"adj-{k}.jsonl", "w") as f:
            f.write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in v))
    (NI / "need-opus.json").write_text(json.dumps(sorted(need)))
    print(len(lines), "note lines;", dict(tally), {k: len(v) for k, v in out.items()},
          "; lines needing a cold read:", len(need))


if __name__ == "__main__":
    main()
