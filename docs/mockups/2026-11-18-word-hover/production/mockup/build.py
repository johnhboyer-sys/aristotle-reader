"""Word-hover mock-up on the live reader's own markup and stylesheet: NE Book I, Ostwald (2026-11-23).

  python3 -I production/mockup/build.py <live reader html> <live css>   # writes production/mockup/index.html (gitignored)

The live page (aristotle.johnhboyer.com/EN/book/1) is pre-rendered with every chapter. This takes its
reader body, maps each Greek .tok and each English word onto the alignment numbering (production cuts),
and adds the hover. Alignments: John's reviewed golds for I.3-I.5, the two-model production merge for the
rest (Literal = Opus and Codex agree; Loose and Supplied from Opus).
"""
import json, re, sys, io, contextlib, runpy, difflib, html
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).parent; ROOT = HERE.parent.parent   # .../2026-11-18-word-hover
PROD = HERE.parent
live = Path(sys.argv[1]).read_text(); css = Path(sys.argv[2]).read_text()

# --- the reader body, comments stripped ------------------------------------------------------------
i = live.index('<div class="reader-body')
depth, j = 0, i
for m in re.finditer(r"<(/?)div\b[^>]*>", live[i:]):
    depth += -1 if m.group(1) else 1
    if depth == 0: j = i + m.end(); break
body = re.sub(r"<!--.*?-->", "", live[i:j], flags=re.S)
body = re.sub(r"<script\b.*?</script>", "", body, flags=re.S)

# --- walk it: Greek tokens in order, English words per chapter (skipping footnote buttons and ticks) --
WORD = re.compile(r"[A-Za-z’'-]+")
class Walk(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True)
        s.stack, s.toks, s.words, s.chapter = [], [], {}, None
    def handle_starttag(s, tag, attrs):
        a = dict(attrs); cls = a.get("class", "") or ""
        if "seg-row" in cls.split(): s.chapter = a.get("data-chapter")
        s.stack.append((tag, cls))
    def handle_endtag(s, tag):
        while s.stack:
            t, _ = s.stack.pop()
            if t == tag: break
    def handle_data(s, data):
        classes = [c for _, cls in s.stack for c in cls.split()]
        if "tok" in classes: s.toks.append(data); return
        if "english-col" in classes and "fn-marker" not in classes and "bk-num" not in classes and s.chapter:
            s.words.setdefault(s.chapter, []).extend(WORD.findall(data))
w = Walk(); w.feed(body)
norm = lambda t: re.sub(r"[^\w]", "", t.lower())

chapters = [str(c) for c in range(1, 14)]
cuts = {c: json.loads((PROD / "cuts" / f"en-1-{c}.json").read_text()) for c in chapters}
greek_cut = [f for c in chapters for _, f in cuts[c]["greek"]]
assert [norm(t) for t in w.toks] == [norm(t) for t in greek_cut], "live Greek tokens differ from the cut"

# English: live words -> cut word numbers, per chapter (difflib, in case the live English was corrected since the cut)
wmap, report = {}, []
for c in chapters:
    lw, cw = w.words.get(c, []), cuts[c]["words"]
    sm = difflib.SequenceMatcher(a=[x.lower() for x in lw], b=[x.lower() for x in cw], autojunk=False)
    m = [-1] * len(lw)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size): m[blk.a + k] = blk.b + k
    wmap[c] = m
    report.append(f"I.{c}: {sum(x >= 0 for x in m)}/{len(cw)} cut words found on the live page ({len(lw)} live words)")

# --- alignments per chapter, as chapter-local token and word numbers -------------------------------
def units_from_ids(c, units):
    pos = {g: i for i, (g, _) in enumerate(cuts[c]["greek"])}
    return [{"t": sorted(pos[k] for k in u["g"]), "lit": sorted(u["lit"]), "loose": sorted(u["loose"]), "sup": sorted(u["sup"])} for u in units]

def units_from_gold(c, path, db):
    sys.argv = ["x", f"--db={db}"] + (["--all"] if c == "3" else [])
    with contextlib.redirect_stdout(io.StringIO()):
        S = runpy.run_path(str(ROOT / path))
    order = [g for g, _ in S["d"]["greek"]]; pos = {g: i for i, g in enumerate(order)}
    out = []
    if c == "3":
        for u in S["scope"]:
            lit, sup = S["G_lit"][u], S["G_sup"][u]; loose = S["G_lo"][u] - sup
            out.append({"t": sorted(pos[k] for k in u), "lit": sorted(lit), "loose": sorted(loose), "sup": sorted(sup)})
    else:
        for u in S["UNITS"]:
            lit, loose, sup = S["G"][u]
            out.append({"t": sorted(pos[k] for k in u), "lit": sorted(lit), "loose": sorted(loose), "sup": sorted(sup)})
    return out

GOLD = {"3": ("test-i3/score_i3.py", "john-snap-7"), "4": ("test-i4/score_i4.py", "john-snap-3"), "5": ("test-i5/score_i5.py", "john-snap-2")}
align, source = {}, {}
for c in chapters:
    if c in GOLD:
        align[c] = units_from_gold(c, *GOLD[c]); source[c] = "reviewed"
    else:
        align[c] = units_from_ids(c, json.loads((PROD / "merged" / f"en-1-{c}.json").read_text())["units"]); source[c] = "production"
    n = len(cuts[c]["greek"])
    assert sorted(t for u in align[c] for t in u["t"]) == list(range(n)), f"I.{c}: units do not cover the chapter"

# --- sentences: Greek split at . · ; after a token; English at . ? ! -------------------------------
gsent = {}
for c in chapters:
    d = cuts[c]; s, out = 0, []
    by_line = {}
    for g, f in d["greek"]: by_line.setdefault(g.rsplit(".", 1)[0], []).append((g, f))
    ends = set()
    for lid, toks in by_line.items():
        txt, p = d["lines"][lid], 0
        for g, f in toks:
            at = txt.index(f, p); p = at + len(f)
            if re.match(r"\s*[.·;·;]", txt[p:]): ends.add(g)
    for g, _ in d["greek"]:
        out.append(s)
        if g in ends: s += 1
    gsent[c] = out
esent = {}
for c in chapters:
    d = cuts[c]; spans = [m.span() for m in re.finditer(r"[A-Za-z’'-]+", d["english"])]
    out, s = [], 0
    for k, (a, b) in enumerate(spans):
        out.append(s)
        nxt = spans[k + 1][0] if k + 1 < len(spans) else len(d["english"])
        if re.search(r"[.?!]", d["english"][b:nxt]): s += 1
    esent[c] = out

data = {"chapters": chapters, "ntoks": [len(cuts[c]["greek"]) for c in chapters], "wmap": wmap, "align": align,
        "gsent": gsent, "esent": esent, "source": source}
tpl = (HERE / "template.html").read_text()
page = tpl.replace("/*CSS*/", css).replace("<!--BODY-->", body).replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))
(HERE / "index.html").write_text(page)
print("\n".join(report))
print(f"index.html: {len(page) // 1024} KB; tokens {len(w.toks)}; units {sum(len(v) for v in align.values())}")
