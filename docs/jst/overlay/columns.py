"""A column of tome 1 ready for type_fit: its ink enlarged, its lines' boxes, kraken's letter
places (read_places.py) and our text in the print's form (as quick_check.build makes it).

`use` marks the lines the type may be learned from: plain body lines where kraken, Opus and our
text are the same to the letter, no word in capitals (small or full, our text does not say which),
and no heavier than the column's usual ink (a bold line is)."""
from __future__ import annotations
import collections, functools, json, re, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(Path(__file__).resolve().parent), str(ROOT / "docs/jst/review")]
import line_review as LR   # noqa: E402
import quick_check as QC   # noqa: E402
import type_fit as tf      # noqa: E402

S = QC.S
OUT = S / "overlay"
PLACES = OUT / "places.jsonl"
CAPITALS = re.compile(r"[A-ZÆŒ]{2}")


# our text keeps VN's oe where the print joins the two; coexistens, coercendi, Noe, Boetii and poetica
# are printed apart (all 130 places in tome 1 looked over against Opus's reading, 2026-12-17)
JOINED = re.compile(r"(?i)(?<![a-zæœ])(?:(c)oe(?=[lnp])|([pf])oe(?=[nm])|(pro)oe(?=m)|(trag)oe(?=d))")


def joined(text: str) -> str:
    def put(m):
        a = next(g for g in m.groups() if g)
        return a + ("Œ" if m[0][-2:].isupper() else "œ")
    return JOINED.sub(put, text)


@functools.cache
def places() -> dict:
    return {(r := json.loads(l))["id"]: r for l in open(PLACES, encoding="utf-8")}


@functools.cache
def opus() -> dict:
    bad = json.dumps(json.load(open(S / "llm-read/t1/audit/miskeyed.json", encoding="utf-8")))
    return {r["id"]: r["text"] for l in open(S / "llm-read/t1/read.jsonl", encoding="utf-8") if (r := json.loads(l))["id"] not in bad}


@functools.cache
def build() -> dict:
    """The line build's records for the pages read_places has read, by page."""
    want, out = {int(i[4:8]) for i in places()}, collections.defaultdict(list)
    for l in open(S / "cmp-kraken/lines.jsonl", encoding="utf-8"):
        r = json.loads(l)
        if r["tome"] == "t1" and r["page"] in want:
            out[r["page"]].append(r)
    return out


@functools.cache
def status() -> dict:
    return {r["id"]: r for l in open(S / "line-status-t1.jsonl", encoding="utf-8")
            if int((r := json.loads(l))["id"][4:8]) in build()}


@functools.cache
def texts(page: int) -> dict:
    """Our line in the print's form, for every line of the page; note numbers counted over the page."""
    recs = {r["id"]: r for r in build()[page]}
    ents = [{"id": i, "tome": "t1", "page": page, "col": i[9], "line": recs[i]["line"], "base": QC.print_form(s["ours"], recs[i])}
            for i, s in status().items() if int(i[4:8]) == page and i in recs]
    LR.number_notes(ents)
    return {e["id"]: e["base"] for e in ents}


def _line(pts: list[tuple[float, float]]) -> tuple[float, float]:
    """(slope, x at y 0) of the straight edge most lines stop at: indents and short last lines fall off it."""
    best = (0, 0., float(np.median([x for x, _ in pts])))
    for i, (x0, y0) in enumerate(pts):
        for x1, y1 in pts[i + 1:]:
            if abs(y1 - y0) > 200 and abs(m := (x1 - x0) / (y1 - y0)) < .04:
                n = sum(abs(x - x0 - m * (y - y0)) < 4 for x, y in pts)
                best = max(best, (n, m, x0 - m * y0))
    return best[1], best[2]


def _gap(ink, x: int, reach: tuple[int, int]) -> int:
    """The emptiest column of the strip near x, the nearest of equals: no letter or number is cut in two."""
    X = np.arange(max(0, x + reach[0]), min(len(ink), x + reach[1] + 1))
    return int(min(X, key=lambda v: (round(float(ink[v]), 1), abs(int(v) - x)))) if len(X) else x


