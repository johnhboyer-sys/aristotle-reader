"""Cards for printed text in the gaps Tesseract found no line in, where VN lacks it.

    uv run -q --with pillow python -I docs/jst/review/gap_cards.py OUT_DIR [--selftest]

Input: sweeps/skipped-lines.jsonl (skipped_lines.py) and Opus's transcriptions of each gap
crop, line above to line below (opus-read/gaps/chunk-*.jsonl, gap_crops.py). Each Opus line
is looked for in VN's running text 30 lines either side (letters only; VN's ae for æ, its
cael- for cœl-; a line's split word pieces left out). A gap whose lines VN all has is
dropped: VN has the text, Tesseract only missed the line. The rest become cards:

  VN row   VN's words placed on the line above through the line below, extended while
           the print's first or last words match VN's next ones (VN's placement can
           spill a line over)
  row 1    the print: Opus's lines, split words rejoined
  ink      the crop, drawn at line scale

Taking row 1 (key 1, Enter) rules that VN dropped the text; "VN as is" rules VN right.
"""
import json, re, sys, unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import line_review as LR  # noqa: E402

ROOT = HERE.parents[2]
S = ROOT / "sources/john-of-st-thomas-vetera-novis/scan"
W = S / "work"
WIN, MIN_RUN = 30, 6


def run(s):
    s = unicodedata.normalize("NFC", s).lower().replace("æ", "ae").replace("œ", "oe").replace("cael", "coel")
    return re.sub(r"[^a-z0-9]", "", s)


def join_lines(lines):
    """Opus's lines as words, a line-end hyphen's halves rejoined."""
    words = []
    for ln in lines:
        ws = ln.replace("[?]", "").split()
        if words and words[-1].endswith("-") and ws:
            words[-1] = words[-1][:-1] + ws.pop(0)
        words += ws
    return words


def core(lines, k):
    """Line k's letters less a split word's pieces at its ends."""
    ws = lines[k].replace("[?]", "").split()
    if ws and ws[-1].endswith("-"):
        ws = ws[:-1]
    if k and lines[k - 1].rstrip().endswith("-") and ws:
        ws = ws[1:]
    return run(" ".join(ws))


def missing(lines, vn_text):
    """Indices of Opus lines whose letters VN's text lacks (short lines aside)."""
    R = run(vn_text)
    return [k for k in range(len(lines)) if "[illegible]" not in lines[k]
            and len(core(lines, k)) >= MIN_RUN and core(lines, k) not in R]


def extend(base, prev_words, next_words, print_words):
    """VN's words for the card: base, plus VN's following words while they match the
    print's last words in order, and VN's preceding words likewise at the head."""
    pr = [run(w) for w in print_words]
    out = list(base)
    # tail: the print's words after the last one VN's base matches
    last = max((j for j, w in enumerate(pr) if out and w == run(out[-1])), default=None)
    if last is not None:
        j = last + 1
        for w in next_words:
            if j < len(pr) and run(w) == pr[j]:
                out.append(w); j += 1
            else:
                break
    first = min((j for j, w in enumerate(pr) if out and w == run(out[0])), default=None)
    if first is not None:
        j = first - 1
        for w in reversed(prev_words):
            if j >= 0 and run(w) == pr[j]:
                out.insert(0, w); j -= 1
            else:
                break
    return out


def selftest():
    lines = ["quod est falsum. Non ergo multipli-", "catur motus in actione et passione, et",
             "ad illa. Repugnat enim, quod aliquid", "sit genus ad duas species, et non"]
    vn = "spectu unius et eiusdem termini, quod est falsum. Non ergo sit genus ad duas species, et talium"
    assert missing(lines, vn) == [1, 2, 3], missing(lines, vn)     # line 3: VN lacks its "non"
    assert join_lines(lines)[5] == "multiplicatur"
    base = "quod est falsum. Non ergo sit genus ad duas".split()
    assert extend(base, ["termini,"], ["species,", "et", "talium"], join_lines(lines))[-2:] == ["species,", "et"]
    assert missing(["et totaliter deliberat."], "de quibus non perfecte et dominii") == [0]
    assert missing(["di-"], "") == []                                  # too short to test
    print("selftest passed")


