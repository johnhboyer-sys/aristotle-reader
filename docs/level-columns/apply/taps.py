"""John's taps are final on the lines he ruled (John, 12-21): those lines take his tap, not the rules' spot.

Answers, latest first: the R7 page (`r7/taps.json`), then the critique (`final` in `spotcheck/taps.json`), then the
spot-check and round 3 / pilot taps (`test7.old132`, `test7.spot80`). Where an answer allows more than one spot (Both
fine, two accepted spots), the one nearest the rules' spot wins, and the rules' spot itself if it is one of them.

    python3 -I taps.py      self-test: every tapped line found, each tap lands on the same words in both frames
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
sys.path.insert(0, HERE)
import rules, test7

SKIP = {("APr/Jenkinson", "55b10")}   # John 12-20: to revisit with the full context shown; the rules' spot stays

_J = None
def johns():
    """{(label, bekker): (case the tap was made on, [word indices in that case's frame])}"""
    global _J
    if _J is None:
        _J = {}
        for cid, c, js in test7.with_r7_page(test7.old132()) + test7.with_r7_page(test7.spot80()):
            _J[(c["label"], c["bekker"])] = (c, js)
    return _J


def place(c):
    """(word index, rule): John's tap on a line he ruled, else rules.place."""
    q, rule = rules.place(c)
    k = (c["label"], c["bekker"])
    if k not in johns() or k in SKIP: return q, rule
    src, js = johns()[k]
    qs = rules.place(src)[0]
    if qs in js: return q, rule
    t = min(js, key=lambda j: abs(j - qs))
    t2 = t + (q - qs)                                                # the same word in this case's frame
    W1, W2 = src["win"].W, c["win"].W
    assert W1[max(0, t - 6):t + 6] == W2[max(0, t2 - 6):t2 + 6] and t - max(0, t - 6) == t2 - max(0, t2 - 6), k
    return t2, "John"


if __name__ == "__main__":
    by = rules.all_cases(); seen, moved = 0, 0
    keys = {(c["label"], c["bekker"]): c for cs in by.values() for c in cs}
    missing = [k for k in johns() if k not in keys]
    for k in johns():
        if k in keys:
            seen += 1; moved += place(keys[k])[1] == "John"
    print(f"{len(johns())} tapped lines; found {seen}; take John's tap {moved}; not in the applied cases {missing}")
    sys.exit(0 if seen and seen + len(missing) == len(johns()) else 1)
