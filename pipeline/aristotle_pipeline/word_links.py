"""Greek–English word links: the frozen alignments (pipeline/data/word-links/<work>/<translation>.json)
moved onto the translation's current text, one file per book, <work>/word-links/<translation>-NN.json.

  python3 -m aristotle_pipeline.word_links [--dist build/dist] [--work EN]     # also run by stage 7

A source holds the alignment as it was made: the Greek words, one short hash per English word (enough to
line the words up with today's text, never a copy of it), and the units. An emitted file holds positions
and single words only:

  {"v":1,"work":"EN","book":1,"translation":"ostwald","groups":[
    {"chapters":["1"],"words":[235],"units":[
      [[["1094a1",1,"τέχνη"]], [[1,"art"]], [[2,"or"],[3,"applied"],[4,"science"]], []], …]}]}

A unit is its Greek words (line, index in the line's tokens, form), then its Literal, Loose and Supplied
English. An English word's number counts the words of the group's chapters from the first, footnote markers
left out. It names no Bekker line, column piece or character offset, so moving a Bekker number or a column
start in the English changes nothing here. The reader checks every word against the text it shows.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import re
from difflib import SequenceMatcher
from pathlib import Path

from .config import REPO_ROOT

SOURCE_DIR = REPO_ROOT / "pipeline" / "data" / "word-links"
# Translation → the segment field its text is in. A translation gets links only by being named here;
# never add one the site does not serve in full (Rackham, Ackrill, Tredennick, Irwin).
CLEARED = {("EN", "ostwald"): "third"}
FLOOR = 0.97            # a book that keeps fewer of its links than this needs a look, not a build
WORD = re.compile(r"[A-Za-z’'-]+")                    # as production/cut.py numbers them; the reader uses the same
MARKER = re.compile(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]")
KINDS = ("Literal", "Loose", "Supplied")


class WordLinkError(ValueError):
    pass


def word_hash(word: str) -> str:
    return base64.b64encode(hashlib.sha256(word.encode()).digest()[:3]).decode()


def chapter_words(book: dict, chapter: str, slot: str) -> list[str]:
    text = " ".join(MARKER.sub("", p["text"]).strip()
                    for s in book["segments"] for p in s.get(slot) or [] if p["chapter"] == chapter)
    return WORD.findall(text)


def greek_words(book: dict) -> list[tuple[str, int, str]]:
    return [(f"{s['column']}{line['n']}{line.get('sub', '')}", i, t["t"])
            for s in book["segments"] for line in s["greek"] for i, t in enumerate(line["tokens"])]


def _same(form: str) -> str:
    """A form with its sigmas levelled: a corrected final sigma is the same word."""
    return form.replace("ς", "σ")


def _line_up(old: list, new: list) -> dict[int, int]:
    """old index → new index, for the items that are the same and in the same order."""
    if old == new:
        return {i: i for i in range(len(old))}
    return {b.a + k: b.b + k for b in SequenceMatcher(None, old, new, autojunk=False).get_matching_blocks()
            for k in range(b.size)}


def convert_book(source: dict, book_num: int, book: dict, *, slot: str, floor: float = FLOOR) -> tuple[dict, dict]:
    """The book's emitted file, and a report of the links kept, moved and dropped."""
    key = (source["work"], source["translation"])
    if key not in CLEARED:
        raise WordLinkError(f"{key[0]} {key[1]}: not cleared for word links")
    rep = {"book": book_num, "links": 0, "kept": 0, "moved": 0, "dropped": 0, "greek_dropped": 0, "units": 0, "changed": []}
    all_greek = greek_words(book)
    at = {(line, i): n for n, (line, i, _) in enumerate(all_greek)}
    groups = []
    for g in source["groups"]:
        if g["book"] != book_num:
            continue
        where = f"{key[0]} {book_num}.{'-'.join(g['chapters'])}"
        # The Greek: usually where it was; otherwise lined up within the stretch of the book the group covers.
        old_greek = []
        for item in g["greek"].split(" "):
            pos, form = item.split("=", 1)
            line, i = pos.rsplit(".", 1)
            old_greek.append((line, int(i), form))
        spots = [at.get(o[:2]) for o in old_greek]
        if all(n is not None and _same(all_greek[n][2]) == _same(o[2]) for n, o in zip(spots, old_greek)):
            greek = dict(enumerate(spots))
        else:
            known = [n for n in spots if n is not None]
            if not known:
                raise WordLinkError(f"{where}: none of its Greek lines are in the book")
            lo, hi = max(0, min(known) - 20), max(known) + 21
            greek = {a: lo + b for a, b in _line_up([_same(o[2]) for o in old_greek],
                                                    [_same(x[2]) for x in all_greek[lo:hi]]).items()}
        # The English
        per = [chapter_words(book, c, slot) for c in g["chapters"]]
        new = [w for ws in per for w in ws]
        old = [g["words"][k:k + 4] for k in range(0, len(g["words"]), 4)]
        english = _line_up(old, [word_hash(w) for w in new])
        if len(english) < len(old):
            rep["changed"].append(f"{where}: {len(old) - len(english)} of {len(old)} words")
        units = []
        for toks, *kinds in g["units"]:
            n = sum(map(len, kinds))
            rep["links"] += n
            here = [greek[t] for t in toks if t in greek]
            if len(here) < len(toks):          # part of a unit is not the unit
                rep["greek_dropped"] += 1
                rep["dropped"] += n
                continue
            out = []
            for ws in kinds:
                out.append([[english[w], new[english[w]]] for w in ws if w in english])
                rep["moved"] += sum(w in english and english[w] != w for w in ws)
            left = sum(map(len, out))
            rep["kept"] += left
            rep["dropped"] += n - left
            rep["units"] += 1
            units.append([[list(all_greek[t]) for t in here], *out])
        groups.append({"chapters": g["chapters"], "words": [len(ws) for ws in per], "units": units})
    if not rep["links"]:
        raise WordLinkError(f"{key[0]} book {book_num}: nothing to convert")
    if rep["kept"] < floor * rep["links"]:
        raise WordLinkError(f"{key[0]} book {book_num}: only {rep['kept']} of {rep['links']} links kept; "
                            f"the text has changed too much ({'; '.join(rep['changed'])})")
    return {"v": 1, "work": key[0], "book": book_num, "translation": key[1], "groups": groups}, rep


