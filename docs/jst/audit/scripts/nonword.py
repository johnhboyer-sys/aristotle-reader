import csv, re, sys, collections, json
from pathlib import Path
ROOT = Path("/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn")
sys.path.insert(0, str(ROOT/"docs/jst/compare")); import compare_vn_ocr as C
sys.path.insert(0, str(ROOT/"sources/john-of-st-thomas-vetera-novis/scan/work/ww")); import wwlex
lex = C.load_lexicon(C.LEXICON); ww = wwlex.Lex()
# VN corpus counts
cnt = collections.Counter()
import glob
for f in glob.glob(str(ROOT/"sources/john-of-st-thomas-vetera-novis/cursus-philosophicus-thomisticus-*.la-en.json")):
    s = open(f).read()
    for w in re.findall(r"[A-Za-zÀ-ÿæœÆŒ]+", s): cnt[C.fold(w)] += 1
def ok(w):
    f = C.fold(w)
    return not f or any(ch.isdigit() for ch in w) or cnt[f] >= 2 or C.in_lex(f, lex) or ww.ok(w)
csv.field_size_limit(10**8)
rows = list(csv.DictReader(open(ROOT/"docs/jst/corrections/vn-corrections.tsv"), delimiter="\t"))
for r in rows:
    if r["kind"] == "punctuation": continue
    sw = re.findall(r"[^\W\d_]+", r["should_read"])
    bad = [w for w in sw if not ok(w) and len(w) > 1]
    if bad:
        print(r["n"], r["kind"], r["print_location"][:44], "|", r["vn_reads"][:40], "->", r["should_read"][:50], "| nonword:", bad, "|", r["source_file"][:22], "|", r["status"][:30])
