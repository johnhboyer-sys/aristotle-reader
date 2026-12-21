"""A page of pairs for the eye: a word the overlay found set with its letters apart, and the same word
set close on the same pages, one over the other at one scale.

    KRAKEN_PYTHON docs/jst/overlay/spacing_examples.py N OUTDIR [M ...]   # N: an overlay page already made (p78);
                                                                          # M: others, whose scan pages are searched for twins too
    KRAKEN_PYTHON docs/jst/overlay/spacing_examples.py --selftest
    (cd OUTDIR && python3 -m http.server PORT)

It sets both columns of every scan page those overlay pages read (about 5 seconds a column, one core),
so every word there has its letters' places.  A word's gap is the middle extra room between its
letters, as type_fit.spaced measures it.  The twin is the same word in plain type, not found spread and not heavy
(type_fit.weights under 1.15), whose width is the middle one of those found.  One the fit set in bold, and one it set in
italic, are shown too if these pages have them.  found.pkl in OUTDIR keeps the fit; delete it to fit again.  Tesseract's word boxes will not do here: they run two spread words together.
The page rules nothing."""
import collections, json, pickle, sys
from pathlib import Path
import numpy as np
import columns as C, type_fit as tf

QC = C.QC
core = lambda w: "".join(c for c in w if c.isalnum())


def trim(ink: np.ndarray, x0: int, x1: int) -> tuple[int, int]:
    """The span's sides moved to the ink: out while a side stands on ink (12 pixels at most), then in over blank."""
    col, w = ink.any(0), ink.shape[1]
    a, b = max(0, x0), min(w, x1)
    while a > 0 and col[a] and x0 - a < 12: a -= 1
    while b < w and col[b - 1] and b - x1 < 12: b += 1
    while a < b - 1 and not col[a]: a += 1
    while b > a + 1 and not col[b - 1]: b -= 1
    return a, b


