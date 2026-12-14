"""Where word links go on the site: reader and work-page options, on the live pages (2026-12-05).

  python3 -I production/site-design/build.py      # writes production/site-design/out/ (gitignored)

Fetches the live Nicomachean Ethics work page and Book I reader page, strips their scripts, and adds
the hover from production/mockup/build.py (same alignments: John's golds for I.3-I.5, Opus and Codex
for the rest). out/index.html is a flip page: one question at a time, each option on the real page.
"""
import json, re, sys, io, contextlib, runpy, subprocess, unicodedata
from pathlib import Path

HERE = Path(__file__).parent; OUT = HERE / "out"; LIVE = OUT / "live"
SITE, DATA = "https://aristotle.johnhboyer.com", "https://aristotle-data.johnhboyer.com"
for d in (OUT, LIVE, OUT / "plates/desk", OUT / "plates/phone"): d.mkdir(parents=True, exist_ok=True)

def get(url, path):
    if not path.exists(): subprocess.run(["curl", "-sfL", url, "-o", str(path)], check=True)
    return path
reader = get(f"{SITE}/EN/book/1/", LIVE / "reader.html").read_text()
work = get(f"{SITE}/EN/", LIVE / "work.html").read_text()
attribution = get(f"{SITE}/attribution/", LIVE / "attribution.html").read_text()
css = re.search(r'href="(/_astro/b\.[^"]+\.css)"', reader).group(1)
assert css in work, "the work page links another stylesheet"
get(SITE + css, OUT / "b.css")
for p in ("desk/EN.jpg", "phone/EN.jpg"): get(f"{SITE}/plates/{p}", OUT / "plates" / p)
A = json.loads(get(f"{DATA}/EN/analyses.json", LIVE / "analyses.json").read_text())
LEM = json.loads(get(f"{DATA}/lemmata.json", LIVE / "lemmata.json").read_text())
LSJ = json.loads(get(f"{DATA}/lsj-heads.json", LIVE / "lsj-heads.json").read_text())

# --- alignments, from the Book I mock-up builder (it also rewrites its own gitignored index.html) ---
sys.argv = ["build.py", str(LIVE / "reader.html"), str(OUT / "b.css")]
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(str(HERE.parent / "mockup" / "build.py"))
data = G["data"]

# --- dictionary panel: first analysis of each Book I token, as the live panel shows it ---------------
BL = dict(zip("αβγδεζηθικλμνξοπρσςτυφχψω", "abgdezhqiklmncoprsstufxyw"))
BM = {"̓": ")", "̔": "(", "́": "/", "̀": "/", "͂": "=", "̈": "+", "ͅ": "|"}
def beta(w):
    w = unicodedata.normalize("NFD", w.lower().replace("’", "'"))
    return "".join(BL.get(c, BM.get(c, "'" if c == "'" else "")) for c in w)
def analysis(w):
    b = beta(w); tries = [b]
    if b.count("/") + b.count("=") > 1: i = b.rfind("/"); tries.append(b[:i] + b[i + 1:])
    tries.append(b.replace("'", ""))
    for k in tries:
        if k in A:
            a = A[k][0]; lem = a.get("lemma", "")
            head = (LEM.get(lem) or LSJ.get(lem) or {}).get("head", "")
            return [head, a.get("gloss", ""), a.get("parse", "")]
    return None
lex = [analysis(t) for t in G["w"].toks]
print(f"dictionary: {sum(x is not None for x in lex)}/{len(lex)} tokens found")

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
         'family=Cardo:ital,wght@0,400;0,700;1,400&family=EB+Garamond:ital,wght@0,400;0,500;1,400&family=Gentium+Book+Plus:ital,wght@0,400;0,700;1,400'
         '&family=Literata:ital,opsz,wght@0,7..72,400;0,7..72,600;1,7..72,400&family=Sofia+Sans:wght@400;500;600;650;700&family=Oswald:wght@500;600;700&display=swap">')
def strip(page):
    page = re.sub(r"<script\b.*?</script>", "", page, flags=re.S)
    page = re.sub(r'\s(props|opts|component-url|renderer-url)="[^"]*"', "", page)
    page = re.sub(r'<link rel="(manifest|icon)"[^>]*>', "", page)
    page = re.sub(r'<link rel="stylesheet" href="/fonts/fonts\.css"[^>]*>', FONTS, page)
    page = page.replace(f'href="{css}"', 'href="b.css"').replace('<html lang="en">', '<html lang="en" data-theme="light">')
    page = re.sub(r'(src|srcset)="/plates/(desk|phone)/EN\.jpg"', r'\1="plates/\2/EN.jpg"', page)
    page = re.sub(r'<picture class="th-dark">.*?</picture>', "", page, flags=re.S)
    page = re.sub(r'href="mailto:[^"]*"', 'href="#"', page)   # the mock carries no address
    return page
mock = (HERE / "mock.css").read_text()
r = strip(reader).replace("</body>", f'<style>{mock}</style><script src="reader.js"></script></body>')
w = strip(work).replace("</body>", f'<style>{mock}</style><script src="work.js"></script></body>')
for page, name in ((r, "reader"), (w, "work")):
    assert "<script" not in page.replace(f'<script src="{name}.js">', ""), f"{name}: a live script survived"
# the explainer: the live attribution page's frame, its <main> replaced by about-body.html
a = strip(attribution)
a = re.sub(r"<main\b.*?</main>", lambda m: (HERE / "about-body.html").read_text(), a, count=1, flags=re.S)
a = re.sub(r"<title>.*?</title>", "<title>Word links — Aristotle Reader</title>", a, count=1)
a = a.replace("</body>", f"<style>{mock}</style></body>")
assert "<script" not in a, "about: a live script survived"
(OUT / "about.html").write_text(a)
(OUT / "reader.html").write_text(r); (OUT / "work.html").write_text(w)
(OUT / "align.json").write_text(json.dumps(data, separators=(",", ":")))
(OUT / "lex.json").write_text(json.dumps(lex, ensure_ascii=False, separators=(",", ":")))
for f in ("reader.js", "work.js", "index.html"): (OUT / f).write_text((HERE / f).read_text())
# The level-columns page (its own artifact, 2026-12-05): the same flip page and reader, its own questions.
import re as _re
_flip = (HERE / "index.html").read_text()
_q = _re.search(r"const Q = \[\n.*?\n\];", _flip, _re.S)
assert _q, "flip page questions not found"
_flip = _flip.replace(_q.group(0), (HERE / "level-questions.js").read_text().strip())
_flip = _flip.replace("<title>Word Links Placement</title>", "<title>Level Columns</title>").replace("<h1>Word links on the site</h1>", "<h1>Greek and English kept level</h1>")
assert "Level Columns" in _flip and "lv-none" in _flip
(OUT / "level-index.html").write_text(_flip)
print(f"reader.html {len(r) // 1024} KB, work.html {len(w) // 1024} KB, align.json {(OUT / 'align.json').stat().st_size // 1024} KB")
