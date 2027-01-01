"""What the word card says first: short definitions and the order of readings.

Two reviewed tables, applied last in stage 7, after every other step:

  word_definitions.json  {lemma: definition}. Morpheus's glosses keep the first
      italic run of the LSJ entry, so ἰατρικός "of or for an ἰατρός" arrived as
      "of", some arrived blank or with Greek in them, and many give LSJ's oldest
      sense where Aristotle has another (φρόνησις "purpose, intention"). John,
      30 Dec 2026: "a summary def like this as "of" is unacceptable."
  reading_order.json     {form: lemma to put first}. Diogenes stores a form's
      readings in alphabetical order, so ψυχῆς opened on ψυχάζω "refresh oneself
      in the shade" and was counted under it. Begun by the script docs/word-card/glosses/
      order.py, then corrected by hand from a review of every form. Forms that
      morphology_overrides.json decides are not in it. A key that begins with a
      work ("EN filh/sei") speaks for that work alone: τῇ φιλήσει is a noun in
      the Ethics, where the Magna Moralia has the verb.

A definition that belongs to one form and not to the word stays: a gloss the
override table gives that form (ὥς "so, thus"), or one that carries a note on
the form itself ("then, next (crasis: καὶ εἶτα)").

Neither changes a reading's lemma, parse or LSJ keys. The first reading is the
one a form is counted under, so the order moves lexicon counts as well.

    python -m aristotle_pipeline.word_card apply ../build/dist
    python -m aristotle_pipeline.word_card check ../build/dist

`apply` does to data already built what stage 7 does in a build, and does
nothing the second time. `check` fails on a definition no reader can use for a
word the table covers, on a form that does not open on the word the table asks
for or has that word in no work, and when it finds no readings to examine. A
form can lose a reading in one work and keep it in another (a capital there
leaves the name alone); those are counted, not failed.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from .parse_filter import MORPHOLOGY_OVERRIDES

_HERE = Path(__file__).parent
_GREEK = re.compile(r"[\u0370-\u03ff\u1f00-\u1fff]")
_LITTLE = frozenset("a an the of or for to be in and one".split())
# Words these really mean, or as near as English comes.
_LITTLE_OK = frozenset({"h)/1", "h)de/", "h)e/1", "kai/", "ei(=s", "o(", "o(1", "e)n", "e)/neimi", "ga/r", "i)/a"})


def fault(lemma: str, gloss: str) -> str:
    """Why a definition is of no use to a reader; '' when it is sound."""
    text = gloss.strip()
    if not text:
        return "blank"
    if "<" in text:
        return "markup"
    if _GREEK.search(re.sub(r"\([^)]*\)", "", text)):
        return "untranslated Greek"
    words = re.findall(r"[a-z]+", text.lower())
    if words and lemma not in _LITTLE_OK and all(w in _LITTLE for w in words):
        return "cut short"
    return ""


def load_table(name: str) -> dict[str, str]:
    path = _HERE / name
    pairs = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=list)
    table = dict(pairs)
    if len(table) != len(pairs):
        raise ValueError(f"{path}: a key is given twice")
    if not table or not all(isinstance(v, str) and k and v.strip() for k, v in pairs):
        raise ValueError(f"{path}: expected non-empty strings")
    return table


def load_definitions() -> dict[str, str]:
    table = load_table("word_definitions.json")
    bad = {k: fault(k, v) for k, v in table.items() if fault(k, v)}
    if bad:
        raise ValueError(f"word_definitions.json: {bad}")
    return table


DEFINITIONS = load_definitions()
FORM_NOTE = re.compile(r"\((?:crasis|with deictic|Scythian|Megarian|Boeotian|Laconian|Spartan|Persian)\b")


def of_this_form(form: str, gloss: str) -> bool:
    """Whether a gloss speaks of the form and not of the word."""
    own = MORPHOLOGY_OVERRIDES.get(form, {})
    return bool(FORM_NOTE.search(gloss)) or (bool(gloss) and gloss == own.get("gloss"))


READING_ORDER = load_table("reading_order.json")


def wanted(form: str, work: str, order: dict[str, str]) -> str | None:
    """The word a form should open on in a work, or None to leave it."""
    return order.get(f"{work} {form}") or order.get(form)


def dress(form: str, parses: list[dict],
          definitions: dict[str, str] | None = None,
          order: dict[str, str] | None = None, work: str = "") -> list[dict]:
    """A form's readings with the likeliest word first and sound definitions.
    The other readings keep their order. Never mutates its input."""
    definitions = DEFINITIONS if definitions is None else definitions
    first = wanted(form, work, READING_ORDER if order is None else order)
    out = [{**p, "gloss": definitions[p["lemma"]]}
           if p["lemma"] in definitions and not of_this_form(form, p["gloss"]) else p for p in parses]
    return sorted(out, key=lambda p: p["lemma"] != first) if any(p["lemma"] == first for p in out) else out


def _files(dist: Path) -> list[Path]:
    files = sorted(dist.glob("*/analyses.json"))
    if not files:
        raise SystemExit(f"word_card: no */analyses.json under {dist}: nothing examined")
    return files


def apply(dist: Path) -> int:
    changed = 0
    for path in _files(dist):
        data = json.loads(path.read_text(encoding="utf-8"))
        new = {form: dress(form, parses, work=path.parent.name) for form, parses in data.items()}
        n = sum(new[f] != data[f] for f in data)
        if n:
            path.write_text(json.dumps(new, ensure_ascii=False), encoding="utf-8")
        changed += n
    print(f"word_card: {changed} forms changed")
    return changed


def check(dist: Path) -> int:
    """Faults: a covered word served without its definition, or a form that does
    not open on the word the table asks for. That is read from the table, and not
    from what `dress` makes of the form, which leaves it alone when the word is
    missing. Words the table does not cover are counted, not failed."""
    files, forms, readings, wrong, uncovered = _files(dist), 0, 0, [], {}
    met: set[str] = set()                     # table keys whose word some work has
    missing: dict[str, list[str]] = {}        # and those a work has the form of, without the word
    for path in files:
        work = path.parent.name
        for form, parses in json.loads(path.read_text(encoding="utf-8")).items():
            forms += 1
            readings += len(parses)
            first = wanted(form, work, READING_ORDER)
            key = f"{work} {form}" if f"{work} {form}" in READING_ORDER else form
            has = first in [p["lemma"] for p in parses]
            if has:
                met.add(key)
            elif first and parses:
                missing.setdefault(key, []).append(work)
            if has and parses[0]["lemma"] != first:
                wrong.append(f"{work} {form}: opens on {parses[0]['lemma']}, not {first}")
            elif dress(form, parses, work=work) != parses:
                wrong.append(f"{work} {form}: a definition is not the table's")
            for p in parses:
                if p["lemma"] not in DEFINITIONS and not p["lemma"].startswith("*"):
                    if why := fault(p["lemma"], p["gloss"]):
                        uncovered[p["lemma"]] = why
    wrong += [f"{' '.join(works)} {key}: has no reading {READING_ORDER[key]}" for key, works in missing.items() if key not in met]
    if not readings:
        raise SystemExit(f"word_card: {len(files)} files under {dist} hold no readings: nothing examined")
    print(f"word_card: {len(files)} works, {forms} forms, {readings} readings; {len(wrong)} not as the tables say; "
          f"{len(uncovered)} words outside the table still without a sound definition; "
          f"{sum(len(w) for k, w in missing.items() if k in met)} forms without, in one work, the word they open on elsewhere")
    for line in wrong[:20]:
        print("  ", line)
    return 1 if wrong else 0


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("apply", "check"):
        raise SystemExit(__doc__)
    sys.exit(check(Path(sys.argv[2])) if sys.argv[1] == "check" else (apply(Path(sys.argv[2])), 0)[1])
