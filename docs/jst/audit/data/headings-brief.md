# Review brief (static read only — do NOT run any script, selftest, or data; do not edit tracked files)

Review commit HEAD in /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn: docs/jst/compare/compare_vn_ocr.py now keeps section headings printed under a page's running head. Read compare_vn_ocr.py whole (ocr_tokens, is_head, with_extra, the read_kraken -hNN heading index, the gutter join, the new selftest).

Intended behaviour: a leading caps line is dropped as running head only if its top is within one median line height of the page's top line (both columns). Other leading caps lines are kept as lines with id `<first body id>+hN` and kind "heading", placed before body line 00 via with_extra (line numbers -0.1, -0.2 ...), with kraken's read of that same line. An L and R heading on the same row under 3 line heights apart join into one L line; halves within 0.25 line heights join as one word, dropping one copy of a letter kraken read twice ("PA"|"ARTEM" -> "PARTEM"). If a finder line (+t/+u) already covers a heading, no +h is added. Invariant: no existing body line id, text, box, or kind changes.

Find concrete defects: an input (page lines, boxes, heights) for which a body id would move, a running head is kept, a heading is dropped, the wrong kraken read is attached to a +h line, the gutter join joins two separate headings or wrongly drops/duplicates letters, ids collide (two +hN the same, or +h colliding with +t/+u), ordering of -0.1, -0.2 is wrong relative to the print, or the selftest fails to test what it claims. For each: file:line, exact input, what happens, what should. "No finding" for what you checked; list what you could not check. Findings only.

## The diff
commit deb310d361508bca35092ee2430f8f060d3734d4
Author: John Boyer <johnhboyer@gmail.com>
Date:   Fri Dec 11 13:55:36 2026 -0600

    JST line build: keep section headings printed under the running head
    
    compare_vn_ocr.ocr_tokens dropped every leading caps line in the page's top
    fifth as running head, so the section heading under it went too (six runs
    in t1). Now a caps line is running head only if it starts within one line
    height of the page's top line (both columns). Measured on all three tomes:
    running heads start at most 0.67 line heights down, headings at 1.75 or
    more (one t3 title page at 1.0). Kept lines get ids <first body id>+hN,
    kind heading, placed through with_extra before body line 00, so no body id
    moves; a heading cut at the gutter (L and R on one row, under 3 line
    heights apart) becomes one line in L. Selftest on a made-up hOCR page
    (failed before).
    
    224,536 old ids kept with the same text, box, and kind; 417 new +h (t1
    159, t2 154, t3 104). Runs 20 -> 14 (the six gone); headings 756 -> 875;
    differ 1,813 -> 1,791; no line from same or punct to differ. Ledger held
    29 -> 27 (two of John's rulings now pass the round trip with the heading
    in the window: t1-p0661-R-46, t2-p0064-L-00), row gate 44, stale 4, all
    edits apply. Ledger outputs left uncommitted: they also carry John's
    unfinished p25 taps.
    
    Open: pages with no running head still lose their top line (title pages);
    heading lines get no edge protection in build_ledger; a find_unread rerun
    that boxes a heading as +t would displace its +h id.
    
    Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
    Claude-Session: https://claude.ai/code/session_013qEqWcN8sJSUoMss4Epxmt

diff --git a/docs/jst/compare/compare_vn_ocr.py b/docs/jst/compare/compare_vn_ocr.py
index 5da1f45ccf..f77605f9df 100644
--- a/docs/jst/compare/compare_vn_ocr.py
+++ b/docs/jst/compare/compare_vn_ocr.py
@@ -8,8 +8,8 @@ line, with page, column and line box) and OUT_DIR/pages.json (per page: words
 compared and flags by class).
 
 Both texts are folded before comparing: lower case, accents dropped, ae for æ,
