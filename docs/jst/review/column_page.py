"""One printed column, line by line: the line's image, and under it our text for that line
(VN with every ledger edit made), so the corrected text can be read against the ink.

    python3 docs/jst/review/column_page.py t2 543 R OUT.html

Run build_ledger.py first (it writes scan/work/ledger-edits.json).  Our text is set to the
printed lines by aligning its words with the print's reading (John's where he ruled,
kraken's elsewhere): a word of ours that matches no printed word goes on the line of the
word before it and is underlined in red.  Words an edit wrote are green; an edit the
ledger holds for review is amber.
"""
import base64, collections, difflib, glob, html, io, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "docs/jst/corrections"))
sys.path.insert(0, str(ROOT / "docs/jst/compare"))
import build_ledger as B  # noqa: E402
from PIL import Image  # noqa: E402

W = ROOT / "sources/john-of-st-thomas-vetera-novis/scan/work"
PAGES = {"t1": "Poinsot[1631-32]-1-ArtisLogicae", "t2": "Poinsot[1632-34]-2-PhilosophiaeNaturalis",
         "t3": "Poinsot[1634-35]-3-PhilosophiaeNaturalis"}


def ruled_text():
    out = {}
    for p in sorted(glob.glob(str(ROOT / "docs/jst/rulings/vn-adj-*.json"))):
        for lid, v in json.load(open(p)).items():
            if v.get("verdict") == "accept" and v.get("detail"):
                out[lid] = v["detail"]
    return out


def corrected(vn, sid, a, b, edits):
    """VN's section text [a, b) with the edits in it made, widened to any edit that crosses
    a or b.  Returns the text and, per character, the edit's state ("" none, "ok", "held")."""
    text = vn.sections[sid]["text"]
    es = sorted((e for e in edits if e["sid"] == sid), key=lambda e: (e["o0"], e["o1"]))
    for e in es:
        if e["o0"] < a < e["o1"]:
            a = e["o0"]
        if e["o0"] < b < e["o1"]:
            b = e["o1"]
    out, tag, i = [], [], a
    for e in es:
        if e["o1"] < a or e["o0"] > b or e["o0"] < i:
            continue
        out.append(text[i:e["o0"]]); tag += [""] * (e["o0"] - i)
        out.append(e["new"]); tag += ["held" if e["review"] else "ok"] * len(e["new"])
        i = e["o1"]
    out.append(text[i:b]); tag += [""] * (b - i)
    return "".join(out), tag


def words(s, tag):
    """Display words of VN's text: notes as †, bold and italic marks dropped."""
    res = []
    keep = [True] * len(s)
    for m in re.finditer(r"\^\[[^\]]*\]", s):
        for k in range(m.start(), m.end()):
            keep[k] = False
        keep[m.start()] = "†"
    s2, tag2 = "", []
    for c, kp, tg in zip(s, keep, tag):
        if kp:
            s2 += "†" if kp == "†" else c; tag2.append(tg)
    s, tag = s2, tag2
    for m in re.finditer(r"\S+", s):
        t = m.group()
        st = {tag[k] for k in range(m.start(), m.end())} - {""}
        state = "held" if "held" in st else "ok" if st else ""
        if t == "†":
            if res:
                res[-1][0] += "†"
            continue
        t = t.replace("*", "")
        if t:
            res.append([t, state])
    return res


