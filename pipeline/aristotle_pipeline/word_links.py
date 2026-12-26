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
WORKS_TS = REPO_ROOT / "shared" / "lib" / "works.ts"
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


def _regroup(group: dict, row: dict, where: str) -> None:
    ids = [item.split("=", 1)[0] for item in group["greek"].split(" ")]
    names = [row["greek"], *row.get("join", row.get("split"))]
    if set(names) - set(ids) or len(set(names)) < 2 or ("join" in row) == ("split" in row):
        raise WordLinkError(f"{where}: does not name Greek words of this chapter to join or split")
    nums = [ids.index(n) for n in names]
    units = group["units"]
    held = [u for u in units if set(u[0]) & set(nums)]
    if "join" in row:
        if len(held) < 2:
            raise WordLinkError(f"{where}: already one unit")
        lit, loose, sup = (set().union(*(u[k] for u in held)) for k in (1, 2, 3))
        one = [sorted(set().union(*(u[0] for u in held))), sorted(lit), sorted(loose - lit), sorted(sup - lit - loose)]
        units[:] = [one if u is held[0] else u for u in units if u is held[0] or u not in held]
    else:
        if len(held) != 1:
            raise WordLinkError(f"{where}: those words are not in one unit")
        out = set(nums[1:])
        held[0][0] = [t for t in held[0][0] if t not in out]
        units.insert(units.index(held[0]) + 1, [sorted(out), [], [], []])


def apply_corrections(source: dict, file: dict) -> dict:
    """The source with the corrections read by hand laid over it (<translation>-corrections.json); the source
    itself stays as the alignment left it. A row puts words into a list of one Greek unit, or takes them out:

      {"book":1,"chapters":["2"],"greek":"1094a23.4","to":"loose","words":[[61,"important"]],"why":"…"}

    or joins Greek units into one, or takes Greek words out of a unit to stand alone with no English:

      {"book":1,"chapters":["1"],"greek":"1094a15.4","join":["1094a15.5"],"why":"…"}
      {"book":2,"chapters":["1"],"greek":"1103a14.1","split":["1103a14.3"],"why":"…"}

    `to` is lit, loose, sup or none; `greek` is any word of the unit; a word is its number in the alignment and
    the word itself. A row that does not fit, or changes nothing, is an error, so none can go stale unseen."""
    if (file["work"], file["translation"]) != (source["work"], source["translation"]):
        raise WordLinkError("corrections for another text")
    groups = {(g["book"], tuple(g["chapters"])): dict(g, units=[[list(x) for x in u] for u in g["units"]])
              for g in source["groups"]}
    for row in file["corrections"]:
        where = f"correction {row['book']}.{'-'.join(row['chapters'])} {row['greek']}"
        group = groups.get((row["book"], tuple(row["chapters"])))
        if group is None:
            raise WordLinkError(f"{where}: no chapter group like that")
        if group["by"] == "john":
            raise WordLinkError(f"{where}: this chapter is John's own reading")
        if not row.get("why"):
            raise WordLinkError(f"{where}: no reason given")
        if "join" in row or "split" in row:
            _regroup(group, row, where)
            continue
        if row["to"] not in ("lit", "loose", "sup", "none"):
            raise WordLinkError(f"{where}: no such kind as {row['to']}")
        ids = [item.split("=", 1)[0] for item in group["greek"].split(" ")]
        unit = next((u for u in group["units"] if any(ids[t] == row["greek"] for t in u[0])), None)
        if unit is None:
            raise WordLinkError(f"{where}: no unit holds that Greek word")
        before = [list(x) for x in unit]
        for n, word in row["words"]:
            if n < 0 or group["words"][n * 4:n * 4 + 4] != word_hash(word):
                raise WordLinkError(f"{where}: English word {n} is not “{word}”")
            for k in (1, 2, 3):
                unit[k] = [w for w in unit[k] if w != n]
            if row["to"] != "none":
                k = ("lit", "loose", "sup").index(row["to"]) + 1
                unit[k] = sorted([*unit[k], n])
        if unit == before:
            raise WordLinkError(f"{where}: changes nothing")
    return {**source, "groups": list(groups.values())}


def _same(form: str) -> str:
    """A form with its sigmas levelled: a corrected final sigma is the same word."""
    return form.replace("ς", "σ")


