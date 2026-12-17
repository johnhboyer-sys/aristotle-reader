"""Which pages to learn from and test on.  Learning: 24 columns spread over tome 1, one a page, left
and right in turn, the pilot's pages left out.  Testing: the pages with most machine corrections John
has confirmed (quick-check p131-p137), so that VN's wrong words can be set back in."""
import json, re
from columns import S, ROOT

PILOT = set(range(813, 825))
LEARN = [(p, "LR"[k % 2]) for k, p in enumerate(
    [62, 98, 131, 160, 192, 222, 262, 300, 331, 363, 397, 428, 455, 490, 520, 552, 588, 612, 645, 680, 716, 750, 780, 856])]

# columns rich in the capitals, digits and marks those 24 hold too few of (chosen by count,
# 2026-12-17; none from pp. 105-125, where the names of the syllogisms give italic capitals)
RARE = [(688, "R"), (391, "L"), (74, "R"), (269, "R"), (620, "L"), (324, "L"), (444, "R"), (319, "R"), (681, "R"),
        (595, "R"), (786, "L"), (371, "R"), (519, "L"), (827, "R"), (304, "R"), (746, "R"), (640, "R"), (792, "L"),
        (268, "R"), (565, "R"), (636, "R"), (679, "L"), (580, "R"), (639, "L"), (485, "R")]


# columns with a word in œ
JOINS = [(57, "L"), (60, "R"), (164, "R"), (267, "R"), (299, "L"), (312, "R"), (356, "R"), (374, "L"), (423, "L"),
         (447, "R"), (448, "L"), (464, "L"), (464, "R"), (466, "R"), (501, "R"), (581, "L"), (582, "L"), (583, "R"),
         (592, "L"), (600, "R"), (673, "L"), (679, "L"), (726, "R"), (828, "R"), (838, "R"), (869, "L"), (870, "L")]


def confirmed() -> dict:
    """{line id: (VN's word, the word John confirmed)} for one-word corrections on body lines."""
    out = {}
    for n in range(131, 138):
        q = json.load(open(next((S / "john-q").glob(f"p{n}-*/queue.json")), encoding="utf-8"))
        st = json.load(open(ROOT / f"docs/jst/rulings/quick-check-p{n}.json", encoding="utf-8"))
        bad = {*st["wrong"], *st.get("flagged", [])}
        for e in q["entries"]:
            m = re.search(r"“(\S+)” → “(\S+)”", e["bin"])
            if m and e["id"] not in bad and "-n" not in e["id"]:
                out[e["id"]] = (m[1], m[2])
    return out


def test_pages(n=30) -> list[int]:
    import collections
    c = collections.Counter(int(i[4:8]) for i in confirmed())
    ban = PILOT | {p for p, _ in LEARN + RARE + JOINS}
    return sorted([p for p, _ in c.most_common() if p not in ban][:n])


if __name__ == "__main__":
    print(*sorted({p for p, _ in LEARN + RARE} | PILOT | set(test_pages())))
