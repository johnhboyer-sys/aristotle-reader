"""Freeze the reviewed and merged alignments into the pipeline's word-link source (2026-12-24).

  python3 -I production/freeze_word_links.py <cuts dir>     # writes pipeline/data/word-links/EN/ostwald.json

Run it only when an alignment changes. <cuts dir> holds one cut per chapter group (en-<book>-<chapters>.json),
rebuilt with production/cut.py from the November 2026 book files. Those files are in the GitHub release
deploy/2026-12-12 (aristotle-reader-deploy-2026-12-12.tar.gz, ./data/EN/book-NN.json); their sha256 are checked
against BOOKS_SHA before the cuts are trusted (pass the folder as a second argument).
I.3, I.4 and I.5 are John's own readings (test-i3/john-snap-7, test-i4/john-snap-3, test-i5/john-snap-2);
test-i<n>/prep.py must have been run on book-01.json. Everything else is production/merged3/.

The English is stored as one short hash per word, never as text: enough to line the words up with the current
translation, not a copy of it.
"""
import base64, contextlib, hashlib, io, json, runpy, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; REPO = HERE.parents[3]
OUT = REPO / "pipeline/data/word-links/EN/ostwald.json"
GOLD = {"en-1-3": ("test-i3/score_i3.py", "john-snap-7"), "en-1-4": ("test-i4/score_i4.py", "john-snap-3"),
        "en-1-5": ("test-i5/score_i5.py", "john-snap-2")}
BOOKS_SHA = dict(line.split()[::-1] for line in (HERE / "fable/src-2026-12-11.sha256").read_text().splitlines()
                 if line.split()[1].startswith("EN-"))


def word_hash(w): return base64.b64encode(hashlib.sha256(w.encode()).digest()[:3]).decode()


def gold(name):
    """His reading as the scorer computes it: [(token positions, lit, loose, sup)]."""
    script, db = GOLD[name]
    src = (ROOT / script).read_text()
    if name == "en-1-3":                    # the part after his reading needs triage-i3.json, which is not in git
        src = src.split("\ndef prf(")[0]
    sys.argv = [script, f"--db={db}", "--all"]
    ns = {"__name__": "gold", "__file__": str(ROOT / script)}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(src, script, "exec"), ns)
    pos = ns["pos"]; out = []
    for u in (ns["scope"] if name == "en-1-3" else ns["UNITS"]):
        if name == "en-1-3":
            lit, sup = ns["G_lit"][u], ns["G_sup"][u]; loose = ns["G_lo"][u] - sup
        else:
            lit, loose, sup = ns["G"][u]
        out.append([sorted(pos[k] for k in u), sorted(lit), sorted(loose), sorted(sup)])
    return out, [f for _, f in ns["d"]["greek"]], ns["d"]["words"]


def main():
    cuts = Path(sys.argv[1]); books = Path(sys.argv[2])
    for f, want in BOOKS_SHA.items():
        got = hashlib.sha256((books / f.replace("EN-", "book-")).read_bytes()).hexdigest()
        assert got == want, f"{f}: not the November book file"
    assert len(BOOKS_SHA) == 10, "sha256 list incomplete"
    groups, n = [], [0, 0, 0]
    for cut in sorted(cuts.glob("en-*.json"), key=lambda p: [int(x) for x in p.stem.split("-")[1:]]):
        d = json.loads(cut.read_text()); order = [g for g, _ in d["greek"]]; pos = {g: i for i, g in enumerate(order)}
        if cut.stem in GOLD:
            units, forms, words = gold(cut.stem)
            assert forms == [f for _, f in d["greek"]] and words == d["words"], f"{cut.stem}: his page was cut differently"
        else:
            units = [[sorted(pos[k] for k in u["g"]), u["lit"], u["loose"], u["sup"]]
                     for u in json.loads((HERE / "merged3" / cut.name).read_text())["units"]]
        assert sorted(t for u in units for t in u[0]) == list(range(len(order))), f"{cut.stem}: a Greek word is missing or twice"
        assert all(0 <= w < len(d["words"]) for u in units for k in u[1:] for w in k), f"{cut.stem}: English number out of range"
        groups.append({"book": int(cut.stem.split("-")[1]), "chapters": d["chapters"], "by": "john" if cut.stem in GOLD else "merged",
                       "greek": " ".join(f"{g}={f}" for g, f in d["greek"]), "words": "".join(map(word_hash, d["words"])),
                       "units": sorted(units)})
        n[0] += len(order); n[1] += len(d["words"]); n[2] += len(units)
    assert len(groups) == 115, f"{len(groups)} chapter groups, expected 115"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text('{"v":1,"work":"EN","translation":"ostwald","groups":[\n' +
                   ",\n".join(json.dumps(g, ensure_ascii=False, separators=(",", ":")) for g in groups) + "\n]}\n")
    print(f"{OUT.relative_to(REPO)}: {len(groups)} chapter groups, {n[0]} Greek words, {n[1]} English words, {n[2]} units")


main()
