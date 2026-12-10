"""Split placed sweep flags into what is new and what is the print's.

    python3 -I docs/jst/sweeps/split_placed.py PLACED.jsonl... --out-dir DIR

PLACED files come from place_flags.py. Each flag is sorted by its class and by
whether its line already carries a kraken comparison flag (cmp-kraken/flags.jsonl,
shown or hidden: a hidden flag went through the three readers too, as a slip):

  new-vn.jsonl     kraken reads the print differently from VN on a line no flag
                   covers: a VN error the comparison missed, for a card.
  known-vn.jsonl   kraken differs, and the line is already flagged: nothing new.
  misprint.jsonl   kraken agrees with VN at high confidence: the print itself
                   likely has it (Reiser's misprint), for the later list.
  unread.jsonl     unread, span-differs, unplaced: no witness; look by hand.

Medium/low kraken-agrees flags are counted and dropped (mostly the sweep's own
false alarms). The report says how many flags it examined.
"""
import argparse, json, pathlib, sys

VN = pathlib.Path(__file__).resolve().parents[3] / "sources/john-of-st-thomas-vetera-novis"
W = VN / "scan/work"


def flagged_lines():
    ids = {}
    for l in open(W / "cmp-kraken/lines.jsonl"):
        r = json.loads(l)
        ids[(r["tome"], r["page"], r["col"], tuple(r["lbox"][:2]))] = r["id"]
    out = set()
    for l in open(W / "cmp-kraken/flags.jsonl"):
        f = json.loads(l)
        i = ids.get((f["tome"], f["page"], f["col"], tuple(f["lbox"][:2])))
        if i:
            out.add(i)
    if not out:
        raise SystemExit("no flagged lines matched: examined nothing")
    return out


def split(flags, flagged):
    bins = {k: [] for k in ("new-vn", "known-vn", "misprint", "unread", "dropped")}
    for f in flags:
        c = f["class"]
        if c == "kraken-differs":
            on = set(f.get("lines_word") or f["lines"]) & flagged
            bins["known-vn" if on else "new-vn"].append(f)
        elif c == "kraken-agrees":
            bins["misprint" if f.get("confidence") == "high" else "dropped"].append(f)
        else:
            bins["unread"].append(f)
    return bins


def selftest():
    fl = {"a"}
    fs = [{"class": "kraken-differs", "lines": ["a"]}, {"class": "kraken-differs", "lines": ["b"]},
          {"class": "kraken-agrees", "confidence": "high", "lines": ["c"]},
          {"class": "kraken-agrees", "confidence": "medium", "lines": ["c"]},
          {"class": "unplaced", "lines": []}]
    b = split(fs, fl)
    got = {k: len(v) for k, v in b.items()}
    assert got == {"new-vn": 1, "known-vn": 1, "misprint": 1, "unread": 1, "dropped": 1}, got


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("placed", nargs="+"); ap.add_argument("--out-dir", required=True)
    a = ap.parse_args()
    selftest()
    flags = [json.loads(l) for p in a.placed for l in open(p) if l.strip()]
    if not flags:
        raise SystemExit("no flags read: examined nothing")
    flagged = flagged_lines()
    b = split(flags, flagged)
    out = pathlib.Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    for k, v in b.items():
        if k == "dropped":
            continue
        with open(out / f"{k}.jsonl", "w") as fh:
            for f in v:
                fh.write(json.dumps(f, ensure_ascii=False) + "\n")
    print(f"{len(flags)} flags examined, {len(flagged)} flagged lines known:",
          {k: len(v) for k, v in b.items()}, "->", out, file=sys.stderr)


if __name__ == "__main__":
    main()
