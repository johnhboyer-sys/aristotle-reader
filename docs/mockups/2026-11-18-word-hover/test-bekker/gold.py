"""Gold for the Bekker-tick test: the printed line each of Ostwald's margin
numbers labels in NE Book I, as [start, end) character offsets in the chapter
English that cut.py aligns (book.py: footnote markers removed).

  cd /Users/johnboyer/Developer/aristotle-reader/pipeline && uv run python <this dir>/gold.py

The segment logic is pipeline/tools/model_test.py prepare_ostwald, unchanged:
raw marker offsets from parse_ostwald (not the corpus's ticks, which an Opus
reading pass placed), a right-margin number ends its line, a left-margin number
opens it, and only lines the transcription keeps whole (<= MAX_LINE chars) count.
Chapter lines come from the book file instead of build/stage1. The interval is
then moved from parse_ostwald's prose onto the book file's English by counting
non-space, non-footnote characters (the two texts agree on those; asserted), and
kept only if the printed line's words are found at the moved offset.

Writes gold-book1.json (holds Ostwald's text: gitignored).
"""
import json, re, sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
REPO = Path("/Users/johnboyer/Developer/aristotle-reader")
sys.path.insert(0, str(REPO / "pipeline"))
sys.path.insert(0, str(REPO / "pipeline" / "tools"))
sys.path.insert(0, str(HERE))
from aristotle_pipeline import stage1_ostwald as so
from model_test import MAX_LINE, line_interval
from book import FN, load

BOOKNO = 1


def is_tick(n):   # pipeline/aristotle_pipeline/align/glossing.py
    return n == 1 or n % 5 == 0


def printed_segments(md):
    """model_test.prepare_ostwald's loop: (book, chapter, citation) -> [(side, printed words)]."""
    segs, bk, chap, page = {}, None, None, None
    for raw in md.read_text(encoding="utf-8").splitlines():
        line = so._strip_markup(raw)
        if line == "## Footnotes" or so._FOOTNOTE_DEF.match(line):
            break
        if (mb := so._BOOK.match(line)):
            bk, chap = so._roman_int(mb.group(1)), None
            continue
        if (mc := so._CHAPTER.match(line)):
            chap = int(mc.group(1))
            continue
        if chap is None:
            continue
        words, toks = [], line.split()
        for i, tok in enumerate(toks):
            cit = None
            if so._PAGE.match(tok) and so._PAGE_LO <= int(tok[:-1]) <= so._PAGE_HI:
                page = tok
                cit = f"{page}1"
            elif (ml := so._LINE.match(tok)) and page is not None:
                cit = f"{page}{ml.group(1)}"
                if ml.group(2) and words:
                    words[-1] += ml.group(2)
            if cit is None:
                words.append(tok)
                continue
            if words:
                segs.setdefault((bk, chap, cit), []).append(("right", " ".join(words)))
            elif i == 0 and len(line) <= MAX_LINE:
                rest = []
                for t in toks[1:]:
                    if so._LINE.match(t) or so._PAGE.match(t):
                        break
                    rest.append(t)
                segs.setdefault((bk, chap, cit), []).append(("left", " ".join(rest)))
            else:
                segs.setdefault((bk, chap, cit), []).append(("right", ""))
            words = []
    return segs


def nonspace(text, skip=None):
    """Offsets of the non-space characters of text (skipping chars inside footnote markers)."""
    out = []
    for i, ch in enumerate(text):
        if ch.isspace() or (skip and skip[i]): continue
        out.append(i)
    return out


def main():
    md = REPO / "sources" / "ostwald" / "ostwald-ethics.md"
    prose, align, *_ = so.parse_ostwald(md)
    segs = printed_segments(md)
    chapters = load()
    out, dropped, by_ch = [], Counter(), {}
    for ch in chapters:
        c = int(ch["chapter"])
        text = prose[(BOOKNO, c)]
        eng = ch["english"]
        infn = [False] * len(text)
        for m in FN.finditer(text):
            for i in range(m.start(), m.end()): infn[i] = True
        P, E = nonspace(text, infn), nonspace(eng)
        assert [text[i] for i in P] == [eng[i] for i in E], f"ch {c}: prose and book English differ"

        def count_before(off):   # non-space, non-footnote chars of prose before off
            lo, hi = 0, len(P)
            while lo < hi:
                mid = (lo + hi) // 2
                if P[mid] < off: lo = mid + 1
                else: hi = mid
            return lo

        cits = list(ch["lines"])
        first = ch["tokens"][0]["cit"]
        raw_off = {}
        for a in align.get(f"{BOOKNO}:{c}", {}).get("anchors", []):
            raw_off.setdefault(a["citation"], []).append(a["offset"])
        gold, drop = [], Counter()
        for cit, offs in raw_off.items():
            n = int(re.match(r"\d+[ab](\d+)", cit).group(1))
            if cit not in cits or not is_tick(n):
                drop["not_a_tick_line_of_chapter"] += 1; continue
            if cit == first:
                drop["chapter_first_line"] += 1; continue
            seg_list = segs.get((BOOKNO, c, cit), [])
            if len(offs) != 1 or len(seg_list) != 1:
                drop["duplicate"] += 1; continue
            side, seg = seg_list[0]
            if not seg or len(seg) > MAX_LINE:
                drop["merged_or_empty"] += 1; continue
            start, end = line_interval(text, side, offs[0], seg)
            if " ".join(text[start:start + len(seg)].split()) != seg:
                drop["text_mismatch_prose"] += 1; continue
            # move [start, end) onto the book English: first and last printed character
            k0, k1 = count_before(start), count_before(end)
            if k1 <= k0:
                drop["empty_after_move"] += 1; continue
            s_e, e_e = E[k0], E[k1 - 1] + 1
            want = " ".join(FN.sub("", seg).split())
            if " ".join(eng[s_e:e_e].split()) != want:
                drop["text_mismatch_moved"] += 1; continue
            gold.append({"citation": cit, "start": s_e, "end": e_e, "side": side, "line": eng[s_e:e_e]})
        gold.sort(key=lambda g: g["start"])
        out.append({"chapter": ch["chapter"], "gold": gold})
        dropped += drop
        by_ch[ch["chapter"]] = (len(gold), dict(drop))
    (HERE / "gold-book1.json").write_text(json.dumps({"book": BOOKNO, "chapters": out}, ensure_ascii=False, indent=1))
    kept = sum(len(c["gold"]) for c in out)
    print(f"kept {kept} gold lines; dropped {sum(dropped.values())}: {dict(dropped)}")
    for chap, (k, d) in by_ch.items():
        print(f"  ch {chap:>2}: kept {k:>3}  dropped {d}")


if __name__ == "__main__":
    main()
