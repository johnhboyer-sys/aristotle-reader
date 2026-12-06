"""A level-columns test page for any work and book, on the live reader page, anchored by the Haiku corpus run
(John 2026-12-05 22:19: "Give me test page").

  python3 -I production/site-design/level-build.py <Work> <book> [<slot>]   # e.g. Pol 1; slot default english

Writes production/site-design/out/level-<Work>-<book>/ (gitignored): reader.html (the live page, scripts
stripped), align.json (chapters, token counts, live-word -> cut-word maps, Haiku's units), lex.json (the
dictionary panel), reader.js and b.css. Open reader.html#lv-link-click.
"""
import json, re, sys, subprocess, unicodedata, difflib, glob
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).parent; PROD = HERE.parent; CORPUS = PROD / "corpus"
SITE, DATA = "https://aristotle.johnhboyer.com", "https://aristotle-data.johnhboyer.com"
WORK, BOOK = sys.argv[1], int(sys.argv[2]); SLOT = sys.argv[3] if len(sys.argv) > 3 else "english"
OUT = HERE / "out" / f"level-{WORK}-{BOOK}"; LIVE = OUT / "live"
for d in (OUT, LIVE, OUT / "plates/desk", OUT / "plates/phone"): d.mkdir(parents=True, exist_ok=True)
def get(url, path):
    if not path.exists(): subprocess.run(["curl", "-sfL", url, "-o", str(path)], check=True)
    return path
live = get(f"{SITE}/{WORK}/book/{BOOK}/", LIVE / "reader.html").read_text()
css = re.search(r'href="(/_astro/b\.[^"]+\.css)"', live).group(1)
get(SITE + css, OUT / "b.css")
for p in (f"desk/{WORK}.jpg", f"phone/{WORK}.jpg"):
    try: get(f"{SITE}/plates/{p}", OUT / "plates" / p)
    except subprocess.CalledProcessError: pass

# --- the live body: Greek tokens in order, English words per chapter -------------------------------
i = live.index('<div class="reader-body'); depth, j = 0, i
for m in re.finditer(r"<(/?)div\b[^>]*>", live[i:]):
    depth += -1 if m.group(1) else 1
    if depth == 0: j = i + m.end(); break
body = re.sub(r"<!--.*?-->|<script\b.*?</script>", "", live[i:j], flags=re.S)
WORD = re.compile(r"[A-Za-z’'-]+")
class Walk(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True); s.stack, s.toks, s.words, s.chapter, s.order = [], [], {}, None, []
    def handle_starttag(s, tag, attrs):
        a = dict(attrs); cls = a.get("class", "") or ""
        if "seg-row" in cls.split():
            s.chapter = a.get("data-chapter")
            if s.chapter not in s.order: s.order.append(s.chapter)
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
norm = lambda t: re.sub(r"[^\w]", "", unicodedata.normalize("NFC", t.lower()))

chapters = [c for c in w.order if (CORPUS / "cuts" / f"{WORK}-{BOOK:02d}-{int(c):02d}-{SLOT}.json").exists()]
assert chapters == w.order, f"chapters without a cut: {set(w.order) - set(chapters)}"
cuts = {c: json.loads((CORPUS / "cuts" / f"{WORK}-{BOOK:02d}-{int(c):02d}-{SLOT}.json").read_text()) for c in chapters}
greek_cut = [f for c in chapters for _, f in cuts[c]["greek"]]
assert [norm(t) for t in w.toks] == [norm(t) for t in greek_cut], f"live Greek tokens differ from the cut ({len(w.toks)} live, {len(greek_cut)} cut)"

wmap, align, report = {}, {}, []
for c in chapters:
    lw, cw = w.words.get(c, []), cuts[c]["words"]
    sm = difflib.SequenceMatcher(a=[x.lower() for x in lw], b=[x.lower() for x in cw], autojunk=False)
    m = [-1] * len(lw)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size): m[blk.a + k] = blk.b + k
    wmap[c] = m
    pos = {g: i for i, (g, _) in enumerate(cuts[c]["greek"])}
    stem = f"{WORK}-{BOOK:02d}-{int(c):02d}-{SLOT}"
    files = sorted(glob.glob(str(CORPUS / "out" / f"{stem}-p*-claude-haiku-5-5.json")), key=lambda f: int(re.search(r"-p(\d+)-", f).group(1)))
    units = [u for f in files for u in (json.load(open(f)).get("units") or [])]
    nw = len(cw)
    align[c] = [{"t": sorted(pos[k] for k in u["g"] if k in pos), "lit": sorted(x for x in u["lit"] if 0 <= x < nw),
                 "loose": sorted(x for x in u["loose"] if 0 <= x < nw), "sup": sorted(x for x in u.get("sup", []) if 0 <= x < nw)}
                for u in units if any(k in pos for k in u["g"])]
    cov = len({t for u in align[c] for t in u["t"]})
    report.append(f"ch {c}: {sum(x >= 0 for x in m)}/{len(lw)} live words mapped; {cov}/{len(pos)} tokens in Haiku units ({len(files)} parts)")
