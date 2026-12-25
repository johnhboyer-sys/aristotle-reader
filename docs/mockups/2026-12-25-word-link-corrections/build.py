"""Fill template.html with the passage and the site's fonts, and write the page OUTSIDE the repo.

  python3 build.py <dist folder with EN/book-02.json and EN/word-links/ostwald-02.json> <page to write>

The built page holds a few lines of Ostwald's translation, so it is not committed. The template holds none."""
import base64, hashlib, json, re, sys
from pathlib import Path

here = Path(__file__).resolve()
root = here.parents[3]
dist, out = Path(sys.argv[1]), Path(sys.argv[2]).resolve()
if root in out.parents:
    sys.exit("write the page outside the repo: it holds Ostwald's text")
FIRST, LAST = 788, 850                      # words of II.6, by the word links' own count
LINES = ["1106b36", "1107a1", "1107a2", "1107a3"]
STOP = ("1107a3", 3)                        # the last Greek word shown

book = json.loads((dist / "EN/book-02.json").read_text())
raw = (dist / "EN/word-links/ostwald-02.json").read_bytes()
group = next(g for g in json.loads(raw)["groups"] if g["chapters"] == ["6"])
text = " ".join(re.sub(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]", "", p["text"]).strip()
                for s in book["segments"] for p in s["third"] or [] if p["chapter"] == "6")
found = [m for m in re.finditer(r"[A-Za-z’'-]+", text)]
words = [re.sub(r"\s+", "", text[found[n].start():found[n + 1].start()]) for n in range(FIRST, LAST + 1)]
sentences, a = [], FIRST
for n, w in enumerate(words, FIRST):
    if re.search(r"[.?!]", w):
        sentences.append([a, n]); a = n + 1

greek, s = [], 0
for seg in book["segments"]:
    for line in seg["greek"]:
        key = f"{seg['column']}{line['n']}"
        if key not in LINES:
            continue
        toks = []
        for i, t in enumerate(line["tokens"]):
            if (key, i) > STOP and key == STOP[0]:
                break
            end = line["tokens"][i + 1]["o"] if i + 1 < len(line["tokens"]) else len(line["text"])
            after = line["text"][t["o"] + len(t["t"]):end]
            toks.append({"t": t["t"], "after": after, "s": s})
            s += bool(re.search(r"[.·;]", after))
        greek.append({"line": key, "label": {"1106b36": "", "1107a1": "1107a"}.get(key, ""), "toks": toks})
shown = {(g["line"], i) for g in greek for i in range(len(g["toks"]))}
units = [[[t[:2] for t in u[0]], *[[n for n, _ in k if FIRST <= n <= LAST] for k in u[1:]]]
         for u in group["units"] if all((t[0], t[1]) in shown for t in u[0])]
data = {"release": hashlib.sha256(raw).hexdigest()[:12], "first": FIRST, "words": words, "sentences": sentences, "greek": greek, "units": units}

def face(name, file, weight, rng):
    b = base64.b64encode((root / "app/public/fonts" / file).read_bytes()).decode()
    return f"@font-face{{font-family:'{name}';font-weight:{weight};src:url(data:font/woff2;base64,{b}) format('woff2');unicode-range:{rng}}}"
LATIN = "U+0000-00FF,U+2000-206F,U+2191,U+2193"
fonts = "\n".join([
    face("Gentium Book Plus", "gentium-book-plus-400-latin.woff2", 400, LATIN),
    face("Gentium Book Plus", "gentium-book-plus-400-greek.woff2", 400, "U+0370-03FF"),
    face("Gentium Book Plus", "gentium-book-plus-400-greek-ext.woff2", 400, "U+1F00-1FFF"),
    face("Sofia Sans", "sofia-sans-latin.woff2", "1 1000", LATIN),
    face("Sofia Sans", "sofia-sans-greek.woff2", "1 1000", "U+0370-03FF"),
    face("Oswald", "oswald-latin.woff2", "200 700", LATIN)])
page = here.with_name("template.html").read_text()
assert page.count("/*DATA*/null") == 1 and page.count("/*FONTS*/") == 1
out.write_text(page.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")).replace("/*FONTS*/", fonts))
print(f"{len(words)} words, {len(units)} units, sentences {sentences}, release {data['release']}, {out.stat().st_size} bytes")
