"""Cut works of the Organon into one chunk per Bekker column, for the baseline
alignment of every public translation (2026-11-30).

  cd organon && python3 -I prep.py ../cuts-src   # reads <dir>/<work>-book-NN.json

Writes cuts/<chunk>.json (gitignored: plain corpus text) and cuts/index.json.
Each chunk holds the column's Greek tokens and, for each translation, the
English for that column with numbered words. Translations, by book-file field:

  Cat, Int  edghill `english` (Oxford 1928) · taylor `ross` (1812) · owen `overlays.owen` (Bohn 1853)
  APr       jenkinson `english` (Oxford 1928) · owen `ross` (Bohn 1853)
  APo       mure `english` (Oxford 1928) · bouchier `ross` (1901) · owen `third` (Bohn 1853)

Chunk ids are <work>-<col> for one-book works (Cat-1a) and <work><book>-<col>
for the Analytics (APr1-24a), since the column where book 2 starts (52b, 89b)
appears in both books.

The column edge in the English is the site's own cut at the Bekker tick. Where
a sentence straddles two columns, a few words at the edge may fall in the
neighbour chunk. Owen's ticks are estimates, so his edges are rougher.

Token ids are "<col><line><sub>.<tok>" (1a1.0; 2b6a.3 where the site splits a
line into sub-lines), the token's index in the site's Greek line. Word numbers
follow the page builder's regex, so template.html finds the same words. Each
translation's word list is hashed into index.json (tracked copy:
cut-index.json); scoring or rebuilding against a later re-cut must check the
hash. Never re-cut over saved alignments without that check (PROCESS.md, Rebuild).
"""
import hashlib, json, re, sys
from pathlib import Path

SRC = Path(sys.argv[1])
OUT = Path(__file__).parent / "cuts"
OUT.mkdir(exist_ok=True)
WORD = re.compile(r"[A-Za-z’'-]+")          # same as build.py and template.html
FN = re.compile(r"\[\^[^\]]+\]")
FIELD = {  # translation id -> how to read it from a segment
    "english": lambda seg: [seg["english"]["text"]],
    "ross": lambda seg: [c["text"] for c in seg["ross"]],
    "third": lambda seg: [c["text"] for c in seg.get("third") or []],
    "overlays.owen": lambda seg: [c["text"] for c in seg.get("overlays", {}).get("owen", [])],
}
WORKS = {  # work -> (books, {translation id: field})
    "Cat": (["01"], {"edghill": "english", "taylor": "ross", "owen": "overlays.owen"}),
    "Int": (["01"], {"edghill": "english", "taylor": "ross", "owen": "overlays.owen"}),
    "APr": (["01", "02"], {"jenkinson": "english", "owen": "ross"}),
    "APo": (["01", "02"], {"mure": "english", "bouchier": "ross", "owen": "third"}),
}
TRANS = {
    "edghill": "E. M. Edghill (Oxford, 1928)",
    "taylor": "Thomas Taylor (1812)",
    "owen": "O. F. Owen (Bohn, 1853)",
    "jenkinson": "A. J. Jenkinson (Oxford, 1928)",
    "mure": "G. R. G. Mure (Oxford, 1928)",
    "bouchier": "E. S. Bouchier (Blackwell, 1901)",
}
NUMNOTE = re.compile(r"\[\s*\d+\s*\]")   # Bouchier's "[ 1 ]" note markers


def clean(t):
    t = NUMNOTE.sub("", FN.sub("", t))
    return re.sub(r"\s+", " ", t).strip()


works = sys.argv[2:] or list(WORKS)
index = {"translations": TRANS, "chunks": []}
for work in works:
    books, trans = WORKS[work]
    for book in books:
        src = SRC / f"{work}-book-{book}.json"
        j = json.loads(src.read_text())
        src_hash = hashlib.sha256(src.read_bytes()).hexdigest()
        for seg in j["segments"]:
            col = seg["column"]
            cid = f"{work}-{col}" if len(books) == 1 else f"{work}{int(book)}-{col}"
            # A line the edition splits (2b6, 2b6a, 2b6b …) keeps its sub-letter in the id.
            # A line number the site data repeats with no sub-letter (APr 68a16)
            # gets "~2" on its second use, and is reported.
            lids, seen = [], {}
            for l in seg["greek"]:
                base = f"{col}{l['n']}{l.get('sub', '')}"
                seen[base] = seen.get(base, 0) + 1
                lids.append(base if seen[base] == 1 else f"{base}~{seen[base]}")
                if seen[base] > 1: print("repeated line number:", cid, lids[-1])
            greek = [[f"{lid}.{i}", t["t"]] for lid, l in zip(lids, seg["greek"]) for i, t in enumerate(l["tokens"])]
            assert len({g for g, _ in greek}) == len(greek), (cid, "duplicate token ids")
            lines = {lid: l["text"] for lid, l in zip(lids, seg["greek"])}
            chapters = sorted({c["chapter"] for c in seg["ross"]}, key=int)
            chunk = {"work": work, "book": int(book), "column": col, "chapters": chapters,
                     "greek": greek, "lines": lines, "english": {}}
            entry = {"id": cid, "work": work, "book": int(book), "column": col, "greek_tokens": len(greek),
                     "source_sha256": src_hash, "words": {}, "words_sha256": {}}
            for k, field in trans.items():
                eng = clean(" ".join(FIELD[field](seg)))
                assert "[^" not in eng, (cid, k)
                words = WORD.findall(eng)
                chunk["english"][k] = {"text": eng, "words": words}
                entry["words"][k] = len(words)
                entry["words_sha256"][k] = hashlib.sha256("\n".join(words).encode()).hexdigest()
            (OUT / f"{cid}.json").write_text(json.dumps(chunk, ensure_ascii=False, indent=1))
            index["chunks"].append(entry)

(OUT / "index.json").write_text(json.dumps(index, indent=1))
for w in works:
    cs = [c for c in index["chunks"] if c["work"] == w]
    print(w, len(cs), "columns,", sum(c["greek_tokens"] for c in cs), "Greek tokens,",
          {k: sum(c["words"][k] for c in cs) for k in WORKS[w][1]}, "English words")
print("smallest/largest chunk:", min(c["greek_tokens"] for c in index["chunks"]), max(c["greek_tokens"] for c in index["chunks"]))
print("empty translations:", [(c["id"], k) for c in index["chunks"] for k, n in c["words"].items() if n == 0])
# The Cat/Int cut must not move: every saved alignment counts against it.
old = {c["id"]: c for c in json.loads((Path(__file__).parent / "cut-index.json").read_text())["chunks"]}
moved = [c["id"] for c in index["chunks"] if c["id"] in old and c["words_sha256"] != old[c["id"]]["words_sha256"]]
assert not moved, f"re-cut changed saved chunks: {moved}"
print("saved chunks unchanged:", sum(c["id"] in old for c in index["chunks"]))
