"""Shared by the column-start scripts: the whole English of a translation as one run of words, and places in it."""
import bisect, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = ['pipeline', str(HERE.parent)]
import apply as A
import rulings as R
W = re.compile(r"[A-Za-z’'α-ωά-ώἀ-ῼΑ-Ω0-9]*[A-Za-zα-ωά-ώἀ-ῼΑ-Ω][A-Za-z’'α-ωά-ώἀ-ῼΑ-Ω0-9]*")      # a hyphen parts two words, since some of the texts print it for a dash


class Text:
    def __init__(self, f, doc):
        self.f, self.prose = f, A.prose_of(f, doc['text_before'])
        self.words = [(k, m.start(), m.group()) for k in sorted(self.prose)
                      for m in W.finditer(A.NOTE.sub(lambda m: ' ' * len(m.group()), self.prose[k]))]
        self.at = [(k, o) for k, o, _ in self.words]
        self.result = A.result_of(f)

    def index(self, place):
        """The word at a place, or the first after it."""
        return None if place is None else min(bisect.bisect_left(self.at, tuple(place)), len(self.at) - 1)

    def settled(self, n):
        """Where the audit's file has the number: by its phrase, else by its word number."""
        r = self.result[n]
        hits = A.places(self.prose, r['at']) if r.get('at') else []
        return self.index(hits[0] if len(hits) == 1 else A.by_word(self.f, self.prose, r))

    def word(self, n, i):
        """The audit's word number i in the number's chapter, as a word of the run."""
        if i is None:
            return None
        if i == self.result[n]['i']:
            return self.settled(n)
        return self.index(R.find(self.f, self.prose, self.result[n], (i, None)))

    def say(self, i, n=7):
        return ' '.join(w for *_, w in self.words[i:i + n])
