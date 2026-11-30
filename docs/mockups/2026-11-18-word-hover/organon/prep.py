"""Cut the Categories and De Interpretatione into one chunk per Bekker column,
for the baseline alignment of every public translation (2026-11-30).

  cd organon && python3 -I prep.py ../cuts-src     # reads <dir>/{Cat,Int}-book-01.json

Writes cuts/<work>-<col>.json (gitignored: plain corpus text) and
cuts/index.json. Each chunk holds the column's Greek tokens and, for each
translation, the English for that column with numbered words:

  edghill  E. M. Edghill (Oxford, 1928)  book file `english`       ticks printed
  taylor   Thomas Taylor (1812)          book file `ross`          ticks printed
  owen     O. F. Owen (Bohn, 1853)       book file `overlays.owen` ticks estimated

The column edge in the English is the site's own cut at the Bekker tick. Where
a sentence straddles two columns, a few words at the edge may fall in the
neighbour chunk. Owen's ticks are estimates, so his edges are rougher.

Token ids are "<col><line><sub>.<tok>" (1a1.0; 2b6a.3 where the site splits a
line into sub-lines), the token's index in the site's Greek line. Word numbers follow the page builder's regex, so template.html
finds the same words. Each translation's word list is hashed into
index.json; scoring or rebuilding against a later re-cut must check the hash.
Never re-cut over saved alignments without that check (PROCESS.md, Rebuild).
"""
import hashlib, json, re, sys
from pathlib import Path

SRC = Path(sys.argv[1])
OUT = Path(__file__).parent / "cuts"
OUT.mkdir(exist_ok=True)
WORD = re.compile(r"[A-Za-z’'-]+")          # same as build.py and template.html
FN = re.compile(r"\[\^[^\]]+\]")
TRANS = {
    "edghill": "E. M. Edghill (Oxford, 1928)",
    "taylor": "Thomas Taylor (1812)",
    "owen": "O. F. Owen (Bohn, 1853)",
}


def clean(t):
    t = FN.sub("", t)
    return re.sub(r"\s+", " ", t).strip()


index = {"translations": TRANS, "chunks": []}
for work in ("Cat", "Int"):
    j = json.loads((SRC / f"{work}-book-01.json").read_text())
    src_hash = hashlib.sha256((SRC / f"{work}-book-01.json").read_bytes()).hexdigest()
    for seg in j["segments"]:
        col = seg["column"]
        # A line the edition splits (2b6, 2b6a, 2b6b …) keeps its sub-letter in the id.
        lid = lambda l: f"{col}{l['n']}{l.get('sub', '')}"
        greek = [[f"{lid(l)}.{i}", t["t"]] for l in seg["greek"] for i, t in enumerate(l["tokens"])]
        assert len({g for g, _ in greek}) == len(greek), (work, col, "duplicate token ids")
        lines = {lid(l): l["text"] for l in seg["greek"]}
        texts = {
            "edghill": [seg["english"]["text"]],
            "taylor": [c["text"] for c in seg["ross"]],
            "owen": [c["text"] for c in seg["overlays"].get("owen", [])],
        }
        chapters = sorted({c["chapter"] for c in seg["ross"]}, key=int)
        chunk = {"work": work, "column": col, "chapters": chapters, "greek": greek, "lines": lines, "english": {}}
        entry = {"id": f"{work}-{col}", "work": work, "column": col, "greek_tokens": len(greek),
                 "source_sha256": src_hash, "words": {}, "words_sha256": {}}
        for k, parts in texts.items():
            eng = clean(" ".join(parts))
            assert "[^" not in eng, (work, col, k)
            words = WORD.findall(eng)
            chunk["english"][k] = {"text": eng, "words": words}
            entry["words"][k] = len(words)
            entry["words_sha256"][k] = hashlib.sha256("\n".join(words).encode()).hexdigest()
        (OUT / f"{work}-{col}.json").write_text(json.dumps(chunk, ensure_ascii=False, indent=1))
        index["chunks"].append(entry)

(OUT / "index.json").write_text(json.dumps(index, indent=1))
for w in ("Cat", "Int"):
    cs = [c for c in index["chunks"] if c["work"] == w]
    print(w, len(cs), "columns,", sum(c["greek_tokens"] for c in cs), "Greek tokens,",
          {k: sum(c["words"][k] for c in cs) for k in TRANS}, "English words")
print("smallest/largest chunk:", min(c["greek_tokens"] for c in index["chunks"]), max(c["greek_tokens"] for c in index["chunks"]))
print("empty translations:", [(c["id"], k) for c in index["chunks"] for k, n in c["words"].items() if n == 0])