-i for j, u for v, punctuation and pure numbers dropped.  Running heads (top 8% of
-the page) and footnotes (type smaller than the column's body) are left out of the
+i for j, u for v, punctuation and pure numbers dropped.  Running heads (page_heads;
+headings below them stay, as kind "heading" lines `<first body id>+hN`) and footnotes (type smaller than the column's body) are left out of the
 OCR; VN's inline notes ^[...] are left out of VN.  Footnotes are not compared.
 """
 import argparse, collections, difflib, html, json, re, sys, unicodedata
@@ -186,6 +186,84 @@ def with_extra(body_ids, extra):
     return out
 
 
+def page_heads(cols, h):
+    """A page's leading capital lines in the top fifth (is_head), split into the running head
+    and the headings printed below it.  The running head is what starts within one line
+    height (the page's median) of the page's top line, both columns taken together.
+    Measured 12-11 over the three tomes' 5,200 such lines (Tesseract's boxes): running heads
+    start at most 0.67 line heights below the page's top line, headings 1.75 or more (one
+    title page, t3 pdf p. 2, at 1.0).  A page with no running head (an opening page,
+    t1 pdf p. 247 "APPENDIX") loses its top line as before.  Returns ({side: [(k, line)]}
+    the headings, k counting the leading capital lines as read_kraken.py's -hNN does;
+    {side: body lines}; the number of running-head lines; the line height)."""
+    every = [ln for side in cols for ln in cols[side]]
+    if not every:
+        return {s: [] for s in cols}, {s: list(cols[s]) for s in cols}, 0, 0
+    top = min(ln["bbox"][1] for ln in every)
+    hs = sorted(ln["bbox"][3] - ln["bbox"][1] for ln in every)
+    lh = hs[len(hs) // 2]
+    heads, bodies, running = {}, {}, 0
+    for side, lines in cols.items():
+        body, k, heads[side] = list(lines), 0, []
+        while body and is_head(body[0]) and body[0]["bbox"][1] < 0.2 * h:
+            ln = body.pop(0)
+            if ln["bbox"][1] >= top + lh:
+                heads[side].append((k, ln))
+            else:
+                running += 1
+            k += 1
+        bodies[side] = body
+    return heads, bodies, running, lh
+
+
+def heading_lines(heads, extra, gx, lh, kraken, pfx):
+    """The headings as records for with_extra, in the page's frame: {side: [{k, box, words,
+    kind}]}.  Words are kraken's (its -hNN read) where given, else Tesseract's.  A heading
+    printed across both columns, which Tesseract cut at the gutter ("APP" | "ENDIX"), is one
+    line in L: an L and an R heading on one row less than three line heights (the page's
+    median, lh) apart (measured
+    12-11: cut titles 0 to 2.4, two column headings on one row 5.7 or more).  Where the pieces
+    touch (a letter cut in two) they join as one word, and kraken's padded boxes read the cut
+    letter twice ("PA" | "ARTEM"): one goes.  A heading the unread-line finder already holds
+    (an extra line over it) stays the finder's line."""
+    def rec(side, k, ln):
+        off = gx if side == "R" else 0
+        box = [ln["bbox"][0] + off, ln["bbox"][1], ln["bbox"][2] + off, ln["bbox"][3]]
+        kid = f"{pfx}-{side}-h{k:02d}"
+        if kraken is not None and kid in kraken:
+            return {"k": k, "box": box, "kind": "heading", "kraken": True, "words": kraken_words(kraken[kid], box)}
+        return {"k": k, "box": box, "kind": "heading", "kraken": False,
+                "words": [(w, [b[0] + off, b[1], b[2] + off, b[3]]) for w, b in ln["words"]]}
+
+    def over(a, b):
+        return min(a[3], b[3]) - max(a[1], b[1]) > 0.5 * min(a[3] - a[1], b[3] - b[1])
+
+    out = {s: [rec(s, k, ln) for k, ln in heads[s]] for s in heads}
+    for s in out:
+        out[s] = [r for r in out[s] if not any(over(r["box"], x["box"]) for x in extra.get(s, []))]
+    for a in out.get("L", []):
+        for b in list(out.get("R", [])):
+            if not (a["words"] and b["words"] and over(a["box"], b["box"])):
+                continue
+            # the seam, from Tesseract's word boxes (kraken's are shared out by letter count)
+            la = next(ln for k, ln in heads["L"] if k == a["k"]); lb = next(ln for k, ln in heads["R"] if k == b["k"])
+            gap = lb["words"][0][1][0] + gx - la["words"][-1][1][2]
+            if gap >= 3 * lh:
+                continue
+            wa, wb = list(a["words"]), list(b["words"])
+            if gap <= 0.25 * lh:
+                x, y = wa[-1][0], wb[0][0]
+                if a["kraken"] and b["kraken"] and x[-1:].isalpha() and x[-1:].lower() == y[:1].lower():
+                    y = y[1:]
+                wa[-1] = (x + y, [wa[-1][1][0], wa[-1][1][1], wb[0][1][2], wb[0][1][3]]); wb = wb[1:]
+            a["words"] = wa + wb
+            a["box"] = [min(a["box"][0], b["box"][0]), min(a["box"][1], b["box"][1]),
+                        max(a["box"][2], b["box"][2]), max(a["box"][3], b["box"][3])]
+            out["R"].remove(b)
+            break
+    return out
+
+
 def ocr_tokens(ocr_dir: Path, tome: str, kraken: dict = None, extra: dict = None):
     d = ocr_dir / tome
     splits = json.loads((d / "split.json").read_text())
