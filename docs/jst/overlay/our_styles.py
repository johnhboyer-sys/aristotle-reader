"""The italic and bold marks of our text, carried to the printed lines (tome 1).

    KRAKEN_PYTHON docs/jst/overlay/our_styles.py        writes scan/work/overlay/our-styles.jsonl
    python3 -I docs/jst/overlay/our_styles.py --selftest

column_page.words drops VN's stars, so line-status has none.  Here the same corrected text is read
with them: every letter gets its style, and each printed line is found again by its letters, in order.
A row is {id, styles: [one for each word of `ours`: "", "italic", "bold", "both"]}; a line not found is
listed with styles null, never guessed."""
from __future__ import annotations
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "docs/jst/review"), str(ROOT / "docs/jst/corrections")]
S = ROOT / "sources/john-of-st-thomas-vetera-novis/scan/work"


def styled(s: str) -> list[tuple[str, str]]:
    """(letter, style) for each letter of VN's markdown, its notes left out.  A style ends with its paragraph."""
    s = re.sub(r"\^\[[^\]]*\]", "", s)
    out, it, bo, i = [], False, False, 0
    while i < len(s):
        if s.startswith("**", i): bo = not bo; i += 2; continue
        if s[i] == "*": it = not it; i += 1; continue
        if s.startswith("\n\n", i): it = bo = False
        if s[i].isalpha(): out += [(c, "both" if it and bo else "italic" if it else "bold" if bo else "") for c in s[i].lower()]
        i += 1
    return out


def carry(letters: list[tuple[str, str]], lines: list[tuple[str, str]], reach=6000) -> list[dict]:
    """Each line's words with the style most of their letters have."""
    text, at, out = "".join(c for c, _ in letters), 0, []
    for i, t in lines:
        want = "".join(c for c in t.lower() if c.isalpha())
        k = text.find(want, at, at + reach) if want else -1
        if k < 0 or len(want) < 6 and k > at + 40:
            out.append({"id": i, "styles": None if want else [""] * len(t.split())}); continue
        at, got = k, []
        for w in t.split():
            n = sum(c.isalpha() for c in w.lower()); st = [x for _, x in letters[at:at + n]]; at += n
            got.append(max(set(st), key=st.count) if st else "")
        out.append({"id": i, "styles": got})
    return out


def selftest():
    L = styled("Prima *Se-cunda*, ut^[nota *x*] **RATIO est** finis\n\n*aperta\n\nnova")
    assert "".join(c for c, _ in L) == "primasecundautratioestfinisapertanova"
    r = carry(L, [("a", "Prima Secun-"), ("b", "da, ut RATIO"), ("x", "nusquam hoc"), ("c", "est finis aperta nova")])
    assert [x["styles"] for x in r] == [["", "italic"], ["italic", "", "bold"], None, ["bold", "", "italic", ""]], r
    print("selftest ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest(); raise SystemExit
    import collections
    import column_page as CP, tome_align as T
    vn = CP.B.VN("t1")
    edits = [e for e in json.load(open(CP.W / "ledger-edits.json")) if e["tome"] == "t1"]
    letters = []
    for sid, a, b in T.pieces_of(vn, edits, T.load_moves(vn.tome)):
        if a != b:
            letters += styled(CP.corrected(vn, sid, a, b, edits)[0] + "\n\n")
    rows = [json.loads(l) for l in open(S / "line-status-t1.jsonl", encoding="utf-8")]
    got = carry(letters, [(r["id"], r["ours"]) for r in rows if r["ours"].strip()])
    with open(S / "overlay/our-styles.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(g, ensure_ascii=False) + "\n" for g in got)
    lost = [g["id"] for g in got if g["styles"] is None]
    print(len(letters), "letters;", len(got), "lines;", len(lost), "not found", lost[:12], dict(collections.Counter(s for g in got for s in g["styles"] or [])))