zeros = {c: [0] * len(cuts[c]["greek"]) for c in chapters}
data = {"chapters": chapters, "ntoks": [len(cuts[c]["greek"]) for c in chapters], "wmap": wmap, "align": align,
        "gsent": zeros, "esent": {c: [0] * len(cuts[c]["words"]) for c in chapters}, "source": {c: "haiku" for c in chapters}}
(OUT / "align.json").write_text(json.dumps(data, separators=(",", ":")))

# --- dictionary panel: first analysis of each token, as site-design/build.py ----------------------
A = json.loads(get(f"{DATA}/{WORK}/analyses.json", LIVE / "analyses.json").read_text())
LEM = json.loads(get(f"{DATA}/lemmata.json", HERE / "out/live/lemmata.json").read_text())
LSJ = json.loads(get(f"{DATA}/lsj-heads.json", HERE / "out/live/lsj-heads.json").read_text())
BL = dict(zip("αβγδεζηθικλμνξοπρσςτυφχψω", "abgdezhqiklmncoprsstufxyw"))
BM = {"̓": ")", "̔": "(", "́": "/", "̀": "/", "͂": "=", "̈": "+", "ͅ": "|"}
def beta(x):
    x = unicodedata.normalize("NFD", x.lower().replace("’", "'"))
    return "".join(BL.get(ch, BM.get(ch, "'" if ch == "'" else "")) for ch in x)
def analysis(x):
    b = beta(x); tries = [b]
    if b.count("/") + b.count("=") > 1: k = b.rfind("/"); tries.append(b[:k] + b[k + 1:])
    tries.append(b.replace("'", ""))
    for k in tries:
        if k in A:
            a = A[k][0]; lem = a.get("lemma", ""); head = (LEM.get(lem) or LSJ.get(lem) or {}).get("head", "")
            return [head, a.get("gloss", ""), a.get("parse", "")]
    return None
lex = [analysis(t) for t in w.toks]
(OUT / "lex.json").write_text(json.dumps(lex, ensure_ascii=False, separators=(",", ":")))

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
         'family=Cardo:ital,wght@0,400;0,700;1,400&family=EB+Garamond:ital,wght@0,400;0,500;1,400&family=Gentium+Book+Plus:ital,wght@0,400;0,700;1,400'
         '&family=Literata:ital,opsz,wght@0,7..72,400;0,7..72,600;1,7..72,400&family=Sofia+Sans:wght@400;500;600;650;700&family=Oswald:wght@500;600;700&display=swap">')
page = re.sub(r"<script\b.*?</script>", "", live, flags=re.S)
page = re.sub(r'\s(props|opts|component-url|renderer-url)="[^"]*"', "", page)
page = re.sub(r'<link rel="(manifest|icon)"[^>]*>', "", page)
page = re.sub(r'<link rel="stylesheet" href="/fonts/fonts\.css"[^>]*>', FONTS, page)
page = page.replace(f'href="{css}"', 'href="b.css"').replace('<html lang="en">', '<html lang="en" data-theme="light">')
page = re.sub(rf'(src|srcset)="/plates/(desk|phone)/{WORK}\.jpg"', rf'\1="plates/\2/{WORK}.jpg"', page)
page = re.sub(r'<picture class="th-dark">.*?</picture>', "", page, flags=re.S)
page = re.sub(r'href="mailto:[^"]*"', 'href="#"', page)
mock = (HERE / "mock.css").read_text()
page = page.replace("</body>", f'<style>{mock}</style><script>window.__LV_OTHER = 1</script><script src="lc.js"></script><script src="reader.js"></script></body>')
(OUT / "reader.html").write_text(page)
(OUT / "reader.js").write_text((HERE / "reader.js").read_text())
(OUT / "lc.js").write_text((HERE / "lc.js").read_text())
print("\n".join(report)); print(f"reader.html {len(page) // 1024} KB, align.json {(OUT / 'align.json').stat().st_size // 1024} KB, dictionary {sum(x is not None for x in lex)}/{len(lex)}")
