"""Check a text against the ink: kraken scores every letter of a given transcription.

    kraken-python docs/jst/review/align_check.py MODEL --lines align-lines.jsonl.gz --out DIR
        [--tomes t2] [--pages 200] [--device cuda:0] [--plant N --plant-every K] [--quiet]

For each body line kraken read (read-ft2, same box as the read), the line's VN words
(cmp-kraken/lines.jsonl; both packed into align-lines.jsonl.gz by align_lines.py;
markdown stars dropped; ae/oe written æ/œ where kraken's word
has the ligature, VN's normalised spelling not being under test) are force-aligned to
the network's output (kraken.tasks.align: CTC trellis and backtrack). Each letter gets
the probability the network gave it at the frame where the alignment emits it, and its
x span on the page. A word's score is its lowest letter. A low word is one the ink
does not support: a VN error, a misprint VN copied, or ink kraken cannot read.

--plant N changes one letter in N random words (seeded) and aligns those lines again,
to measure how many one-letter errors the score catches; the report gives the rate.
Writes DIR/<tome>.jsonl, one line per printed line with its words' scores and x spans
and "read", kraken's own reading of the box (for re-boxed lines, a fresh reading),
a page at a time (a stopped run resumes), and DIR/planted.jsonl.
"""
import argparse, json, random, re, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).parent
# in the repo; on Kaggle the script runs from /tmp, and every path comes from arguments
VN = HERE.parents[2] / "sources/john-of-st-thomas-vetera-novis" if len(HERE.parents) > 2 else HERE
W = VN / "scan/work"
PAD_Y, PAD_X = 6, 10


def page_png(tome, page, td, pdf_dir):
    pdf = next(p for p in Path(pdf_dir).glob("*.pdf") if re.search(rf"\]-{tome[1]}-", p.name))
    subprocess.run(["pdfimages", "-f", str(page), "-l", str(page), "-png", str(pdf), f"{td}/i"], check=True)
    return sorted(Path(td).glob("i-*.png"), key=lambda p: p.stat().st_size)[-1]


SUP = "⁰¹²³⁴⁵⁶⁷⁸⁹"


def spell(vn, kr):
    # VN's † marks where the print has a superscript note number: take kraken's mark
    # (a mark, not a letter under test), or nothing
    w = vn.replace("*", "").replace("†", "".join(c for c in kr if c in SUP))
    # kr: the line's kraken text. Write VN's ae/oe as the ligature only where kraken
    # has this very word with it (VN's normalised spelling is not under test)
    lig = w.replace("ae", "æ").replace("Ae", "Æ").replace("AE", "Æ").replace("oe", "œ")
    core = lambda x: re.sub(r"\W", "", x)
    if lig != w and core(lig) in {core(k) for k in kr.split()}:
        return lig
    return w


def plant(word, rng):
    idx = [i for i, c in enumerate(word) if c.isalpha() and c.islower()]
    if not idx:
        return None
    i = rng.choice(idx)
    swap = {"e": "c", "c": "e", "n": "u", "u": "n", "i": "l", "t": "f", "s": "f", "a": "o", "o": "a", "m": "n", "r": "t"}
    new = swap.get(word[i], "e" if word[i] != "e" else "a")
    return word[:i] + new + word[i + 1:]


def score_lines(net, cfg, im, items, preds=None):
    """items: [(id, box, text)] -> per line, [(char, prob, x0, x1)]; kraken's own
    reading of each box is appended to preds, if given."""
    from kraken.containers import Segmentation, BBoxLine
    from kraken.tasks.align import get_trellis, backtrack
    out = []
    for i, b, t in items:
        # one line per call: across a batch, net.outputs can lag a line behind the
        # record it yields (seen on t2 p. 200 L-01, which got L-00's output)
        seg = Segmentation(type="bbox", imagename="page", text_direction="horizontal-lr", script_detection=False,
                           lines=[BBoxLine(id=i, bbox=b, text=t)])
        rec = next(iter(net.predict(im=im, segmentation=seg)))
        if preds is not None:
            preds.append(rec.prediction)
        keep = [c for c in t if len(net.codec.encode(c))]
        labels = net.codec.encode("".join(keep)).long()
        # kraken 7 hands a bbox record the decoded string as "logits"; the softmax
        # output of the line just run sits on net.outputs (batch size 1: this line).
        out0 = net.outputs[0].float().cpu()   # the trellis is built on the CPU (on CUDA: device mismatch)
        em = out0.clamp_min(1e-12).log().T
        g = out0.argmax(0).tolist()
        greedy = "".join(net.codec.decode([(c, 0, 0, 1.0)])[0][0] for k, c in enumerate(g) if c and (k == 0 or g[k - 1] != c))
        if greedy.replace(" ", "") != rec.prediction.replace(" ", ""):
            print("  output does not match the line's reading:", i, repr(greedy), repr(rec.prediction), flush=True)
            out.append(None); continue
        if em.shape[0] < 2 * len(labels) or not len(labels):
            out.append(None); continue
        path = backtrack(get_trellis(em, labels), em, labels)
        first = {}
        for p in path:
            first.setdefault(p.token_index, p)
        wid = rec.image.width
        chars, k = [], 0
        for c in t:
            if k < len(keep) and c == keep[k] and k in first:
                p = first[k]
                chars.append((c, round(p.score, 4), b[0] + net._scale_val(p.time_index, 0, wid),
                              b[0] + net._scale_val(p.time_index + 1, 0, wid)))
                k += 1
            else:
                chars.append((c, None, None, None))
        out.append(chars)
    return out