def _line_up(old: list, new: list) -> dict[int, int]:
    """old index → new index, for the items that are the same and in the same order. An item beside a change is
    left out when it could as well be another: with "the beta" gone from "the beta the gamma", nobody can say
    which "the" is left, and a link lost is better than a link guessed."""
    if old == new:
        return {i: i for i in range(len(old))}
    blocks = SequenceMatcher(None, old, new, autojunk=False).get_matching_blocks()
    pairs = {b.a + k: b.b + k for b in blocks for k in range(b.size)}
    a0 = b0 = 0                                    # where the changed stretch before this block begins
    for block in blocks:
        gap_a, gap_b = range(a0, block.a), range(b0, block.b)
        if gap_a or gap_b:
            for step, a, b in ((1, block.a, block.b), (-1, a0 - 1, b0 - 1)):
                # The items after the stretch, then those before it, for as long as the same run of them also
                # stands from somewhere inside the stretch.
                rivals = [(old, x) for x in gap_a] + [(new, y) for y in gap_b]
                while a in pairs and pairs[a] == b:
                    rivals = [(text, i + step) for text, i in rivals if 0 <= i < len(text) and text[i] == old[a]]
                    if not rivals:
                        break
                    del pairs[a]
                    a, b = a + step, b + step
        a0, b0 = block.a + block.size, block.b + block.size
    return pairs


def _rejoin(line_up: dict[int, int], old: list[str], new: list[str]) -> None:
    """Two old pieces that are one word now: a column once broke inside it ("w" | "ho"). Both go to the whole
    word, if they stand alone in its place and are its two halves to the letter, or were but for a hyphen lost
    from the first ("suchand" | "-such", where a margin number stood in "such-and-such")."""
    for a in range(len(old) - 1):
        if a in line_up or a + 1 in line_up:
            continue
        n = line_up[a - 1] + 1 if a - 1 in line_up else 0 if a == 0 else None
        if n is None or n >= len(new) or line_up.get(a + 2, len(new)) != n + 1:
            continue
        if any(old[a] in (word_hash(new[n][:k]), word_hash(new[n][:k].replace("-", ""))) and old[a + 1] == word_hash(new[n][k:])
               for k in range(1, len(new[n]))):
            line_up[a] = line_up[a + 1] = n


def convert_book(source: dict, book_num: int, book: dict, *, slot: str, floor: float = FLOOR) -> tuple[dict, dict]:
    """The book's emitted file, and a report of the links kept, moved and dropped."""
    key = (source["work"], source["translation"])
    if key not in CLEARED:
        raise WordLinkError(f"{key[0]} {key[1]}: not cleared for word links")
    rep = {"book": book_num, "links": 0, "kept": 0, "moved": 0, "dropped": 0, "rejoined": 0, "greek_dropped": 0, "units": 0, "changed": []}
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
        _rejoin(english, old, new)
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
            out, lit = [], set()
            for ws in kinds:
                fit = [w for w in ws if w in english]
                spots = [m for m in dict.fromkeys(english[w] for w in fit) if m not in lit]     # a rejoined word once
                lit.update(spots)
                out.append([[m, new[m]] for m in spots])
                rep["moved"] += sum(english[w] != w for w in fit)
                rep["rejoined"] += len(fit) - len(spots)
                rep["dropped"] += len(ws) - len(fit)
            rep["kept"] += sum(map(len, out))
            rep["units"] += 1
            units.append([[list(all_greek[t]) for t in here], *out])
        groups.append({"chapters": g["chapters"], "words": [len(ws) for ws in per], "units": units})
    if not rep["links"]:
        raise WordLinkError(f"{key[0]} book {book_num}: nothing to convert")
    if rep["kept"] + rep["rejoined"] < floor * rep["links"]:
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


def verify(data: dict, book: dict, *, key: tuple[str, int, str], slot: str, chapters: list[str]) -> int:
    """Check an emitted file against the book file a reader gets. `key` is the work, book and translation it must
    say it is for. `chapters` are those the source links in this book, and the file must have them all, once each.
    Returns the number of links examined."""
    if (data["work"], data["book"], data["translation"]) != key:
        raise WordLinkError(f"the file says it is for {data['work']} {data['book']} {data['translation']}, not {key}")
    written = [c for g in data["groups"] for c in g["chapters"]]
    if sorted(written) != sorted(chapters):
        raise WordLinkError(f"chapters {sorted(set(chapters) ^ set(written)) or 'written twice'}: the file and the source do not have the same")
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