def _scan(text: str) -> list[str]:
    """The words of a text, read letter by letter. Kept apart from WORD and MARKER on purpose: verify()
    must not agree with convert_book() merely because both ran the same expression."""
    words, cur, i = [], "", 0
    while i < len(text):
        if text.startswith("[^", i) or text.startswith("[[", i):
            shut = "]" if text[i + 1] == "^" else "]]"
            i = text.index(shut, i) + len(shut)
            continue
        ch = text[i]
        if ch.isascii() and ch.isalpha() or ch in "’'-":
            cur += ch
        elif cur:
            words.append(cur)
            cur = ""
        i += 1
    return words + ([cur] if cur else [])


def verify(data: dict, book: dict, *, slot: str) -> int:
    """Check an emitted file against the book file a reader gets. Returns the number of links examined."""
    lines = {(s["column"] + str(line["n"]) + (line.get("sub") or "")): [t["t"] for t in line["tokens"]]
             for s in book["segments"] for line in s["greek"]}
    seen: set[tuple[str, int]] = set()
    examined = 0
    for g in data["groups"]:
        words: list[str] = []
        for chapter, count in zip(g["chapters"], g["words"], strict=True):
            here = []
            for s in book["segments"]:
                for p in s.get(slot) or []:
                    if p["chapter"] == chapter:
                        here += _scan(p["text"])
            if len(here) != count:
                raise WordLinkError(f"chapter {chapter}: word count {count}, the text has {len(here)}")
            words += here
        for toks, *kinds in g["units"]:
            for line, i, form in toks:
                if line not in lines or not 0 <= i < len(lines[line]) or lines[line][i] != form:
                    raise WordLinkError(f"Greek word {line}.{i} {form} is not in the book")
                if (line, i) in seen:
                    raise WordLinkError(f"Greek word {line}.{i} {form} is in two units")
                seen.add((line, i))
            for kind in kinds:
                for n, w in kind:
                    if not 0 <= n < len(words) or words[n] != w:
                        raise WordLinkError(f"English word {n} of chapter {'-'.join(g['chapters'])} is not “{w}”")
                    examined += 1
    if not examined:
        raise WordLinkError("nothing examined")
    return examined


def emit_word_links(*, work_id: str, out_dir: Path, source_dir: Path | None = None) -> list[dict]:
    """Write <out_dir>/word-links/ for every cleared translation of the work, then check what was written."""
    reports = []
    for path in sorted(((source_dir or SOURCE_DIR) / work_id).glob("*.json")):
        source = json.loads(path.read_text(encoding="utf-8"))
        if (source["work"], source["translation"]) != (work_id, path.stem) or (work_id, path.stem) not in CLEARED:
            raise WordLinkError(f"{path.name}: not cleared for word links")
        slot = CLEARED[(work_id, path.stem)]
        dest = out_dir / "word-links"
        dest.mkdir(exist_ok=True)
        for n in sorted({g["book"] for g in source["groups"]}):
            book_path = out_dir / f"book-{n:02d}.json"
            data, rep = convert_book(source, n, json.loads(book_path.read_text(encoding="utf-8")), slot=slot)
            file = dest / f"{path.stem}-{n:02d}.json"
            file.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            rep["checked"] = verify(json.loads(file.read_text(encoding="utf-8")),
                                    json.loads(book_path.read_text(encoding="utf-8")), slot=slot)
            if rep["checked"] != rep["kept"]:
                raise WordLinkError(f"{file.name}: {rep['checked']} links checked, {rep['kept']} written")
            reports.append(rep)
            print(f"  word links {work_id} {path.stem} book {n}: {rep['kept']} of {rep['links']} links kept, "
                  f"{rep['moved']} of them moved, {rep['dropped']} dropped; {rep['checked']} checked"
                  + (f" ({'; '.join(rep['changed'])})" if rep["changed"] else ""))
    return reports


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dist", type=Path, default=REPO_ROOT / "build" / "dist")
    ap.add_argument("--work", default="EN")
    a = ap.parse_args()
    if not emit_word_links(work_id=a.work, out_dir=a.dist / a.work):
        raise SystemExit(f"{a.work}: no word-link source, nothing written")


if __name__ == "__main__":
    main()