def pick(widths: list[int]) -> int | None:
    """Which of the twins to show: the one of middle width."""
    return sorted(range(len(widths)), key=lambda k: widths[k])[len(widths) // 2] if widths else None


def words(l: dict, here) -> list[dict]:
    """Each word of a set line: its text, the middle extra room between its letters, its ink's width, its
    picture, and its kind: bold, italic or small as the fit set it, heavy if only its ink says so, else ''."""
    word, k, own = np.cumsum(l["gap"]), l["k"], tf._own(l)[tf.EDGE:-tf.EDGE]
    far, heavy, out = set(tf.spaced(l, here)), tf.weights(l, here), []
    for w, tok in enumerate(l["text"].split()):
        i = np.flatnonzero(word == w)
        over = [l["xi"][b] - l["xi"][a] - here.r[k[a]] - here.q[k[b]] for a, b in zip(i, i[1:])
                if min(k[a], k[b]) >= 0 and l["ch"][a][0].isalpha() and l["ch"][b][0].isalpha()]
        if not len(i) or len(over) < 3:
            continue
        j = [x for x in i if l["ch"][x][0].isalnum()]             # the word is measured without its stops
        a, b = trim(own > .3, int(l["xi"][j[0]]) - 6, int(l["xi"][j[-1]]) + 7)
        A, B = max(0, min(a, int(l["xi"][i[0]]) - 6) - 10), max(b, int(l["xi"][i[-1]]) + 7) + 10
        kind = "bold" if w in l.get("bd", ()) else "italic" if w in l.get("it", ()) else "small" if w in l.get("sc", ()) else "heavy" if heavy[w] >= 1.15 else ""
        out.append({"tok": tok, "gap": float(np.median(over)), "apart": w in far, "w": b - a, "n": w, "id": l["id"], "kind": kind,
                    "weight": float(heavy[w]), "pic": 1 - np.clip(own[:, A:B], 0, 1), "left": a - A})
    return out


def main(n: int, out: Path, more: list[int] = ()) -> None:
    from PIL import Image, ImageDraw, ImageFont
    q = json.loads((C.OUT / f"p{n}/queue.json").read_text(encoding="utf-8"))
    want = {(e["id"], d["word"]) for e in q["entries"] for d in e["styles"] if d["scan"] == "letters apart"}
    given = {e["id"]: e["text"] for e in q["entries"]}
    out.mkdir(parents=True, exist_ok=True)
    C.PLACES = out / "places.jsonl"; C.places.cache_clear()
    near = "".join((C.OUT / f"p{m}/places.jsonl").read_text(encoding="utf-8") for m in dict.fromkeys([n, *more]))
    cols = sorted({(int(json.loads(x)["id"][4:8]), s) for x in near.splitlines() for s in "LR"})
    # up to three columns more for each spread word, from the pages the type was learned and tested on,
    # since a word of a set phrase (Ad confirmationem) is spread wherever these pages have it
    far, seen = [json.loads(x) for x in open(C.OUT / "places.jsonl", encoding="utf-8")], collections.Counter()
    words_wanted = {core(given[i].split()[k]) for i, k in want}
    extra = set()
    for r in far:
        c = (int(r["id"][4:8]), r["id"][9])
        for w in {core(x) for x in r["text"].split()} & words_wanted:
            if c not in cols and c[1] in "LR" and (c in extra or seen[w] < 3):
                seen[w] += c not in extra; extra.add(c)
    C.PLACES.write_text(near + "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in far if int(r["id"][4:8]) in {p for p, _ in extra}), encoding="utf-8")   # whole pages: a column's edges need both
    C.places.cache_clear(); C.build.cache_clear()
    ty, found, kept = tf.Type.load(C.OUT / "type.npz"), [], out / "found.pkl"      # kept: the fit is the slow part
    if kept.exists():
        found = pickle.loads(kept.read_bytes())
    else:
        for page, side in cols + sorted(extra):
            col, _ = C.column(page, side, given)
            here = tf.set_column(col, ty)
            found += [w for l in col for w in words(l, here)]
            print(page, side, len(found), flush=True)
        kept.write_bytes(pickle.dumps(found))
    targets = [w for w in found if (w["id"], w["n"]) in want]
    lines = {i for i, _ in want}
    font, done, skipped = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22), [], []
    for t in targets:
        same = [w for w in found if core(w["tok"]) == core(t["tok"]) and not w["apart"] and w["gap"] < 1.5 and w["id"] not in lines]
        row = []
        for kind in ("", "bold", "italic"):
            of = [w for w in same if w["kind"] == kind and (kind != "bold" or w["weight"] >= .9)]   # a blurred plain word can be set as bold; its ink is light for bold
            k = pick([w["w"] for w in of])
            row.append(of[k] if k is not None else None)
        if not any(row):
            skipped.append(t["tok"]); continue
        done.append((t, *row))
    done.sort(key=lambda d: -d[0]["gap"])
    Z, rows = 3, []
    for k, (t, c, b, it) in enumerate(done):
        show = [(w, name) for w, name in ((c, "set close"), (b, "bold"), (it, "italic"), (t, "set apart")) if w]
        ims = [Image.fromarray(np.uint8(255 * w["pic"])) for w, _ in show]
        ims = [im.resize((im.width * Z, im.height * Z), Image.BICUBIC) for im in ims]
        pad, top = max(w["left"] for w, _ in show) * Z, 34           # every row's word starts at one place
        W = max(pad - w["left"] * Z + im.width for (w, _), im in zip(show, ims)) + 20
        pic = Image.new("RGB", (W, sum(im.height + top for im in ims) + 8), "white")
        dr, y = ImageDraw.Draw(pic), 0
        for (w, name), im in zip(show, ims):
            dr.text((10, y + 4), f"{name} · {QC.label(w['id'])}", fill=(90, 90, 90), font=font)
            pic.paste(im, (10 + pad - w["left"] * Z, y + top)); y += im.height + top
        ref = c or b or it
        x = 10 + pad + ref["w"] * Z                      # where the close word ends, through every row
        dr.line([(x, top), (x, pic.height - 8)], fill=(200, 30, 30), width=3)
        pic.save(out / f"pair-{k:02d}.png", optimize=True)
        rows.append(f'<section><h2>{QC.esc(core(t["tok"]))}</h2><img src="pair-{k:02d}.png" alt="{QC.esc(core(t["tok"]))}: {", ".join(name for _, name in show)}">'
                    f'<p>{t["gap"] - ref["gap"]:+.1f} between each pair of letters · {t["w"] - ref["w"]:+d} in the whole word</p></section>')
    html = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>JST · letters set apart · page {n}</title><style>body{{font:18px/1.4 system-ui,sans-serif;margin:0;padding:0 .8rem 3rem;background:#f4f2ec;color:#1d1c1a}}'
            'h1{font-size:1.2rem;margin:.8rem 0 .2rem}h2{font:600 1.5rem Georgia,serif;margin:1.6rem 0 .3rem}img{max-width:100%;height:auto;display:block;border:1px solid #d8d3c4;background:#fff}'
            'p{margin:.3rem 0}.k{color:#c81e1e;font-weight:600}</style></head><body>'
            f'<h1>Letters set apart · page {n} · {len(done)} words</h1><p>The same word from the scan at one size: set close, in bold and in italic where these pages have it, and set apart. <span class="k">Red line</span>: where the first one ends. Widest gaps first. Numbers are pixels of the picture before it was enlarged {Z} times.</p>'
            + "".join(rows) + '</body></html>')
    (out / "index.html").write_text(html, encoding="utf-8")
    if not done:
        raise SystemExit("no pair: nothing was examined")
    print(f"{len(done)} pairs -> {out / 'index.html'}; spread words with fewer than four letters or no close twin on these pages: {len(want) - len(done)} {skipped}")
    for t, *row in done:
        print(f"  {core(t['tok']):16} apart {t['w']:4} gap {t['gap']:4.1f} weight {t['weight']:.2f} {QC.label(t['id'])}"
              + "".join(f" | {name} {w['w']:4} gap {w['gap']:4.1f} weight {w['weight']:.2f} {QC.label(w['id'])}" for w, name in zip(row, ("close", "bold", "italic")) if w))


def selftest() -> None:
    ink = np.zeros((4, 60), bool); ink[:, 10:30] = True; ink[:, 40:50] = True
    assert trim(ink, 12, 27) == (10, 30), trim(ink, 12, 27)        # a box inside its word goes out to the ink
    assert trim(ink, 5, 35) == (10, 30)                            # a loose box comes in
    assert trim(ink, 12, 33) == (10, 30), "took the next word in"
    assert pick([]) is None and pick([50]) == 0 and pick([90, 50, 52, 51, 49]) == 3, pick([90, 50, 52, 51, 49])
    assert core("exercitium.") == "exercitium" == core("«exercitium")
    print("selftest ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    elif len(sys.argv) >= 3:
        main(int(sys.argv[1]), Path(sys.argv[2]), [int(m) for m in sys.argv[3:]])
    else:
        raise SystemExit(__doc__)