def promised_books(works_ts: str) -> dict[tuple[str, str], list[int]]:
    """{(work, translation): books} in which the reader offers the links: `wordLinks` in shared/lib/works.ts."""
    out, work, translation = {}, None, None
    code = re.sub(r"(?m)^\s*//.*$", "", works_ts)
    for m in re.finditer(r"(?m)^\s*id: '([^']+)'|\{ id: '([^']+)'|\bwordLinks\s*:\s*(\[[\d, ]*\])?", code):
        if m[1]:
            work, translation = m[1], None
        elif m[2]:
            translation = m[2]
        elif not (work and translation and m[3]):
            raise WordLinkError(f"works.ts: cannot read the wordLinks list of {work} {translation}")
        else:
            out[work, translation] = json.loads(m[3])
    return out


def emit_word_links(*, work_id: str, out_dir: Path, source_dir: Path | None = None, promised: dict | None = None) -> list[dict]:
    """Write <out_dir>/word-links/ for each translation in which the reader offers the links, then check what was
    written: every chapter of the source, and every book offered. A translation it offers them in no book of gets
    no files, and any left from before are taken away: what is in the data goes to the public bucket."""
    if promised is None:
        promised = promised_books(WORKS_TS.read_text(encoding="utf-8"))
    reports, done = [], set()
    for path in sorted(((source_dir or SOURCE_DIR) / work_id).glob("*.json")):
        if path.stem.endswith("-corrections"):
            if not path.with_name(path.name.replace("-corrections", "")).exists():
                raise WordLinkError(f"{path.name}: corrections to nothing")
            continue
        source = json.loads(path.read_text(encoding="utf-8"))
        if (source["work"], source["translation"]) != (work_id, path.stem) or (work_id, path.stem) not in CLEARED:
            raise WordLinkError(f"{path.name}: not cleared for word links")
        if not promised.get((work_id, path.stem)):
            for old in (out_dir / "word-links").glob(f"{path.stem}-[0-9][0-9].json"):
                old.unlink()
            if (out_dir / "word-links").is_dir() and not any((out_dir / "word-links").iterdir()):
                (out_dir / "word-links").rmdir()
            continue
        slot = CLEARED[(work_id, path.stem)]
        fixes = path.with_name(f"{path.stem}-corrections.json")
        rows = []
        if fixes.exists():
            file = json.loads(fixes.read_text(encoding="utf-8"))
            rows, source = file["corrections"], apply_corrections(source, file)
        dest = out_dir / "word-links"
        dest.mkdir(exist_ok=True)
        for n in sorted({g["book"] for g in source["groups"]}):
            book_path = out_dir / f"book-{n:02d}.json"
            data, rep = convert_book(source, n, json.loads(book_path.read_text(encoding="utf-8")), slot=slot)
            file = dest / f"{path.stem}-{n:02d}.json"
            file.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            rep["checked"] = verify(json.loads(file.read_text(encoding="utf-8")),
                                    json.loads(book_path.read_text(encoding="utf-8")), key=(work_id, n, path.stem), slot=slot,
                                    chapters=[c for g in source["groups"] if g["book"] == n for c in g["chapters"]])
            done.add((path.stem, n))
            if rep["checked"] != rep["kept"]:
                raise WordLinkError(f"{file.name}: {rep['checked']} links checked, {rep['kept']} written")
            reports.append(rep)
            rep["corrections"] = sum(r["book"] == n for r in rows)
            print(f"  word links {work_id} {path.stem} book {n}: {rep['corrections']} corrections; {rep['kept']} of {rep['links']} links kept, "
                  f"{rep['moved']} of them moved, {rep['dropped']} dropped; {rep['checked']} checked"
                  + (f"; {rep['rejoined']} more on a half of a word that is whole again" if rep["rejoined"] else "")
                  + (f" ({'; '.join(rep['changed'])})" if rep["changed"] else ""))
    if missing := sorted((t, n) for (w, t), books in promised.items() if w == work_id for n in books if (t, n) not in done):
        raise WordLinkError(f"{work_id}: the reader offers word links in {missing}, and none were written")
    return reports


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dist", type=Path, default=REPO_ROOT / "build" / "dist")
    ap.add_argument("--work", default="EN")
    a = ap.parse_args()
    if not emit_word_links(work_id=a.work, out_dir=a.dist / a.work):
        raise SystemExit(f"{a.work}: no word-link source, or the reader offers none (`wordLinks` in works.ts); nothing written")


if __name__ == "__main__":
    main()
