"""John's rulings on footnote cards -> footnote verdicts for build_ledger.py (its notes()).

    python3 -I docs/jst/corrections/note_rulings.py QUEUE_DIR RULINGS.json OUT.jsonl [--selftest]

A note card's VN row is VN's words placed on the printed note line, each with its place in
VN's notes (notes_lines.py's vn_pos: section, note in section, word in note; None for the
print's note number, which VN does not carry). A ruling is the line as printed. The words
VN has and the ruling lacks or changes become verdicts {id, pos, vn, print}: a change, a
missing word (vn ""), or a word to drop (print "").

The row can hold words of the next or last note (placement): a ruling leaves those out,
and they are not VN's error. So only the card's own note is edited: the note most of the
row's placed words belong to. A change that touches another note's words, or runs across
two notes, is not made and goes to the check list (printed at the end and written beside
OUT with the suffix .check, which the ledger's glob does not take).
"""
import collections, difflib, json, re, sys, unicodedata
from pathlib import Path

NUM = re.compile(r"[\dIl]{1,2}\)|[es]\)")   # the print's note number (notes_lines.NUM)
SHARE = 0.6


def run(s):
    """Letters and digits in a row, VN's conventions aside (ae for æ, oe for œ)."""
    s = unicodedata.normalize("NFC", s).lower().replace("æ", "ae").replace("œ", "oe")
    return re.sub(r"[^a-z0-9]", "", s)

BASIS = "John, ruled against the print"


