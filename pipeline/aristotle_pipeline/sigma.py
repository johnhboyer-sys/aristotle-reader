"""Which sigma a word takes: σ inside it, ς at its end.

The line files carry the form the digital text gives each printed line, and
that is decided by what follows the letter on the line. Two things follow a
sigma there without ending the word:

  - a line-end hyphen: "ὥς-" / "περ" is one word broken by the printer, and
    joining the halves makes ὥςπερ unless the sigma changes with it;
  - an editor's sign: "θ[ες]μοθέται", "<ὥς>περ", "εἰς]έλθῃ".

So the form is settled here, once, on the joined text of a line. Only the two
shapes of the one letter change: the length of the text, and every offset into
it, stay as they were. A sigma that stands alone (Meta 993a5 "ἐκ τοῦ σ καὶ δ")
or before an elision mark (σ') is not a word's end and keeps its shape, and so
does one beside a dotted lacuna, where the next letter is not known.
"""

from __future__ import annotations

import re

_LETTER = r"\u0370-\u0373\u0376\u0377\u037b-\u037d\u0386\u0388-\u03ff\u1f00-\u1fbc\u1fc2-\u1fcc\u1fd0-\u1fdb\u1fe0-\u1fec\u1ff2-\u1ffc"
# What can stand between two letters of one word: the editors' signs stage 3
# takes out of a token (stage3_tokenize._SIGLA), the "|" and "‖" break marks,
# and combining marks (the dot under a letter read in part).
_SIGNS = r"†*<>\[\]⎪⟦⟧⌜⌞⌝⌟‖{}|\u0300-\u036f"

_FINAL_INSIDE = re.compile(f"ς(?=[{_SIGNS}]*[{_LETTER}])")
_MEDIAL_AT_END = re.compile(f"(?<=[{_LETTER}{_SIGNS}])σ(?=[{_SIGNS}]*(?:[\\s—,;·\u0387\u037e:)»”]|\\.(?!\\.)|$))")
_HAS_LETTER = re.compile(f"[{_LETTER}]")


def sigma_forms(text: str) -> str:
    """`text`, a line of whole words, with each sigma in the form its place in
    the word asks for. Not for a line that still ends in a hyphen."""
    text = _FINAL_INSIDE.sub("σ", text)

    def end(m: re.Match) -> str:
        head = re.split(r"[\s—]", text[:m.start()])[-1]
        return "ς" if _HAS_LETTER.search(head) else "σ"
    return _MEDIAL_AT_END.sub(end, text)


def final_inside(text: str) -> list[str]:
    """Every word of `text` in which a ς stands before another letter."""
    return [w for w in re.split(r"[\s—]+", text) if _FINAL_INSIDE.search(w)]


def count_words(text: str) -> int:
    """How many of `text`'s words hold a Greek letter: what final_inside read."""
    return sum(bool(_HAS_LETTER.search(w)) for w in re.split(r"[\s—]+", text))
