# Review brief: page_heads keeps the top line of pages with no running head (static read)

FINDINGS ONLY. Do not edit any tracked file. Do not run any script and do not open any data file: everything you need is quoted below. Reply with your findings.

## Context
`docs/jst/compare/compare_vn_ocr.py` builds the printed lines of a scanned three-tome Latin book from Tesseract hOCR. `page_heads(cols, h, w)` splits a page's leading capital lines (top fifth of the page) into the running head (dropped: the repeated title plus page number at the top of every page) and section headings below it (kept as heading lines, ids `<first body id>+hN`). Before this change, on pages with NO running head (title and opening pages), the first capital line was taken for a running head and dropped. The change: a page has no running head when, among lines starting within one median line height of the page's top line, (1) no word is a page number (digits only, with punctuation), and (2) the capital words' median box height is at least 0.019 of the page width. Then every leading capital line is a heading.

Measured by the implementer over 2,385 pages with a capital top line: of 168 pages with no page number read, running heads measured at most 17.7 per mille (t2 pp. 104, 351), openings at least 20.9 (t3 p. 15). 45 pages marked as openings, all checked on the image; one missed (t1 p. 17: Tesseract read part of the title as "7").

Result on the real data: all 224,953 old line ids kept; 224,952 identical; one changed (t3 p. 2 L 00+h0 text "IOANNIS" -> "IOANNIS A SANCTO THOMA O. P.", its other half now joined); 44 new ids, all `+h0`, kind heading. New lines (id, text):
```
t1-p0006-L-00+h0 INTRODUCTORY REMARKS
t1-p0016-L-00+h0 IOANNIS A SANCTO THOMA O. P.
t1-p0021-L-00+h0 EDITORIS P RÆFATIO
t1-p0041-L-00+h0 TABULA SYNOIPTICA TOTIUS LOGICÆ
t1-p0043-L-00+h0 PRÆFATI
t1-p0049-L-00+h0 PRIMA PARS
t1-p0127-L-00+h0 SEQU UNTUR
t1-p0247-L-00+h0 APP ENDIX
t1-p0290-L-00+h0 CURSU
t1-p0292-L-00+h0 SECUNDA IPARS
t1-p0293-L-00+h0 PROŒ MIU M
t1-p0419-L-00+h0 EXPLICATIO TEXTUS
t1-p0516-L-00+h0 LIBER PRÆDIOCAMENTORUM
t1-p0685-L-00+h0 SUPER LIBROS
t1-p0793-L-00+h0 IN LIBROS POSTERIORUM
t2-p0002-L-00+h0 IOANNIS A SANCTO THOMA O. P.
t2-p0003-L-00+h0 IOANNIS A SANCTO THOMA O. P.
t2-p0005-L-00+h0 EDITORIS IN SECUND
t2-p0017-L-00+h0 TAB ULÆ SYNOPTICÆ
t2-p0021-L-00+h0 PRIMA PARS
t2-p0023-L-00+h0 PROŒEMIUM.
t2-p0054-L-00+h0 CIRCA LIBRUM PRINMUM PHYSICORUM
t2-p0185-L-00+h0 CIRCA
t2-p0308-L-00+h0 CIRCA LIBRUM TERTIUM
t2-p0347-L-00+h0 CIRCA LIBRUM QUARTUM
t2-p0406-L-00+h0 CIRCA LIBRUM QUINTUM
t2-p0430-L-00+h0 CIRCA LIBRLUM SEXTUM
t2-p0463-L-00+h0 CIRCA LIBRUNM SEPTIMUM
t2-p0476-L-00+h0 CIRCA LIBRUIM OCTAVUM
t2-p0552-L-00+h0 SECUNDA PARS
t2-p0554-L-00+h0 TERTIA PARS
t2-p0560-L-00+h0 TABULÆ SYNOPTICÆ
t2-p0561-L-00+h0 CIRCA LIBRUM PRIMUM
t2-p0822-L-00+h0 CIRCA LIBRUNM SECUNDUM
t2-p0870-L-00+h0 TRACTATUS IDE METEORIS
t3-p0003-L-00+h0 IOANNIS A SANCTO THIC IOMA O. P.
t3-p0015-L-00+h0 TABULA SYNOPTICA
t3-p0017-L-00+h0 QUARTA PARS
t3-p0019-L-00+h0 PROŒEMIUM.
t3-p0022-L-00+h0 IN TRES LIBROS DE ANIMA
t3-p0288-L-00+h0 T RAC TATUS
t3-p0445-R-00+h0 I.
t3-p0487-L-00+h0 IVIV.
t3-p0514-R-00+h0 V.
```
Known and out of scope: doubled letters where a title crosses the gutter (IVIV., APP ENDIX) come from the existing seam-join code, not this change.

