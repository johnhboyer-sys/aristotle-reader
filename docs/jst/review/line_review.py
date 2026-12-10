"""Whole Latin lines against the ink: VN's transcription over Tesseract's read.

    python3 line_review.py build --lines LINES.jsonl --pdfs SCAN_DIR --out QDIR [--pages t2:200,...] [--agree N --seed S]
    python3 line_review.py serve --queue QDIR/queue.json --rulings RULINGS.json [--port 8820]

Ported from bonitz-text's bonitz_pipeline/line_review.py (the whole-line page
John designed for Bonitz), for John of St. Thomas (John, 2026-12-07):

  1. the ink: the printed line, cut from the Lyceum scan by Tesseract's line box;
  2. the TEXT row: VN's line, in the print's form (æ for ae, a word broken at
     the line's end as the print breaks it); tap any word to retype it;
  3. Tesseract's row under it, word under word, what differs in red; tap a red
     word to put it in the text row, or the row's number (key 1) for the whole line;
  4. pointing at a word of either row lights that word on the ink.

A ruling is the whole line as John leaves it, one key per line, a later
ruling replacing an earlier. Nothing is applied from here.
"""
from __future__ import annotations

import argparse, difflib, fcntl, html, json, os, random, re, statistics, subprocess, sys, tempfile, threading, unicodedata
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

_WRITE = threading.Lock()

# words whose "ae" is two letters in Reiser (aër, Israel ...), never æ
AE_KEEP = re.compile(r"^(a[eë]r|israel|michael|raphael|ismael|ismahel|aethiop)", re.I)


def nfc(s):
    return unicodedata.normalize("NFC", s or "")


def esc(s):
    return html.escape(s, quote=True)


def diplomatic(raw: str, partner: str = "") -> str:
    """VN's word as Reiser prints it: no markdown, æ/Æ for ae/Ae/AE. Reiser is not
    consistent (t1 p. 200 prints *optativae* over *rogativæ*), so where Tesseract
    read a plain "ae" in the same word, VN's "ae" stays."""
    w = raw.replace("*", "")
    core = re.sub(r"^\W+|\W+$", "", w)
    pcore = re.sub(r"[^A-Za-zÆŒæœ]", "", partner)
    if len(pcore) > 1 and pcore.isupper() and not core.isupper():   # Reiser's small capitals
        w = w.upper()
    if AE_KEEP.match(core) or "ae" in partner.lower():
        return w
    return w.replace("AE", "Æ").replace("Ae", "Æ").replace("ae", "æ")


def guillemets(line: str) -> str:
    """Reiser sets a space inside « »."""
    return re.sub(r"(?<=\S)»", " »", re.sub(r"«(?=\S)", "« ", line))


NUM = re.compile(r"^(\d+)\.")


def lead_numbers(lines):
    """A paragraph or reference number that opens a printed line rides, in VN's
    tokens, at the end of the line before (a number has no letters to anchor it).
    Move it down when Tesseract has it at the start of the next line and not at
    the end of this one."""
    at = {(l["tome"], l["page"], l["col"], l["line"]): l for l in lines}
    for l in lines:
        nxt = at.get((l["tome"], l["page"], l["col"], l["line"] + 1))
        if not nxt or not nxt["ocr"] or not l["vn"]:
            continue
        m_next = NUM.match(nxt["ocr"][0][0])
        last_ocr = NUM.match(l["ocr"][-1][0]) if l["ocr"] else None
        raw, box = l["vn"][-1]
        m = NUM.match(raw)
        if box is None and m and m_next and m.group(1) == m_next.group(1) and not (last_ocr and last_ocr.group(1) == m.group(1)):
            nxt["vn"].insert(0, l["vn"].pop())


# ---------- the page ----------