@@ -196,13 +274,13 @@ def ocr_tokens(ocr_dir: Path, tome: str, kraken: dict = None, extra: dict = None
         if rec.get("noimage"):
             continue
         p, h, gx = rec["page"], rec["h"], rec["gutter"]
-        page_info = {"page": p, "lines": 0, "note_lines": 0, "head_lines": 0}
+        page_info = {"page": p, "lines": 0, "note_lines": 0, "head_lines": 0, "heading_lines": 0}
+        cols = {side: parse_hocr(d / f"p{p:04d}-{side}.hocr") for side in ("L", "R")}
+        heads, bodies, page_info["head_lines"], lh = page_heads(cols, h)
+        heads = heading_lines(heads, {s: (extra or {}).get((p, s), []) for s in cols}, gx, lh, kraken,
+                              f"{tome}-p{p:04d}")
         for side in ("L", "R"):
-            lines = parse_hocr(d / f"p{p:04d}-{side}.hocr")
-            body = list(lines)
-            # running head: first line(s) near the top that are mostly capitals and numerals
-            while body and is_head(body[0]) and body[0]["bbox"][1] < 0.2 * h:
-                body.pop(0); page_info["head_lines"] += 1
+            body = bodies[side]
             sizes = sorted(ln["x_size"] for ln in body if ln["x_size"])
             med = sizes[len(sizes) // 2] if sizes else 0
             # footnotes: a block at the foot of the column, in smaller type or numbered "1)"
@@ -214,9 +292,16 @@ def ocr_tokens(ocr_dir: Path, tome: str, kraken: dict = None, extra: dict = None
                     page_info["note_lines"] += len(body) - k; body = body[:k]; break
             off = gx if side == "R" else 0
             ids = [f"{tome}-p{p:04d}-{side}-{li:02d}" for li in range(len(body))]
-            order = with_extra(ids, (extra or {}).get((p, side), []))
+            hs = [dict(r, id=f"{ids[0]}+h{r['k']}") for r in heads[side]] if ids else []
+            page_info["heading_lines"] += len(hs)
+            order = with_extra(ids, (extra or {}).get((p, side), []) + hs)
             for lk, xr, li in order:
-                if xr is not None:
+                if xr is not None and xr.get("kind") == "heading":
+                    # a heading below the running head (page_heads, heading_lines)
+                    words = strip_gutter_numbers([(w, [wb[0] - off, wb[1], wb[2] - off, wb[3]]) for w, wb in xr["words"]], side)
+                    lbox = list(xr["box"])
+                    kind = "heading"
+                elif xr is not None:
                     # a printed line Tesseract never read (find_unread.py, read_unread.py): kraken's
                     # text, its box shared out by letter count, in the column's own frame
                     b = xr["box"]
@@ -417,7 +502,7 @@ def main():
         vn = vn_tokens(Path(a.vn_dir), tome)
         kr = None
         if a.kraken:
-            kr = {r["id"]: r["text"] for r in map(json.loads, open(Path(a.kraken) / f"{tome}.jsonl", encoding="utf-8")) if r["kind"] == "body"}
+            kr = {r["id"]: r["text"] for r in map(json.loads, open(Path(a.kraken) / f"{tome}.jsonl", encoding="utf-8")) if r["kind"] in ("body", "head")}
         ex = collections.defaultdict(list)
         if a.extra:
             for r in map(json.loads, open(a.extra, encoding="utf-8")):
@@ -470,5 +555,60 @@ def main():
     (out / "pages.json").write_text(json.dumps(page_stats, indent=0))
 
 
+def selftest():
+    import tempfile
+
+    def hocr(lines):     # [(bbox, [(word, bbox)])] in the column's frame
+        out = ["<div class='ocr_page'><p class='ocr_par'>"]
+        for (x0, y0, x1, y1), ws in lines:
+            out.append(f"<span class='ocr_line' id='l' title=\"bbox {x0} {y0} {x1} {y1}; x_size 30\">")
+            out += [f"<span class='ocrx_word' id='w' title='bbox {a} {b} {c} {d}; x_wconf 90'>{w}</span>"
+                    for w, (a, b, c, d) in ws]
+        return "".join(out) + "</p></div>"
+
+    def ln(y, *ws):       # a line of words, each (text, x0, x1), 30 px high from y
+        return [min(a for _, a, _ in ws), y, max(b for _, _, b in ws), y + 30], [(w, (a, y, b, y + 30)) for w, a, b in ws]
+
+    body = lambda y0, n, x0, x1: [ln(y0 + 40 * i, (f"verbum{i}", x0, x1 - 100), ("et", x1 - 80, x1)) for i in range(n)]
+    # one page, h 1200, gutter 500.  The running head (both columns, top 40); a title printed
+    # across the gutter and cut there (L ends at the gutter, R starts at it; kraken's padded
+    # boxes read the cut letter twice: "PA" | "ARTEM"); a heading centred in each column on one
+    # row (not one line: far apart); in R a second heading the unread-line finder already
+    # holds as +t1; then the bodies
+    L = [ln(40, ("12", 60, 90), ("LOG.", 200, 260), ("I.", 270, 290)),
+         ln(120, ("AD", 150, 190), ("SECUNDAM", 210, 420), ("P,", 460, 500)),
+         ln(180, ("DE", 150, 190), ("FINE", 210, 300))] + body(260, 5, 20, 480)
+    R = [ln(42, ("DE", 20, 60), ("GENERE", 80, 200), ("13", 400, 440)),
+         ln(120, ("iRTEM", 0, 120), ("SUMMULARUM", 140, 400)),
+         ln(180, ("QUID", 200, 260), ("SIT", 280, 330)),
+         ln(220, ("ADHUC", 30, 150), ("TAMEN", 170, 300), ("quo", 320, 380))] + body(260, 5, 30, 480)
+    with tempfile.TemporaryDirectory() as td:
+        d = Path(td) / "t9"; d.mkdir()
+        (d / "split.json").write_text(json.dumps([{"page": 1, "h": 1200, "w": 1000, "gutter": 500}]))
+        (d / "p0001-L.hocr").write_text(hocr(L)); (d / "p0001-R.hocr").write_text(hocr(R))
+        old_body = [f"t9-p0001-{c}-{i:02d}" for c in "LR" for i in range(5)]
+        extra = {(1, "R"): [{"id": "t9-p0001-R-00+t1", "box": [530, 218, 880, 252], "text": "ADHUC TAMEN quo"}]}
+        kr = {"t9-p0001-L-h01": "AD SECUNDAM PA", "t9-p0001-R-h01": "ARTEM SUMMULARUM"}
+        for kraken, title in ((None, "AD SECUNDAM P,iRTEM SUMMULARUM"), (kr, "AD SECUNDAM PARTEM SUMMULARUM")):
+            toks, pages, lines = ocr_tokens(Path(td), "t9", kraken, extra)
+            txt = {k: " ".join(w for w, _ in v["ocr"]) for k, v in lines.items()}
+            assert all(k in lines and "kind" not in lines[k] for k in old_body), sorted(lines)
+            heads = {k: (v["kind"], v["line"], txt[k]) for k, v in lines.items() if v.get("kind") == "heading"}
+            # the running head is dropped; the cut title is one line, in L; each column heading
+            # its own; the R heading the finder already holds stays the finder's line
+            assert heads == {"t9-p0001-L-00+h1": ("heading", -0.2, title),
+                             "t9-p0001-L-00+h2": ("heading", -0.1, "DE FINE"),
+                             "t9-p0001-R-00+h2": ("heading", -0.2, "QUID SIT")}, heads
+            assert lines["t9-p0001-R-00+t1"]["kind"] == "unread" and lines["t9-p0001-R-00+t1"]["line"] == -0.1
+            assert lines["t9-p0001-L-00+h1"]["lbox"] == [150, 120, 900, 150], lines["t9-p0001-L-00+h1"]["lbox"]
+            order = [t["lk"] for t in toks]
+            assert order.index("t9-p0001-L-00+h2") < order.index("t9-p0001-L-00") < order.index("t9-p0001-R-00+h2"), order
+            assert pages[1]["head_lines"] == 2 and pages[1]["heading_lines"] == 3, pages[1]
+    print("selftest ok")
+
+
 if __name__ == "__main__":
-    main()
+    if sys.argv[1:] == ["--selftest"]:
+        selftest()
+    else:
+        main()