def main():
    selftest()
    if "--selftest" in sys.argv:
        return
    from PIL import Image
    out = Path(sys.argv[1]); (out / "crops").mkdir(parents=True, exist_ok=True)
    order, by = [], {}
    for l in open(W / "cmp-kraken/lines.jsonl", encoding="utf-8"):
        r = json.loads(l); by[r["id"]] = r; order.append(r["id"])
    key = lambda i: (i[:2], int(i[4:8]), i[9], int(i[11:]))
    order.sort(key=key); ix = {i: k for k, i in enumerate(order)}
    reads = {}
    for f in sorted((W / "opus-read/gaps").glob("chunk-*.jsonl")):
        for l in open(f, encoding="utf-8"):
            try:
                r = json.loads(l); reads[r["id"]] = r
            except ValueError:
                pass
    gaps = [json.loads(l) for l in open(W / "sweeps/skipped-lines.jsonl", encoding="utf-8")]
    unread = [g["after"] for g in gaps if g["after"] not in reads]
    if unread:
        raise SystemExit(f"{len(unread)} gaps not read: {unread[:5]}")
    pdfs = {f"t{m.group(1)}": p for p in S.glob("*.pdf") if (m := re.search(r"\]-(\d)-", p.name))}
    vnw = lambda i: [w for w, _ in by[i]["vn"]]
    entries, tally = [], {"gaps": len(gaps), "VN has every line": 0, "no text": 0, "cards": 0}
    for g in gaps:
        lines = [x for x in reads[g["after"]]["lines"] if x.strip()]
        if len(lines) < 3:
            tally["no text"] += 1; continue
        if not (by[g["after"]]["vn"] and by[g["before"]]["vn"]):
            tally["VN has no text either side (front matter, indexes)"] = tally.get("VN has no text either side (front matter, indexes)", 0) + 1
            continue
        k = ix[g["after"]]
        near = [order[j] for j in range(max(0, k - WIN), min(len(order), k + WIN + 1)) if order[j][:2] == g["after"][:2]]
        miss = missing(lines, " ".join(" ".join(vnw(i)) for i in near))
        if not miss:
            tally["VN has every line"] += 1; continue
        a, b = by[g["after"]], by[g["before"]]
        pw = join_lines(lines)
        prev = [w for i in order[max(0, k - 3):k] for w in vnw(i)]
        kb = ix[g["before"]]
        nxt = [w for i in order[kb + 1:kb + 4] for w in vnw(i)]
        base = extend(vnw(g["after"]) + vnw(g["before"]), prev, nxt, pw)
        img = Image.open(LR.page_image(pdfs[a["tome"]], a["page"], W / "john-q/pages"))
        src = W / "opus-read/gaps" / next(p.parent.name for p in (W / "opus-read/gaps").glob(f"chunk-*/{g['after']}.png")) / f"{g['after']}.png"
        crop = Image.open(src); crop.save(out / "crops" / f"{g['after']}.png")
        lh = round(sum(r["lbox"][3] - r["lbox"][1] for r in (a, b)) / 2)
        entries.append({"id": g["after"], "tome": a["tome"], "page": a["page"], "col": a["col"], "line": a["line"],
                        "lbox": a["lbox"], "vn": [[w, None] for w in base], "base": " ".join(base),
                        "base_name": "VN", "ocr": [[w, None] for w in pw], "alt_name": "print (Opus)",
                        "vn_x": [None] * len(base), "crop": [crop.width, crop.height], "line_h": lh,
                        "gap": {"after": g["after"], "before": g["before"], "missing_lines": [lines[m] for m in miss],
                                "lines": lines},
                        "note": "lines no reader was shown: " + " / ".join(lines[m] for m in miss)})
        tally["cards"] += 1
    q = {"group": "JST · printed lines no reader saw, that VN lacks", "seed": 0, "n_diff": len(entries),
         "n_agree": 0, "entries": entries}
    (out / "queue.json").write_text(json.dumps(q, ensure_ascii=False, indent=0))
    print(tally)


if __name__ == "__main__":
    main()