## The diff
```
diff --git a/docs/jst/compare/compare_vn_ocr.py b/docs/jst/compare/compare_vn_ocr.py
index e053da8fdb..cb5970e10b 100644
--- a/docs/jst/compare/compare_vn_ocr.py
+++ b/docs/jst/compare/compare_vn_ocr.py
@@ -186,28 +186,40 @@ def with_extra(body_ids, extra):
     return out
 
 
-def page_heads(cols, h):
+def page_heads(cols, h, w):
     """A page's leading capital lines in the top fifth (is_head), split into the running head
     and the headings printed below it.  The running head is what starts within one line
     height (the page's median) of the page's top line, both columns taken together.
     Measured 12-11 over the three tomes' 5,200 such lines (Tesseract's boxes): running heads
     start at most 0.67 line heights below the page's top line, headings 1.75 or more (one
-    title page, t3 pdf p. 2, at 1.0).  A page with no running head (an opening page,
-    t1 pdf p. 247 "APPENDIX") loses its top line as before.  Returns ({side: [(k, line)]}
-    the headings, k counting the leading capital lines as read_kraken.py's -hNN does;
-    {side: body lines}; the number of running-head lines; the line height)."""
+    title page, t3 pdf p. 2, at 1.0).
+    A page with no running head (an opening or title page: t1 pdf pp. 6, 16, 247, 290) keeps
+    its top line too: the top line (any line starting within one line height of the top) holds
+    no page number (a word of digits) and its capitals are large: the median height of its
+    capital words (Tesseract's boxes; no J or Q) 19 per mille of the page's width or more.
+    Measured 12-11 over the three tomes' 2,385 pages with leading capitals at the top: of the
+    168 with no page number read, running heads (page number lost or misread: t3 pdf p. 473,
+    t2 pdf p. 691, the front matter's roman numbers) measure 17.7 per mille at most, opening
+    pages 20.9 or more (45 pages, each checked on the page image).  Missed, so losing the top
+    line as before: t1 pdf p. 17, whose title Tesseract cut with a "7".  Returns
+    ({side: [(k, line)]} the headings, k counting the leading capital lines as read_kraken.py's
+    -hNN does; {side: body lines}; the number of running-head lines; the line height)."""
     every = [ln for side in cols for ln in cols[side]]
     if not every:
         return {s: [] for s in cols}, {s: list(cols[s]) for s in cols}, 0, 0
     top = min(ln["bbox"][1] for ln in every)
     hs = sorted(ln["bbox"][3] - ln["bbox"][1] for ln in every)
     lh = hs[len(hs) // 2]
+    words = [wd for ln in every if ln["bbox"][1] < top + lh for wd in ln["words"]]
+    caps = sorted(b[3] - b[1] for t, b in words if re.fullmatch(r"[A-IK-PR-Z]+\.?", t))
+    opening = (caps and caps[(len(caps) - 1) // 2] + caps[len(caps) // 2] >= 2 * 0.019 * w
+               and not any(re.fullmatch(r"\W*\d+\W*", t) for t, _ in words))
     heads, bodies, running = {}, {}, 0
     for side, lines in cols.items():
         body, k, heads[side] = list(lines), 0, []
         while body and is_head(body[0]) and body[0]["bbox"][1] < 0.2 * h:
             ln = body.pop(0)
-            if ln["bbox"][1] >= top + lh:
+            if opening or ln["bbox"][1] >= top + lh:
                 heads[side].append((k, ln))
             else:
                 running += 1
@@ -290,7 +302,7 @@ def ocr_tokens(ocr_dir: Path, tome: str, kraken: dict = None, extra: dict = None
         p, h, gx = rec["page"], rec["h"], rec["gutter"]
         page_info = {"page": p, "lines": 0, "note_lines": 0, "head_lines": 0, "heading_lines": 0}
         cols = {side: parse_hocr(d / f"p{p:04d}-{side}.hocr") for side in ("L", "R")}
-        heads, bodies, page_info["head_lines"], lh = page_heads(cols, h)
+        heads, bodies, page_info["head_lines"], lh = page_heads(cols, h, rec["w"])
         heads = heading_lines(heads, {s: (extra or {}).get((p, s), []) for s in cols}, gx, lh, kraken,
                               f"{tome}-p{p:04d}")
         for side in ("L", "R"):
@@ -596,11 +608,12 @@ def selftest():
     # every page: h 1200, gutter 500, a running head across both columns at the top (40)
     RL, RR = ln(40, ("12", 60, 90), ("LOG.", 200, 260), ("I.", 270, 290)), ln(42, ("DE", 20, 60), ("GENERE", 80, 200), ("13", 400, 440))
 
-    def run(L, R, kraken=None, extra=None):
+    def run(L, R, kraken=None, extra=None, head=True):
         with tempfile.TemporaryDirectory() as td:
             d = Path(td) / "t9"; d.mkdir()
             (d / "split.json").write_text(json.dumps([{"page": 1, "h": 1200, "w": 1000, "gutter": 500}]))
-            (d / "p0001-L.hocr").write_text(hocr([RL] + L)); (d / "p0001-R.hocr").write_text(hocr([RR] + R))
+            RH = ([RL], [RR]) if head else ([], [])
+            (d / "p0001-L.hocr").write_text(hocr(RH[0] + L)); (d / "p0001-R.hocr").write_text(hocr(RH[1] + R))
             toks, pages, lines = ocr_tokens(Path(td), "t9", kraken, extra)
         txt = {k: " ".join(w for w, _ in v["ocr"]) for k, v in lines.items()}
         heads = {k: txt[k] for k, v in lines.items() if v.get("kind") == "heading"}
@@ -742,6 +755,30 @@ def selftest():
         t = next(t for t in toks if t.get("joined"))
         assert (t["raw"], t["lk"], t["second"]["lk"]) == ("conditionalibus", P + "L-00+h1", P + "L-00"), t
 
+    def big(y, x0, x1, word, hgt):   # one capital word hgt px high (the page is 1000 px wide)
+        return [x0, y, x1, y + hgt], [(word, (x0, y, x1, y + hgt))]
+
+    @case
+    def f8_opening_page_keeps_its_top_line():
+        # no running head: the page opens with a title in large capitals (40 px, 40 per mille of
+        # the page's width), cut at the gutter, then a heading; the title is +h0, the heading keeps
+        # the id and line number it had when the title was taken for a running head (t1 pdf p. 247)
+        L = [big(40, 380, 500, "APP", 40), ln(120, ("AD", 150, 190), ("SECUNDAM", 210, 420))] + body(200, 5, 20, 480)
+        R = [big(40, 0, 150, "ENDIX", 40)] + body(200, 5, 30, 480)
+        _, page, lines, txt, heads = run(L, R, head=False)
+        assert {k: (lines[k]["line"], t) for k, t in heads.items()} == {
+            P + "L-00+h0": (-0.2, "APPENDIX"), P + "L-00+h1": (-0.1, "AD SECUNDAM")}, heads
+        assert page["head_lines"] == 0 and page["heading_lines"] == 2, page
+
+    @case
+    def f8_running_head_without_its_number_still_goes():
+        # a running head whose page number Tesseract never read (t3 pdf p. 473 "INDEX THOMISTICUS"):
+        # small capitals (15 per mille of the width), so still a running head
+        L = [big(40, 300, 420, "INDEX", 15), ln(120, ("DE", 150, 190), ("FINE", 210, 300))] + body(200, 5, 20, 480)
+        R = [big(40, 20, 200, "THOMISTICUS", 15)] + body(200, 5, 30, 480)
+        _, page, lines, txt, heads = run(L, R, head=False)
+        assert heads == {P + "L-00+h1": "DE FINE"} and page["head_lines"] == 2, (heads, page)
+
     if fails:
         raise SystemExit("selftest failed:\n  " + "\n  ".join(fails))
     print("selftest ok")
```

## Questions
1. Can a page WITH a running head now be classed as having none (e.g. the page number missing or misread as letters, a running head in large type, a page whose top line is a body line in caps), so its running head would be kept as a heading? Or the reverse?
2. Is the width argument passed correctly at every call site? Any division or median over an empty list?
3. Do the new selftest cases actually test the rule (would they fail if the rule were removed or inverted)?
4. Anything that could renumber an existing `+hN` id or change an existing line's number.
Each finding: the line, a concrete input, its effect. Say "no findings" if none.