@functools.cache
def edges(page: int) -> dict:
    """{(column, 'l' or 'r'): (slope, x at y 0)}: where the type of each column begins and ends.  The
    pages lean, so the edges do."""
    out = {}
    for side in "LR":
        ls = [r for r in build()[page] if r["col"] == side and r["id"] in places() and len(places()[r["id"]]["x"]) > 15]
        for end, pick in (("l", lambda p: p["x"][0][0] - 6), ("r", lambda p: p["x"][-1][1] + 6)):
            out[side, end] = _line([(pick(places()[r["id"]]), r["lbox"][3]) for r in ls])
    return out


def same_letters(a: str, b: str) -> bool:
    return "".join(a.split()) == "".join(b.split())


def column(page: int, side: str, given: dict | None = None) -> tuple[list[dict], list[str]]:
    """(lines for type_fit, ids of lines whose text does not stand on them).  `given`: {id: text} to lay
    instead of line-status's (a review page's own rows)."""
    from PIL import Image
    pdf = next(p for p in QC.SCAN.glob("*.pdf") if re.search(r"\]-1-", p.name))
    im = Image.open(LR.page_image(pdf, page, S / "john-q/pages")).convert("L")
    g, ed = tf.SCALE, edges(page)
    at = lambda e, y: ed[e][0] * y + ed[e][1]
    y = np.arange(im.height)
    # to the outside 30 pixels past the type; to the inside as far as the other column's type, so that a
    # number in the gutter is whole
    lo = at(("L", "l"), y) - 30 if side == "L" else at(("L", "r"), y) + 5
    hi = at(("R", "l"), y) - 5 if side == "L" else at(("R", "r"), y) + 30
    x0, x1 = max(0, int(lo.min())), min(im.width, int(hi.max()) + 1)
    page_ink = np.asarray(im, np.uint8).copy()
    X = np.arange(im.width)[None]
    page_ink[(X < lo[:, None]) | (X > hi[:, None])] = 255
    im = Image.fromarray(page_ink)
    gray = np.asarray(im.crop((x0, 0, x1, im.height)).resize((round((x1 - x0) * g), round(im.height * g)), Image.LANCZOS), np.float32)
    ours, rows, off = {**texts(page), **(given or {})}, [], []
    recs = [r for r in build()[page] if r["col"] == side and r["id"] in places()]
    for r in sorted(recs, key=lambda r: r["line"]):
        i, p = r["id"], places()[r["id"]]
        text = joined(ours.get(i, "").strip())
        if not text or len("".join(p["text"].split())) < 2:
            off.append(i)
            continue
        a, b = "".join(tf.nfc(p["text"]).split()).lower(), "".join(text.split()).lower()
        if tf.difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() < .6:
            off.append(i)
            continue
        use = (status().get(i, {}).get("status") == "same" and same_letters(text, p["text"])
               and same_letters(text, opus().get(i, "")))
        rows.append({"id": i, "box": (r["lbox"][1] * g, r["lbox"][3] * g), "read": p["text"],
                     "gx": [((a + b) / 2 - x0) * g for a, b in p["x"]], "text": text, "use": use})
    lines = tf.cut_lines(gray, rows, f"{page:04d}-{side}")
    for l in lines:            # past these the ink is not this column's: a number in the gutter, a speck
        foot = float(np.median(l["base"])) / g
        ink = l["P"][tf.EDGE + 6:tf.EDGE + tf.UP + 20].sum(0)
        l["edge"] = tuple(_gap(ink, round((at((side, e), foot) - x0) * g) + tf.PAD + d, reach) for e, d, reach in
                          (("l", -10, (-12, 8)), ("r", 10, (-8, 12))))
    for l in lines:
        l["it"], l["sc"] = tf.italics(l), tf.small_caps(l)
        tf.set_text(l, l["text"])
    heavy = {l["id"]: float(l["P"][tf.EDGE + 10:tf.EDGE + tf.UP + 4].sum()) / max(1, len("".join(l["ch"]))) for l in lines}
    mid = np.median(list(heavy.values())) if heavy else 1
    for l in lines:
        small = [w for n, w in enumerate(l["text"].split()) if n not in l["sc"]]
        l["same"] = l["use"] and not CAPITALS.search(" ".join(small))      # the readers agree, whatever its weight
        l["use"] = l["same"] and heavy[l["id"]] < 1.2 * mid
    return lines, off