def words_of(chars, words):
    res, pos = [], 0
    for w in words:
        cs = chars[pos:pos + len(w)]; pos += len(w) + 1
        ps = [c[1] for c in cs if c[1] is not None]
        xs = [c[2] for c in cs if c[2] is not None] + [c[3] for c in cs if c[3] is not None]
        res.append({"w": w, "score": min(ps) if ps else None,
                    "x": [min(xs), max(xs)] if xs else None,
                    "weak": "".join(c[0] for c in cs if c[1] is not None and c[1] < 0.5)})
    return res


def main():
    import gzip
    from PIL import Image
    from kraken.configs import RecognitionInferenceConfig
    from kraken.tasks import RecognitionTaskModel
    ap = argparse.ArgumentParser()
    ap.add_argument("model"); ap.add_argument("--lines", required=True, help="align-lines.jsonl.gz (make_lines.py)")
    ap.add_argument("--pdf-dir", default=str(VN / "scan")); ap.add_argument("--out", required=True)
    ap.add_argument("--tomes", nargs="+", default=["t1", "t2", "t3"]); ap.add_argument("--pages")
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--plant", type=int, default=0, help="one-letter errors planted per checked page")
    ap.add_argument("--plant-every", type=int, default=1, help="plant on every Nth page")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    lo, hi = (int(x) for x in (a.pages.split("-") * 2)[:2]) if a.pages else (0, 10 ** 6)
    net = RecognitionTaskModel.load_model(a.model).net
    if a.device == "cpu":
        acc, dev = "cpu", 1          # lightning wants a core count here, not "cpu"
    else:
        from kraken.ketos.util import to_ptl_device   # as read_kraken.py, which ran on CUDA
        acc, dev = to_ptl_device(a.device)
    cfg = RecognitionInferenceConfig(accelerator=acc, device=dev, batch_size=1, num_threads=2,
                                     return_logits=True, return_line_image=True)
    net.prepare_for_inference(cfg)
    pg = lambda i: int(i.split("-")[1][1:])
    by_page = {}
    opener = gzip.open if a.lines.endswith(".gz") else open   # Kaggle unpacks a .gz on upload
    for r in map(json.loads, opener(a.lines, "rt")):
        t = r["id"].split("-")[0]
        if t in a.tomes and lo <= pg(r["id"]) <= hi:
            by_page.setdefault((t, pg(r["id"])), []).append(r)
    if not by_page:
        raise SystemExit("no lines in range: examined nothing")
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    done = set()
    for t in a.tomes:
        f = out / f"{t}.jsonl"
        if f.exists():
            done |= {(t, pg(json.loads(l)["id"])) for l in open(f) if l.strip()}
    rng = random.Random(7)
    caught = planted = n_pages = n_words = n_low = 0
    for k, (t, page) in enumerate(sorted(by_page)):
        if (t, page) in done:
            continue
        rows = sorted(by_page[(t, page)], key=lambda r: r["id"])
        with tempfile.TemporaryDirectory() as td:
            im = Image.open(page_png(t, page, td, a.pdf_dir)); im.load()
        items, words = [], {}
        for r in rows:
            ws = [spell(w, r["text"]) for w in r["vn"]]
            words[r["id"]] = ws
            items.append((r["id"], r["lbox"], " ".join(ws)))
        preds = []
        scored = score_lines(net, cfg, im, items, preds)
        lines = [{"id": i, "lbox": b, "kraken": r["text"], "read": pr, "words": words_of(chars, words[i]) if chars else None}
                 for (i, b, _), r, chars, pr in zip(items, rows, scored, preds)]
        if a.plant and k % a.plant_every == 0:
            pool = [(n, j) for n, (i, _, _) in enumerate(items) for j, w in enumerate(words[i]) if plant(w, rng)]
            pick = rng.sample(pool, min(a.plant, len(pool)))   # a page of few words may have fewer than --plant
            p_items, marks = [], []
            for n, j in pick:
                i, b, _ = items[n]
                ws = list(words[i]); ws[j] = plant(ws[j], rng)
                p_items.append((i, b, " ".join(ws))); marks.append((i, j, ws))
            with open(out / "planted.jsonl", "a") as fh:
                for (i, j, ws), chars in zip(marks, score_lines(net, cfg, im, p_items)):
                    if not chars:
                        continue
                    w = words_of(chars, ws)[j]
                    hit = w["score"] is not None and w["score"] < 0.5
                    planted += 1; caught += hit
                    fh.write(json.dumps({"id": i, "planted": ws[j], "score": w["score"], "caught": hit}, ensure_ascii=False) + "\n")
        with open(out / f"{t}.jsonl", "a") as fh:
            fh.write("".join(json.dumps(l, ensure_ascii=False) + "\n" for l in lines))
        low = [(l["id"], w["w"], w["score"]) for l in lines if l["words"] for w in l["words"]
               if w["score"] is not None and w["score"] < 0.5]
        n_pages += 1; n_words += sum(len(l["words"]) for l in lines if l["words"]); n_low += len(low)
        if not a.quiet:
            print(f"{t} p{page}: {len(lines)} lines, {len(low)} below 0.5", flush=True)
            for x in low:
                print("   ", *x)
        elif n_pages % 50 == 0:
            print(f"{t} p{page}: {n_pages} pages, {n_words} words, {n_low} below 0.5, planted {caught}/{planted}", flush=True)
    print(f"done: {n_pages} pages, {n_words} words, {n_low} below 0.5; planted one-letter errors caught {caught}/{planted}", flush=True)


if __name__ == "__main__":
    main()
