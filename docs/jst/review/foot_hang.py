"""Cards at a column's foot whose VN words run past the printed line.

When Tesseract boxed no line for the last printed line of a column, VN's words for
that line were placed on the line above, with no box (null).  The card then shows
VN running on past the ink, and Opus's line (correctly) without those words.  The
hanging words are VN's text of a line no reader saw: unchecked, never deleted.

    python3 -I foot_hang.py list            # every column whose last line hangs: W/sweeps/column-foot-hang.jsonl
    python3 -I foot_hang.py prune QDIR...   # drop unruled hang cards whose printed part is VN's (backup queue.json.bak)
    python3 -I foot_hang.py --selftest
"""
import json, sys, shutil, collections
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "corrections"))
from build_ledger import hang_split

W = Path("sources/john-of-st-thomas-vetera-novis/scan/work")
RUL = Path("docs/jst/rulings")


def hang(vn):
    """VN's trailing words with no box: (boxed words, hanging words)."""
    k = len(vn)
    while k and vn[k - 1][1] is None:
        k -= 1
    return [w[0] for w in vn[:k]], [w[0] for w in vn[k:]]


def same_print(boxed, opus):
    """VN's boxed words are the printed line, allowing a word VN gives whole where the
    print breaks it with a hyphen at the line's end."""
    if boxed == opus:
        return True
    if len(boxed) != len(opus) or not opus or not opus[-1].endswith("-"):
        return False
    return boxed[:-1] == opus[:-1] and boxed[-1].startswith(opus[-1][:-1])


def last_lines():
    last = {}
    for l in open(W / "cmp-kraken/lines.jsonl"):
        d = json.loads(l)
        if d.get("kind", "body") == "body":
            k = (d["tome"], d["page"], d["col"])
            if k not in last or d["line"] > last[k]["line"]:
                last[k] = d
    return last


def is_hang_card(e, last, n=2):
    b, h = hang(e.get("vn") or [])
    d = last.get((e["tome"], e["page"], e["col"]))
    return len(h) >= n and d is not None and d["line"] == e["line"], b, h


def selftest():
    vn = [["a", [0]], ["mo", [1]], ["ad", None], ["se", None]]
    assert hang(vn) == (["a", "mo"], ["ad", "se"])
    assert same_print(["a", "moveat"], ["a", "mo-"])
    assert not same_print(["a", "moveat"], ["a", "mo"])
    assert not same_print(["b", "moveat"], ["a", "mo-"])
    assert same_print(["x"], ["x"])
    print("selftest ok")


def main():
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    last = last_lines()
    if sys.argv[1] == "list":
        out = W / "sweeps/column-foot-hang.jsonl"
        n = words = 0
        with open(out, "w") as f:
            for k, d in sorted(last.items()):
                b, h = hang(d["vn"])
                if len(h) >= 2:
                    f.write(json.dumps({"after": d["id"], "lbox": d["lbox"], "vn_hang": " ".join(h)}, ensure_ascii=False) + "\n")
                    n += 1; words += len(h)
        print(f"examined {len(last)} columns; {n} end with VN words past the last printed line ({words} words) -> {out}")
        return
    if sys.argv[1] == "prune":
        for qd in map(Path, sys.argv[2:]):
            q = qd / "queue.json"
            Q = json.load(open(q))
            rf = RUL / f"vn-adj-{qd.name}.json"
            R = json.load(open(rf)) if rf.exists() else {}
            keep, drop = [], []
            for e in Q["entries"]:
                ok, _, _ = is_hang_card(e, last)
                opus = [w for w, _ in e["ocr"]]
                b, rest, sure = hang_split(e.get("vn") or [], opus)   # the ledger's split
                if ok and rest and sure and e["id"] not in R and same_print(b, opus):
                    drop.append(e["id"])
                else:
                    keep.append(e)
            shutil.copy(q, q.with_suffix(".json.bak"))
            Q["entries"] = keep
            Q.setdefault("dropped_foot_hang", []).extend(drop)
            json.dump(Q, open(q, "w"), ensure_ascii=False, indent=0)
            print(f"{qd.name}: {len(keep) + len(drop)} cards, dropped {len(drop)}, left {len(keep)}")


main()