def align(base, alt):
    """`alt` as cells under `base` (as bonitz line_review.align), each cell also
    carrying [b0, b1): the alt words it holds."""
    cells, lead = [], None
    for tag, a0, a1, b0, b1 in difflib.SequenceMatcher(None, base, alt, autojunk=False).get_opcodes():
        if tag == "equal" or (tag == "replace" and a1 - a0 == b1 - b0):
            for k in range(a1 - a0):
                cells.append({"i": a0 + k, "n": 1, "b": [b0 + k, b0 + k + 1],
                              "text": alt[b0 + k], "same": tag == "equal"})
        elif tag == "replace":
            cells.append({"i": a0, "n": a1 - a0, "b": [b0, b1], "text": " ".join(alt[b0:b1]), "same": False})
        elif tag == "delete":
            cells.append({"i": a0, "n": a1 - a0, "b": [b0, b0], "text": "", "same": False})
        elif cells:                       # a word only the reader has joins the cell before
            c = cells[-1]
            c["text"] = (c["text"] + " " + " ".join(alt[b0:b1])).strip()
            c["b"][1] = b1; c["same"] = False
        else:
            lead = (b0, b1)
    if lead and cells:
        c = cells[0]
        c["text"] = " ".join(alt[lead[0]:lead[1]] + ([c["text"]] if c["text"] else []))
        c["b"][0] = lead[0]; c["same"] = False
    return cells


def marked(form: str, base: str) -> str:
    """`form` as HTML, letters that differ from `base` in red, a caret where a
    letter of `base` is missing (as bonitz settle_review._marked)."""
    fc, bc = list(nfc(form)), list(nfc(base))
    fi = [i for i, c in enumerate(fc) if not c.isspace()]
    bi = [c for c in bc if not c.isspace()]
    red, gap = set(), set()
    for tag, a0, a1, b0, b1 in difflib.SequenceMatcher(None, [fc[i] for i in fi], bi, autojunk=False).get_opcodes():
        if tag in ("replace", "delete"):
            red.update(fi[a0:a1])
        elif tag == "insert":
            gap.add(fi[a0] if a0 < len(fi) else len(fc))
    out = []
    for i, c in enumerate(fc + [""]):
        if i in gap:
            out.append('<span class="dif dif-gap">‸</span>')
        if i < len(fc):
            out.append(f'<span class="dif">{html.escape(c)}</span>' if i in red else html.escape(c))
    return "".join(out)


def span_attr(x):
    return f' data-x="{x[0]:.4f},{x[1]:.4f}"' if x else ""


def hl_at(e):
    """A tall crop (tall_crops.py) shows the lines around: the word highlight stays on the card's line."""
    if not e.get("line_y"):
        return ""
    t, b = e["line_y"]
    return f' style="top:{t * 100:.2f}%;bottom:{b * 100:.2f}%"'