def verdicts(e, ruled, note_words=None):
    """note_words(sid, ni) -> VN's words of that note, to test a change against VN's text
    around it (a line's tail that VN has on the next line is placement)."""
    words = [w for w, _ in e["vn"]]
    pos = e["vn_pos"]
    numbered = bool(ruled.split()) and bool(NUM.fullmatch(ruled.split()[0]))
    new = [w for k, w in enumerate(ruled.split()) if not (k == 0 and NUM.fullmatch(w))]
    if words and words[0] and NUM.fullmatch(words[0]):
        words, pos = words[1:], pos[1:]
    # the card's own note: the one whose words the ruling keeps most of (a neighbour's
    # words placed on the line are left out of the ruling)
    keep = collections.Counter(new)
    hits = collections.Counter()
    for w, p in zip(words, pos):
        if p:
            hits[(p[0], p[1])] += 0
            if keep[w] > 0:
                keep[w] -= 1; hits[(p[0], p[1])] += 1
    if not hits:
        return [], [{"id": e["id"], "why": "no VN word on the card has a place in VN's notes"}]
    own = max(hits, key=lambda k: (hits[k], -min(i for i, p in enumerate(pos) if p and (p[0], p[1]) == k)))
    n_own = sum(1 for p in pos if p and (p[0], p[1]) == own)
    if n_own and hits[own] / n_own < SHARE and len(new) > 2 and not numbered:
        return [], [{"id": e["id"], "why": "the ruling keeps few of the note's words: a line of the text filed as a note?", "ruled": ruled}]
    nw = note_words(*own) if note_words else None
    if nw is not None and run(" ".join(new)) and run(" ".join(new)) in run(" ".join(nw)):
        return [], []    # VN's note has the printed line: the card's differences are placement
    nums = lambda ws: {re.sub(r"\D", "", w) for w in ws if re.search(r"\d", w)}
    if nw is not None and len(nums(new)) >= 2 and not nums(new) & nums(nw):
        return [], [{"id": e["id"], "why": "none of the print's numbers is in VN's note: another note?", "ruled": ruled, "vn_note": " ".join(nw)}]
    out, check = [], []
    for tag, a0, a1, b0, b1 in difflib.SequenceMatcher(None, words, new, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        span = [p for p in pos[a0:a1]]
        if tag in ("replace", "delete"):
            if any(p is None for p in span):
                if all(p is None for p in span) and tag == "replace" and a1 - a0 == 1 and a0 == 0:
                    continue    # the note number, which VN does not carry
                # the print's number against VN's own (they differ where VN's row starts in the
                # wrong note): set the number aside and go on with the words
                keep_k = [k for k in range(a0, a1) if pos[k]]
                if not keep_k:
                    continue
                a0 = keep_k[0]; b0 = min(b0 + 1, b1); span = pos[a0:a1]
                if [w.strip("*") for w in words[a0:a1]] == [w.strip("*") for w in new[b0:b1]]:
                    continue
                if any(p is None for p in span):
                    check.append({"id": e["id"], "why": "a word without a place in VN's notes", "vn": words[a0:a1], "print": new[b0:b1]}); continue
            if {(p[0], p[1]) for p in span} != {own}:
                # another note's words placed on this line are placement, not VN's error: set
                # them aside, and change only the card's own note's words in the span
                mine = [k for k in range(a0, a1) if (pos[k][0], pos[k][1]) == own]
                if not mine:
                    if tag == "delete":
                        continue
                    tag, a0, a1 = "insert", a1, a1    # the print's words go into the own note
                elif mine != list(range(mine[0], mine[-1] + 1)):
                    check.append({"id": e["id"], "why": "the own note's words are split by another note's", "vn": words[a0:a1], "print": new[b0:b1]}); continue
                else:
                    a0, a1 = mine[0], mine[-1] + 1
                    span = pos[a0:a1]
                    if tag == "delete" or not new[b0:b1]:
                        tag = "delete"
        if tag in ("replace", "delete"):
            if [p[2] for p in span] != list(range(span[0][2], span[0][2] + len(span))):
                check.append({"id": e["id"], "why": "VN's words are not in a row", "vn": words[a0:a1], "print": new[b0:b1]}); continue
            out.append({"id": e["id"], "pos": span[0], "vn": " ".join(words[a0:a1]), "print": " ".join(new[b0:b1])})
            continue
        if tag == "insert":   # before the next VN word of the card's own note
            nxt = next((p for p in pos[a0:] if p and (p[0], p[1]) == own), None)
            if nxt is None:
                prev = next((p for p in reversed(pos[:a0]) if p and (p[0], p[1]) == own), None)
                if prev is None:
                    check.append({"id": e["id"], "why": "no word of the note to place the insertion by", "print": new[b0:b1]}); continue
                # at the note's end: the print's words may be VN's next line, placed elsewhere
                check.append({"id": e["id"], "why": "words after the note's last word on the line", "print": new[b0:b1]})
            else:
                out.append({"id": e["id"], "pos": nxt, "vn": "", "print": " ".join(new[b0:b1])})
    own_k = [k for k, p in enumerate(pos) if p and (p[0], p[1]) == own]
    edge = {tuple(pos[own_k[0]]), tuple(pos[own_k[-1]])} if own_k else set()
    kept = []
    for v in out:
        nv, np_ = len(v["vn"].split()), len(v["print"].split())
        if nv > 3 or abs(nv - np_) > 3:
            check.append({"id": v["id"], "why": "a change of many words: a line break's spill, or VN's own text?", "vn": v["vn"], "print": v["print"]}); continue
        last = list(v["pos"][:2]) + [v["pos"][2] + max(nv, 1) - 1]
        if not v["print"] and (tuple(v["pos"]) in edge or tuple(last) in edge):
            check.append({"id": v["id"], "why": "VN's words at the line's edge, not in the print's line: the next or last line's?", "vn": v["vn"]}); continue
        if run(v["vn"]) == run(v["print"]):
            continue    # VN's conventions only: stars, ae for æ, its quotation marks
        if nw is not None and v["pos"][:2] == list(own):
            wi = v["pos"][2]; n = len(v["vn"].split())
            after = run(" ".join(nw[wi:wi + n + 15])); before = run(" ".join(nw[max(0, wi - 15):wi + n]))
            if len(run(v["print"])) > len(run(v["vn"])) and (after.startswith(run(v["print"])) or before.endswith(run(v["print"]))):
                continue    # VN has the print's words right there, placed on the next or last line
        v.update({"class": "note", "basis": BASIS, "verdict": "John's ruling on the footnote card", "opus_line": ruled})
        kept.append(v)
    return kept, check


def selftest():
    e = {"id": "t1-p0001-L-n00", "vn": [["1)", None], ["c.", None], ["13.", None]], "vn_pos": [None, [5, 0, 0], [5, 0, 1]]}
    assert [(v["vn"], v["print"]) for v in verdicts(e, "1) c. 18.")[0]] == [("13.", "18.")]
    e = {"id": "x", "vn": [["5)", None], ["c.", None]], "vn_pos": [None, [5, 2, 0]]}
    v = verdicts(e, "5) l. c.")[0]
    assert [(x["vn"], x["print"], x["pos"]) for x in v] == [("", "l.", [5, 2, 0])]
    e = {"id": "x", "vn": [["1)", None], ["(1094", None], ["a", None], ["1).", None], ["Conf.", None]],
         "vn_pos": [None, [5, 0, 0], [5, 0, 1], [5, 0, 2], [5, 1, 0]]}
    v, c = verdicts(dict(e, vn=e["vn"] + [["l.", None], ["13.", None]], vn_pos=e["vn_pos"] + [[5, 1, 1], [5, 1, 2]]), "1) Conf. l. 13.")
    assert v == [] and c == [], (v, c)    # the last note's words, left out by the ruling: placement
    e = {"id": "x", "vn": [["1)", None], ["c.", None], ["13.", None]], "vn_pos": [None, [5, 0, 0], [5, 0, 1]]}
    v, c = verdicts(e, "1) c. 13. sq.")    # words after the note's last word: checked by hand
    assert v == [] and [x["why"] for x in c] == ["words after the note's last word on the line"], (v, c)
    e = {"id": "x", "vn": [["9)", None], ["189).", None], ["dist.", None], ["12.", None]], "vn_pos": [None, [5, 0, 4], [5, 1, 0], [5, 1, 1]]}
    v, c = verdicts(e, "9) 2. dist. 12.")
    assert [(x["vn"], x["print"], x["pos"]) for x in v] == [("", "2.", [5, 1, 0])] and not c, (v, c)
    e = {"id": "x", "vn": [["1)", None], ["I.", None], ["153.", None], ["n.", None]], "vn_pos": [None, [7, 7, 1], [7, 7, 2], [7, 7, 3]]}
    v, c = verdicts(e, "1) I. 319. n. 356.", lambda sid, ni: "Le I. 153. n. 16.".split())
    assert v == [] and c and c[0]["why"].startswith("none of the print's numbers"), (v, c)
    print("selftest passed")


def main():
    selftest()
    if "--selftest" in sys.argv:
        return
    qdir, rf, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    lines = {}
    for l in open(Path(__file__).resolve().parents[3] / "sources/john-of-st-thomas-vetera-novis/scan/work/notes-ink/lines.jsonl", encoding="utf-8"):
        r = json.loads(l); lines[r["id"]] = r
    q = {e["id"]: e for e in json.loads((qdir / "queue.json").read_text())["entries"]}
    import os
    root = Path(__file__).resolve().parents[3]; os.chdir(root)
    sys.path.insert(0, str(root / "docs/jst/sweeps"))
    from notes_compare import vn_notes
    notes, n_in = {}, collections.Counter()
    for tome in ("t1", "t2", "t3"):
        for sid, text in vn_notes(tome):
            ni = n_in[sid]; n_in[sid] += 1
            notes[(sid, ni)] = text.split()
    note_words = lambda sid, ni: notes.get((sid, ni))
    rulings = json.loads(rf.read_text())
    tally, recs, checks = collections.Counter(), [], []
    made = set()    # verdicts already in the other footnote files: John's ruling confirms them
    for f in sorted(out.parent.glob("notes-vn-wrong-*.jsonl")):
        if f != out:
            for l in open(f, encoding="utf-8"):
                x = json.loads(l); made.add((x["id"], tuple(x["pos"])))
    for i, r in rulings.items():
        if r["verdict"] == "flag":
            tally["flags (print-check list)"] += 1; continue
        if r.get("as_is") or not r.get("detail"):
            tally["VN as is"] += 1; continue
        e = q.get(i) or {"id": i}
        e = dict(e, vn=lines[i]["vn"], vn_pos=lines[i]["vn_pos"])
        v, c = verdicts(e, r["detail"], note_words)
        dup = [x for x in v if (x["id"], tuple(x["pos"])) in made]
        tally["confirm an earlier verdict"] += len(dup)
        v = [x for x in v if x not in dup]
        tally["ruled lines"] += 1; tally["verdicts"] += len(v); tally["to check"] += len(c)
        recs += v; checks += c
    with open(out, "w") as f:
        for v in recs:
            f.write(json.dumps(v, ensure_ascii=False) + "\n")
    with open(out.with_suffix(".check"), "w") as f:
        for c in checks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    print(dict(tally))
    for c in checks:
        print("  check:", c)


if __name__ == "__main__":
    main()