def main():
    tome, page, col, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], Path(sys.argv[4])
    by_tome = B.load_lines()
    vn = B.VN(tome)
    lines = B.map_lines(by_tome[tome], vn, collections.Counter())
    cl = sorted([ln for ln in lines if ln["page"] == page and ln["col"] == col], key=lambda l: l["line"])
    if not cl:
        raise SystemExit(f"no lines for {tome} p. {page} {col}")
    toks = sorted({vn.vt2tok[k] for ln in cl for k in ln["toks"]})
    edits = [e for e in json.load(open(W / "ledger-edits.json")) if e["tome"] == tome]
    # VN's stretch for the column, section by section
    spans = collections.OrderedDict()
    for t in toks:
        _, sid, o0, o1 = vn.toks[t]
        a, b = spans.get(sid, (o0, o1))
        spans[sid] = (min(a, o0), max(b, o1))
    ours = []
    for sid, (a, b) in spans.items():
        s, tag = corrected(vn, sid, a, b, edits)
        ours += words(s, tag)
    # the print's words, line by line; a word the print breaks at a line's end is one word
    # here, and remembers where it breaks ("instru-" + "mentis": cut after 6 letters)
    rt = ruled_text()
    pw = []
    for li, ln in enumerate(cl):
        ws = rt[ln["id"]].split() if ln["id"] in rt else list(ln["ocr"])
        for n, w in enumerate(ws):
            if n == 0 and pw and pw[-1][0].endswith("-") and pw[-1][1] == li - 1:
                h, hl, _ = pw[-1]
                pw[-1] = (h[:-1] + w, hl, sum(c.isalpha() for c in h))
            else:
                pw.append((w, li, None))
    k = lambda w: B.key(re.sub(r"[^\w]", "", B.vnconv(w)))
    sm = difflib.SequenceMatcher(None, [k(w) for w, _ in ours], [k(w) for w, _, _ in pw], autojunk=False)
    line_of, matched, cut = [None] * len(ours), [False] * len(ours), [None] * len(ours)
    for blk in sm.get_matching_blocks():
        for d in range(blk.size):
            line_of[blk.a + d] = pw[blk.b + d][1]; matched[blk.a + d] = True; cut[blk.a + d] = pw[blk.b + d][2]
    last = 0
    for i in range(len(ours)):
        if line_of[i] is None:
            line_of[i] = last
        last = line_of[i]
    by_line = collections.defaultdict(list)
    for i, (w, st) in enumerate(ours):
        if cut[i]:
            # our word broken where the print breaks it: the first part on this line, the rest on the next
            n, at = 0, len(w)
            for j, c in enumerate(w):
                n += c.isalpha()
                if n == cut[i]:
                    at = j + 1
                    break
            by_line[line_of[i]].append((w[:at] + "-", st, matched[i]))
            by_line[line_of[i] + 1].insert(0, (w[at:], st, matched[i])) if False else by_line[line_of[i] + 1].append((w[at:], st, matched[i]))
        else:
            by_line[line_of[i]].append((w, st, matched[i]))
    # the images
    img = Image.open(W / f"john-q/pages/{PAGES[tome]}-p{page:04d}.png").convert("L")
    boxes = [json.loads(l) for l in open(W / "cmp-kraken/lines.jsonl", encoding="utf-8")
             if f'"id": "{tome}-p{page:04d}-{col}-' in l]
    lbox = {b["id"]: b["lbox"] for b in boxes}
    xs = [lbox[ln["id"]] for ln in cl if lbox.get(ln["id"])]
    x0, x1 = min(b[0] for b in xs) - 8, max(b[2] for b in xs) + 8
    rows = []
    for li, ln in enumerate(cl):
        b = lbox.get(ln["id"])
        if not b:
            continue
        crop = img.crop((max(x0, 0), max(b[1] - 3, 0), min(x1, img.width), min(b[3] + 3, img.height)))
        buf = io.BytesIO(); crop.save(buf, "JPEG", quality=88)
        src = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
        reading = " ".join(
            f'<span class="{" ".join(c for c in (st, "" if m else "nomatch") if c)}">{html.escape(w)}</span>'
            for w, st, m in by_line.get(li, []))
        rows.append(f'<div class="ln"><div class="no">{ln["line"]}</div><img src="{src}"><p>{reading or "<i>—</i>"}</p></div>')
    out.write_text(f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{tome} pdf p. {page} {col}: our text against the ink</title>
<style>
body{{font-family:Georgia,serif;margin:0 auto;max-width:760px;padding:12px;background:#fbfaf7;color:#222}}
h1{{font-size:17px;font-weight:normal}} .key{{font-size:13px;color:#555}}
.ln{{position:relative;margin:0 0 14px;padding-left:28px}}
.no{{position:absolute;left:0;top:2px;font:12px sans-serif;color:#999}}
img{{display:block;width:100%;height:auto}}
p{{margin:4px 0 0;font-size:19px;line-height:1.35}}
.ok{{background:#d7f0d4}} .held{{background:#ffe2a8}} .nomatch{{text-decoration:underline wavy #c33}}
</style></head><body>
<h1>{tome} pdf p. {page}, {"left" if col == "L" else "right"} column: our text against the ink</h1>
<p class="key"><span class="ok">green</span>: written by a correction ·
<span class="held">amber</span>: a correction held for review ·
<span class="nomatch">red underline</span>: no matching word in the print's reading of the column</p>
{"".join(rows)}
</body></html>""")
    print(f"wrote {out}: {len(rows)} lines, {len(ours)} words of ours, {sum(not m for m in matched)} unmatched")


if __name__ == "__main__":
    main()