def card_html(e, ruling):
    toks, ocr = e["base"].split(), [w for w, _ in e["ocr"]]
    vx, ox = e["vn_x"], [x for _, x in e["ocr"]]
    rows = [f'<tr class="text"><th>{esc(e.get("base_name", "VN"))}</th>' + "".join(
        f'<td class="w" data-i="{i}"{span_attr(vx[i] if i < len(vx) else None)}>{esc(t)}</td>'
        for i, t in enumerate(toks)) + "</tr>"]
    def reading(words, wx, k, name):   # a reader's row, word under word, what differs in red
        tds = []
        for c in align(toks, words):
            xs = [wx[j] for j in range(*c["b"]) if wx[j]]
            x = [min(a for a, _ in xs), max(b for _, b in xs)] if xs else None
            under = " ".join(toks[c["i"]:c["i"] + c["n"]])
            if c["same"]:
                tds.append(f'<td data-i="{c["i"]}" data-n="1"{span_attr(x)}>{esc(c["text"])}</td>')
            else:
                shown = marked(c["text"], under) if c["text"] else '<span class="dif">∅</span>'
                tds.append(f'<td class="alt" colspan="{c["n"]}" data-i="{c["i"]}" data-n="{c["n"]}" '
                           f'data-text="{esc(c["text"])}"{span_attr(x)}>{shown}</td>')
        return (f'<tr data-k="{k}"><th class="take" title="take this whole line (key {k})"><b>{k}</b> {name}</th>'
                + "".join(tds) + "</tr>")
    rows.append(reading(ocr, ox, 1, e.get("alt_name", "tesseract")))
    if e.get("alt2"):   # a second reader's line (John 2026-12-09: "show kraken readings along opus as choices")
        rows.append(reading(e["alt2"], [None] * len(e["alt2"]), 3, e.get("alt2_name", "kraken")))
    if ruling and ruling.get("detail") and ruling["detail"].strip() != e["base"].strip():
        rows.insert(1, '<tr class="saved" data-k="2"><th class="take" title="take the line saved (key 2)">'
                       '<b>2</b> saved</th>' + "".join(
            f'<td class="alt" data-i="{c["i"]}" data-n="{c["n"]}" data-text="{esc(c["text"])}">'
            f'{marked(c["text"], " ".join(toks[c["i"]:c["i"] + c["n"]])) if c["text"] else "∅"}</td>'
            for c in align(toks, ruling["detail"].split())) + "</tr>")
    done = ""
    if ruling and ruling.get("verdict") == "flag":
        done = ('<div class="ruled flagged"><b>⚑ flagged</b> <span class="la"></span> '
                '<button type="button" class="change" onclick="unfold(this)">change</button></div>')
    elif ruling and ruling.get("detail"):
        done = (f'<div class="ruled"><b>✓ ruled</b> <span class="la">{esc(ruling["detail"])}</span> '
                f'<button type="button" class="change" onclick="unfold(this)">change</button></div>')
    w, h = e["crop"]
    img = (f'<div class="inkwrap"><img class="ink" src="crops/{esc(e["id"])}.png" alt="the printed line" '
           f'style="width:{round(w * INK_H / (e.get("line_h") or h))}px">'   # line_h: a crop of several lines
           f'<div class="hl"{hl_at(e)}></div></div>')
    if e.get("above") is not None:   # VN's lines around it, for flags
        rows.insert(0, f'<tr class="text" style="color:#888"><th>above</th><td colspan="{len(toks)}">{esc(e["above"])}</td></tr>')
        rows.insert(2, f'<tr class="text" style="color:#888"><th>below</th><td colspan="{len(toks)}">{esc(e["below"])}</td></tr>')
    if e.get("context"):   # a wider view of the page, for flags: the lines around, the doubted word boxed
        img = (f'<img class="ctx" src="crops/{esc(e["id"])}-ctx.png" alt="the lines around it" '
               f'style="display:block;max-width:100%;margin:6px 0 10px;border:1px solid #ccc">') + img
    return f'''
<div class="card{' done' if done else ''}" id="{esc(e['id'])}" data-sid="{esc(e['id'])}" data-base="{esc(e['base'])}">
  <div class="loc">tome {e['tome'][1:]} · p. {e['page']} · {e['col']} · {f"lines {e['line'] + 1}–{e['line'] + len(e['gap']['lines'])}, the whole passage" if e.get('gap') else f"line {e['line'] + 1}"}{' · agrees' if e.get('agree') else ''}</div>
  {f'<div class="loc la">{esc(e["note"])}</div>' if e.get("note") else ''}
  {img}
  {done}
  <div class="scroll"><table class="rows la">{''.join(rows)}</table></div>
  {PALETTE_HTML}
  <div class="will la"></div>
  <div class="btns">
    <button class="asis" onclick="accept(this,false)">{esc(e.get("accept_label", "Accept VN as is"))}</button>
    <button class="corr" onclick="accept(this,true)" disabled>Accept corrections</button>
    <button class="reset" onclick="reset(this)" disabled>undo corrections</button>
    <button class="flag" onclick="flagLine(this)">flag</button>
  </div>
</div>'''


INK_H = 78   # px a line's crop is drawn at: about the text rows' size

PALETTE = [("æ", "ae"), ("Æ", "AE"), ("œ", "oe"), ("Œ", "OE"), ("à", "a grave"), ("è", "e grave"),
           ("ò", "o grave"), ("ù", "u grave"), ("é", "e acute"), ("ë", "e diaeresis"), ("«", "open quote"),
           ("»", "close quote"), ("—", "dash"), ("-", "hyphen")]
PALETTE_HTML = ('<div class="palette">' + "".join(
    f'<button type="button" class="sort" data-ch="{esc(ch)}" title="{esc(n)}"><span class="la">{esc(ch)}</span>'
    f'<small>{esc(n)}</small></button>' for ch, n in PALETTE) +
    '<button type="button" class="sort" data-ch="back"><span class="la">⌫</span><small>back</small></button>'
    '<button type="button" class="sort ok" data-ch="ok"><span class="la">✓</span><small>done</small></button></div>')

PAGE_CSS = Path(__file__).with_name("page.css").read_text() if Path(__file__).with_name("page.css").exists() else ""
PAGE_JS = Path(__file__).with_name("page.js").read_text() if Path(__file__).with_name("page.js").exists() else ""


def page(entries, rulings, title, next_url=None):
    cards = "".join(card_html(e, rulings.get(e["id"])) for e in entries)
    if next_url:
        cards += (f'<p style="text-align:center;margin:3em 0 4em;font-size:1.3em">'
                  f'<a href="{esc(next_url)}">next page →</a></p>')
    return (f'<!doctype html><html lang="la"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{esc(title)}</title><style>{PAGE_CSS}</style></head><body>'
            f'<header>{esc(title)} · <span id="n"></span> · tap a red word to take it, 1 for row 1 whole, '
            f'any VN word to retype it · Enter accepts, u undoes · point at a word to see it on the ink</header>'
            f'{cards}<script>{PAGE_JS}</script></body></html>')


# ---------- rulings ----------

def record(store: Path, sid: str, text: str, *, base: str, flag: bool = False) -> dict:
    """One line's ruling; a later one replaces an earlier (as bonitz line_review.record).
    A flag is a ruling too: the line is set aside for investigation, its text unruled."""
    text, base = nfc(text).strip(), nfc(base).strip()
    if not text and not flag:
        raise ValueError(f"{sid}: a blank line is not a ruling")
    store.parent.mkdir(parents=True, exist_ok=True)
    with _WRITE, open(store.with_suffix(store.suffix + ".lock"), "a") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        have = json.loads(store.read_text(encoding="utf-8")) if store.exists() else {}
        have[sid] = ({"verdict": "flag", "detail": "", "base": base} if flag else
                     {"verdict": "accept", "detail": text, "as_is": text == base, "base": base})
        tmp = store.with_suffix(store.suffix + ".tmp")
        tmp.write_text(json.dumps(have, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        os.replace(tmp, store)
        return have[sid]


# ---------- building a queue ----------

SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")


def number_notes(entries):
    """VN's note markers (†) as the print's anchors: superscript numbers that
    start again at 1 on each page, left column then right, top to bottom."""
    n, page = 0, None
    for e in sorted(entries, key=lambda e: (e["tome"], e["page"], e["col"], e["line"])):
        if (e["tome"], e["page"]) != page:
            n, page = 0, (e["tome"], e["page"])
        def num(_):
            nonlocal n
            n += 1
            return str(n).translate(SUP)
        e["base"] = re.sub("\u2020", num, e["base"])
        # VN puts the note after a comma or semicolon; Reiser prints it before ("q. 3.⁵,")
        e["base"] = re.sub(r"([,;:])([\u00b9\u00b2\u00b3\u2070\u2074-\u2079]+)", r"\2\1", e["base"])

def page_image(pdf: Path, page: int, cache: Path) -> Path:
    out = cache / f"{pdf.stem[:40]}-p{page:04d}.png"
    if not out.exists():
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(["pdfimages", "-f", str(page), "-l", str(page), "-png", str(pdf), f"{td}/i"], check=True)
            imgs = sorted(Path(td).glob("i-*.png"), key=lambda p: p.stat().st_size)
            if not imgs:
                raise SystemExit(f"{pdf.name} p{page}: no image")
            os.replace(imgs[-1], out)
    return out


class Edges(dict):
    """column_edges' answer; .rows holds each column's line boxes, for ink_box."""


def column_edges(lines):
    """Each column's left and right edge on its page: the median of its line boxes
    (justified lines run edge to edge; a short last line or an indent cannot move it)."""
    xs = {}
    for l in lines:
        xs.setdefault((l["tome"], l["page"], l["col"]), []).append(l["lbox"])
    out = Edges({k: (statistics.median(b[0] for b in v), statistics.median(b[2] for b in v)) for k, v in xs.items()})
    out.rows = xs
    return out


def ink_box(e, cols, W, H, pad_y, margin=30):
    """The ink a card shows: the whole width of its column and a margin past it,
    never Tesseract's line box alone, which can stop mid-word ("su|nt") or start
    in the next column (John, 2026-12-08: "why is the crop on this so tight?").
    A line in capitals (a heading, a dedication) shows the whole text width:
    one centred over both columns is cut at the gutter by Tesseract ("PEDUM EI|US",
    t2 p. 555, John's flag 2026-12-08), unless the other column has a line at the same
    height: then the heading is its own column's ("ARTICULUS PRIMUS." beside body text,
    t2 p. 533; John 2026-12-09: "why is left visible?")."""
    x0, y0, x1, y1 = e["lbox"]
    me = cols.get((e["tome"], e["page"], e["col"]), (x0, x1))
    lo, hi = min(x0, me[0]), max(x1, me[1])
    other = cols.get((e["tome"], e["page"], "R" if e["col"] == "L" else "L"))
    letters = [c for c in e["base"] if c.isalpha()]
    beside = [b for b in getattr(cols, "rows", {}).get((e["tome"], e["page"], "R" if e["col"] == "L" else "L"), [])
              if min(b[3], y1) - max(b[1], y0) > 0.5 * (y1 - y0)]
    if letters and all(c.isupper() for c in letters) and not beside:
        if other:
            lo, hi = min(lo, other[0]), max(hi, other[1])
        return (max(0, int(lo) - margin), max(0, y0 - pad_y), min(W, int(hi) + margin), min(H, y1 + pad_y))
    # the margin stops at the gutter's middle: on a narrow gutter 30 px shows the
    # next column's first word ("risi", t1 p. 832; John 2026-12-08)
    left, right = int(lo) - margin, int(hi) + margin
    # a hard limit, even where Tesseract's own box runs into the other column
    # but never inside a word VN places on the line: a line set past the gutter's
    # middle keeps its last letter ("segregatas.", t2 p. 476)
    vb = [b for _, b in e["vn"] if b]
    if other and e["col"] == "L" and other[0] > me[1]:
        right = min(right, max(int((me[1] + other[0]) / 2) - 1, max((b[2] for b in vb), default=0) + 2))
    if other and e["col"] == "R" and me[0] > other[1]:
        left = max(left, min(int((other[1] + me[0]) / 2) + 2, min((b[0] for b in vb), default=W) - 2))
    return (max(0, left), max(0, y0 - pad_y), min(W, right), min(H, y1 + pad_y))


def build(a):
    from PIL import Image
    lines = [json.loads(l) for l in open(a.lines, encoding="utf-8")]
    if not lines:
        raise SystemExit(f"{a.lines}: no lines")
    pdfs = {f"t{m.group(1)}": p for p in Path(a.pdfs).glob("*.pdf")
            if (m := re.search(r"\]-(\d)-", p.name))}
    if len(pdfs) != 3:
        raise SystemExit(f"{a.pdfs}: expected the three tome PDFs, found {sorted(pdfs)}")
    only = None
    if a.ids:   # these lines only, but note numbers and moves counted over their whole pages
        only = {json.loads(l)["id"] for l in open(a.ids, encoding="utf-8")}
        pages = {(l["tome"], l["page"]) for l in lines if l["id"] in only}
        lines = [l for l in lines if (l["tome"], l["page"]) in pages]
    if a.pages:
        want = {(t, int(p)) for t, p in (x.split(":") for x in a.pages.split(","))}
        lines = [l for l in lines if (l["tome"], l["page"]) in want]
        missing = want - {(l["tome"], l["page"]) for l in lines}
        if missing:
            raise SystemExit(f"pages with no lines in {a.lines}: {sorted(missing)}")
    lead_numbers(lines)
    entries = []
    for l in lines:
        vn = [w for w, _ in l["vn"]]
        if not vn or not l["ocr"]:
            continue
        by_box = {tuple(b): raw for raw, b in l["ocr"]}
        kept = [(d, b) for w, b in l["vn"]
                if (d := diplomatic(w, by_box.get(tuple(b), "") if b else "")).strip()]
        if not kept:
            continue
        base = guillemets(" ".join(w for w, _ in kept))
        entries.append({**l, "base": base, "agree": l["n_diff"] == 0, "_vnbox": [b for _, b in kept]})
    number_notes(entries)
    if only is not None:
        entries = [e for e in entries if e["id"] in only]
        if len(entries) != len(only):
            raise SystemExit(f"--ids: {len(only) - len(entries)} lines not found or empty")
    diff = [e for e in entries if not e["agree"]]
    agree = [e for e in entries if e["agree"]]
    if a.agree is not None:
        agree = random.Random(a.seed).sample(agree, min(a.agree, len(agree)))
    chosen = sorted(diff + agree, key=lambda e: (e["tome"], e["page"], e["col"], e["line"]))
    out = Path(a.out); (out / "crops").mkdir(parents=True, exist_ok=True)
    cache = out / "pages"; cache.mkdir(exist_ok=True)
    pad_y = 6
    cols = column_edges(lines)
    for e in chosen:
        img = Image.open(page_image(pdfs[e["tome"]], e["page"], cache))
        box = ink_box(e, cols, img.width, img.height, pad_y)
        img.crop(box).save(out / "crops" / f"{e['id']}.png")
        w = box[2] - box[0]
        e["crop"], e["crop_box"] = [w, box[3] - box[1]], list(box)   # crop_box: recrop_cards.py and tall_crops.py need it
        frac = lambda b: None if not b else [max(0, (b[0] - box[0]) / w), min(1, (b[2] - box[0]) / w)]
        e["vn_x"] = [frac(b) for b in e.pop("_vnbox")]
        e["ocr"] = [[raw, frac(b)] for raw, b in e["ocr"]]
    q = {"group": a.title, "made_from": str(a.lines), "seed": a.seed, "n_diff": len(diff),
         "n_agree": len(agree), "entries": chosen}
    (out / "queue.json").write_text(json.dumps(q, ensure_ascii=False, indent=0))
    print(f"{len(chosen)} lines ({len(diff)} that differ, {len(agree)} that agree) -> {out / 'queue.json'}")


# ---------- serving ----------

def serve(a):
    qpath, store = Path(a.queue), Path(a.rulings)
    q = json.loads(qpath.read_text(encoding="utf-8"))
    crops = qpath.parent / "crops"
    missing = [e["id"] for e in q["entries"] if not (crops / f"{e['id']}.png").exists()]
    if missing:
        raise SystemExit(f"{len(missing)} lines have no ink: {missing[:5]}")

    class H(BaseHTTPRequestHandler):
        def log_message(self, *x):
            pass

        def _send(self, code, body, ctype):
            self.send_response(code); self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body))); self.send_header("Cache-Control", "no-store")
            self.end_headers(); self.wfile.write(body)

        def do_GET(self):
            path = self.path.split("?")[0]
            if path.startswith("/crops/"):
                f = crops / Path(path).name
                return self._send(200, f.read_bytes(), "image/png") if f.exists() else self._send(404, b"", "text/plain")
            rulings = json.loads(store.read_text(encoding="utf-8")) if store.exists() else {}
            nxt = None
            if a.next_port:    # the next page's server, on the host this page was asked from
                host = (self.headers.get("Host") or "localhost").rsplit(":", 1)[0]
                nxt = f"http://{host}:{a.next_port}/"
            self._send(200, page(q["entries"], rulings, q.get("group", "JST lines"), nxt).encode(), "text/html; charset=utf-8")

        def do_POST(self):
            if self.path.rstrip("/").split("/")[-1] != "rule":
                return self._send(404, b"", "text/plain")
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode())
            if not (body.get("id") and ((body.get("text") or "").strip() or body.get("flag"))):
                return self._send(400, b'{"error":"empty"}', "application/json")
            got = record(store, body["id"], body.get("text") or "", base=body.get("base", ""), flag=bool(body.get("flag")))
            self._send(200, json.dumps(got, ensure_ascii=False).encode(), "application/json")

    ip = subprocess.run(["ipconfig", "getifaddr", "en0"], capture_output=True, text=True).stdout.strip()
    print(f"{len(q['entries'])} lines · http://{ip or 'localhost'}:{a.port}  ->  {store}")
    ThreadingHTTPServer(("0.0.0.0", a.port), H).serve_forever()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--lines", required=True); b.add_argument("--pdfs", required=True); b.add_argument("--out", required=True)
    b.add_argument("--pages"); b.add_argument("--ids", help="JSONL whose ids are the lines to queue; --lines is then the whole corpus"); b.add_argument("--agree", type=int); b.add_argument("--seed", type=int, default=20261207)
    b.add_argument("--title", default="John of St. Thomas · VN against the ink")
    s = sub.add_parser("serve")
    s.add_argument("--queue", required=True); s.add_argument("--rulings", required=True)
    s.add_argument("--port", type=int, default=8820)
    s.add_argument("--next-port", type=int, help="port of the next review page, linked at the page's foot")
    a = ap.parse_args(argv)
    build(a) if a.cmd == "build" else serve(a)


if __name__ == "__main__":
    sys.exit(main())
