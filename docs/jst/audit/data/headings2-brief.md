# Review brief (static read only — do NOT run any script, selftest, or data; do not edit tracked files)

Follow-up review. You reviewed commit deb310d361 (docs/jst/compare/compare_vn_ocr.py keeps section headings under the running head); your findings are in docs/jst/audit/code-review-grok-2026-12-11-headings.md. Commit 3b28734a98 answers them; its message says per finding what was fixed, what was left (5), and what was kept on purpose (7b: a heading's own final hyphen still joins body line 00's first word, because all 11 cases in the data are real words). Read compare_vn_ocr.py whole and the diff below.

Check: does each fix do what the commit says, on your original inputs and on nearby variants? In particular: the new letter-drop rule at the gutter seam (drop one letter only when the two halves' Tesseract boxes touch, gap 0, or kraken read more letters at the seam than Tesseract did) — find inputs where it drops a letter that is not doubled, or keeps one that is; the gutter-number stripping in seam(); the guard that the L heading nearest the gutter takes the R half; the body-hyphen change (a body line's hyphen no longer joins into a heading) — can it now leave a body hyphen joined to nothing where it previously joined a real body word?; the no-body-line column ids (`-00+hN`) — can they collide with a real id; and whether the strengthened selftest asserts fail under the mutations it claims to catch. Findings with file:line, exact input, what happens, what should; "No finding" for what you checked; list what you could not check. Findings only.

## The diff
commit 3b28734a9864626473a4d66795be06ec9d18fa59
Author: John Boyer <johnhboyer@gmail.com>
Date:   Fri Dec 11 14:36:10 2026 -0600

    JST line build: Grok's review of the kept headings settled
    
    docs/jst/audit/code-review-grok-2026-12-11-headings.md, 8 findings, each
    checked in code, a failing selftest case first, then measured on t1-t3.
    1 (heading lost in a column with no body line): fixed; 0 in the data.
    2 (gutter number inside a seam): seam gap measured without it; 0 in data.
    3 (a seam letter dropped without a double): dropped now only when the cut
      halves' boxes touch or kraken read more letters at the seam than
      Tesseract; all 65 real joins keep their result.
    4 (number at the seam; Tesseract-only path): fixed with 2 and 3; 0.
    5 (finder box on one half): left, test documents it; 0 in data.
    6 (first L heading takes the R half): the nearest to the gutter takes it; 0.
    7 a body hyphen no longer joins an R heading (3 in t3: pp. 54, 117, 208,
      each a better VN placement now); a heading's own hyphen into body 00 is
      kept: all 11 in the data are real words ("con-"/"ditionalibus").
    8 the selftest now locks body text, boxes, and the full token order
      (mutation checked: the old asserts missed both).
    Checked: 224,953 ids, none changed in text, box, kind, or line; t1 line
    status byte-identical; ledger identical (held 27, gate 44, all edits
    apply, stale 4).
    Open: multi-letter seam doubles (7 heading lines, e.g. t2 p. 2
    "ACACADEMIA"); the 11 hyphenated "headings" are body lines with a caps
    lead-in.
    
    Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
    Claude-Session: https://claude.ai/code/session_013qEqWcN8sJSUoMss4Epxmt

diff --git a/docs/jst/compare/compare_vn_ocr.py b/docs/jst/compare/compare_vn_ocr.py
index f77605f9df..e053da8fdb 100644
--- a/docs/jst/compare/compare_vn_ocr.py
+++ b/docs/jst/compare/compare_vn_ocr.py
@@ -224,7 +224,8 @@ def heading_lines(heads, extra, gx, lh, kraken, pfx):
     median, lh) apart (measured
     12-11: cut titles 0 to 2.4, two column headings on one row 5.7 or more).  Where the pieces
     touch (a letter cut in two) they join as one word, and kraken's padded boxes read the cut
-    letter twice ("PA" | "ARTEM"): one goes.  A heading the unread-line finder already holds
+    letter twice ("PA" | "ARTEM"): one goes (see the join).  A gutter line number is not part
+    of the seam.  A heading the unread-line finder already holds
     (an extra line over it) stays the finder's line."""
     def rec(side, k, ln):
         off = gx if side == "R" else 0
@@ -238,6 +239,13 @@ def heading_lines(heads, extra, gx, lh, kraken, pfx):
     def over(a, b):
         return min(a[3], b[3]) - max(a[1], b[1]) > 0.5 * min(a[3] - a[1], b[3] - b[1])
 
+    def seam(a, b):
+        """Tesseract's last L word and first R word, a printed line number in the gutter left
+        out, and the gap between them (kraken's word boxes are shared out by letter count)."""
+        ta = strip_gutter_numbers(next(ln for k, ln in heads["L"] if k == a["k"])["words"], "L")[-1]
+        tb = strip_gutter_numbers(next(ln for k, ln in heads["R"] if k == b["k"])["words"], "R")[0]
+        return ta[0], tb[0], tb[1][0] + gx - ta[1][2]
+
     out = {s: [rec(s, k, ln) for k, ln in heads[s]] for s in heads}
     for s in out:
         out[s] = [r for r in out[s] if not any(over(r["box"], x["box"]) for x in extra.get(s, []))]
@@ -245,15 +253,21 @@ def heading_lines(heads, extra, gx, lh, kraken, pfx):
         for b in list(out.get("R", [])):
             if not (a["words"] and b["words"] and over(a["box"], b["box"])):
                 continue
-            # the seam, from Tesseract's word boxes (kraken's are shared out by letter count)
-            la = next(ln for k, ln in heads["L"] if k == a["k"]); lb = next(ln for k, ln in heads["R"] if k == b["k"])
-            gap = lb["words"][0][1][0] + gx - la["words"][-1][1][2]
+            ta, tb, gap = seam(a, b)
             if gap >= 3 * lh:
                 continue
-            wa, wb = list(a["words"]), list(b["words"])
+            # an L heading on this row nearer the gutter is the one cut there
+            if any(c is not a and c["words"] and over(c["box"], b["box"]) and seam(c, b)[2] < gap for c in out["L"]):
+                continue
+            wa, wb = strip_gutter_numbers(a["words"], "L"), strip_gutter_numbers(b["words"], "R")
             if gap <= 0.25 * lh:
                 x, y = wa[-1][0], wb[0][0]
-                if a["kraken"] and b["kraken"] and x[-1:].isalpha() and x[-1:].lower() == y[:1].lower():
+                # one of a letter both halves read goes, where it is really doubled: the gutter
+                # cut ink (the halves' Tesseract boxes touch: t2 pdf p. 308 "PHYSI" | "ICORUM", both
+                # readers read the cut I twice) or kraken, whose boxes run 10 px past the gutter,
+                # read more letters at the seam than Tesseract (t1 pdf p. 247 "PA" for "P,")
+                more = len(fold(x)) > len(fold(ta)) or len(fold(y)) > len(fold(tb))
+                if (gap <= 0 or more) and x[-1:].isalpha() and x[-1:].lower() == y[:1].lower():
                     y = y[1:]
                 wa[-1] = (x + y, [wa[-1][1][0], wa[-1][1][1], wb[0][1][2], wb[0][1][3]]); wb = wb[1:]
             a["words"] = wa + wb
@@ -292,9 +306,13 @@ def ocr_tokens(ocr_dir: Path, tome: str, kraken: dict = None, extra: dict = None
                     page_info["note_lines"] += len(body) - k; body = body[:k]; break
             off = gx if side == "R" else 0
             ids = [f"{tome}-p{p:04d}-{side}-{li:02d}" for li in range(len(body))]
-            hs = [dict(r, id=f"{ids[0]}+h{r['k']}") for r in heads[side]] if ids else []
+            # a column with headings but no body line: they hang off the id its line 00 would have
+            base = ids[0] if ids else f"{tome}-p{p:04d}-{side}-00"
+            hs = [dict(r, id=f"{base}+h{r['k']}") for r in heads[side]]
             page_info["heading_lines"] += len(hs)
-            order = with_extra(ids, (extra or {}).get((p, side), []) + hs)
+            order = with_extra(ids or [base], (extra or {}).get((p, side), []) + hs)
+            if not ids:
+                order = [o for o in order if o[1] is not None]
             for lk, xr, li in order:
                 if xr is not None and xr.get("kind") == "heading":
                     # a heading below the running head (page_heads, heading_lines)
@@ -326,11 +344,16 @@ def ocr_tokens(ocr_dir: Path, tome: str, kraken: dict = None, extra: dict = None
                                  "wbox": [wb[0] + off, wb[1], wb[2] + off, wb[3]],
                                  "eol": wi == len(words) - 1})
         pages[p] = page_info
-    # join words hyphenated at line ends
+    # join words hyphenated at line ends; a body line's word never goes on in a heading (t3 pdf
+    # p. 117: L's last line "ge-", R's first "QUÆSTIO IV.")
+    def heading(t):
+        return lines_out[t["lk"]].get("kind") == "heading"
+
     out, i = [], 0
     while i < len(toks):
         t = toks[i]
-        if t["eol"] and re.search(r"[A-Za-zæœ][-¬]$", t["raw"]) and i + 1 < len(toks):
+        if t["eol"] and re.search(r"[A-Za-zæœ][-¬]$", t["raw"]) and i + 1 < len(toks) \
+                and (heading(t) or not heading(toks[i + 1])):
             nxt = toks[i + 1]
             t = dict(t, raw=t["raw"][:-1] + nxt["raw"], joined=True, first=t["raw"],
                      second={"lk": nxt["lk"], "wbox": nxt["wbox"]})
@@ -570,40 +593,157 @@ def selftest():
         return [min(a for _, a, _ in ws), y, max(b for _, _, b in ws), y + 30], [(w, (a, y, b, y + 30)) for w, a, b in ws]
 
     body = lambda y0, n, x0, x1: [ln(y0 + 40 * i, (f"verbum{i}", x0, x1 - 100), ("et", x1 - 80, x1)) for i in range(n)]
-    # one page, h 1200, gutter 500.  The running head (both columns, top 40); a title printed
-    # across the gutter and cut there (L ends at the gutter, R starts at it; kraken's padded
-    # boxes read the cut letter twice: "PA" | "ARTEM"); a heading centred in each column on one
-    # row (not one line: far apart); in R a second heading the unread-line finder already
-    # holds as +t1; then the bodies
-    L = [ln(40, ("12", 60, 90), ("LOG.", 200, 260), ("I.", 270, 290)),
-         ln(120, ("AD", 150, 190), ("SECUNDAM", 210, 420), ("P,", 460, 500)),
-         ln(180, ("DE", 150, 190), ("FINE", 210, 300))] + body(260, 5, 20, 480)
-    R = [ln(42, ("DE", 20, 60), ("GENERE", 80, 200), ("13", 400, 440)),
-         ln(120, ("iRTEM", 0, 120), ("SUMMULARUM", 140, 400)),
-         ln(180, ("QUID", 200, 260), ("SIT", 280, 330)),
-         ln(220, ("ADHUC", 30, 150), ("TAMEN", 170, 300), ("quo", 320, 380))] + body(260, 5, 30, 480)
-    with tempfile.TemporaryDirectory() as td:
-        d = Path(td) / "t9"; d.mkdir()
-        (d / "split.json").write_text(json.dumps([{"page": 1, "h": 1200, "w": 1000, "gutter": 500}]))
-        (d / "p0001-L.hocr").write_text(hocr(L)); (d / "p0001-R.hocr").write_text(hocr(R))
-        old_body = [f"t9-p0001-{c}-{i:02d}" for c in "LR" for i in range(5)]
-        extra = {(1, "R"): [{"id": "t9-p0001-R-00+t1", "box": [530, 218, 880, 252], "text": "ADHUC TAMEN quo"}]}
-        kr = {"t9-p0001-L-h01": "AD SECUNDAM PA", "t9-p0001-R-h01": "ARTEM SUMMULARUM"}
-        for kraken, title in ((None, "AD SECUNDAM P,iRTEM SUMMULARUM"), (kr, "AD SECUNDAM PARTEM SUMMULARUM")):
+    # every page: h 1200, gutter 500, a running head across both columns at the top (40)
+    RL, RR = ln(40, ("12", 60, 90), ("LOG.", 200, 260), ("I.", 270, 290)), ln(42, ("DE", 20, 60), ("GENERE", 80, 200), ("13", 400, 440))
+
+    def run(L, R, kraken=None, extra=None):
+        with tempfile.TemporaryDirectory() as td:
+            d = Path(td) / "t9"; d.mkdir()
+            (d / "split.json").write_text(json.dumps([{"page": 1, "h": 1200, "w": 1000, "gutter": 500}]))
+            (d / "p0001-L.hocr").write_text(hocr([RL] + L)); (d / "p0001-R.hocr").write_text(hocr([RR] + R))
             toks, pages, lines = ocr_tokens(Path(td), "t9", kraken, extra)
-            txt = {k: " ".join(w for w, _ in v["ocr"]) for k, v in lines.items()}
-            assert all(k in lines and "kind" not in lines[k] for k in old_body), sorted(lines)
-            heads = {k: (v["kind"], v["line"], txt[k]) for k, v in lines.items() if v.get("kind") == "heading"}
+        txt = {k: " ".join(w for w, _ in v["ocr"]) for k, v in lines.items()}
+        heads = {k: txt[k] for k, v in lines.items() if v.get("kind") == "heading"}
+        return toks, pages[1], lines, txt, heads
+
+    P = "t9-p0001-"
+    fails = []
+
+    def case(f):
+        try:
+            f()
+        except AssertionError as e:
+            fails.append(f"{f.__name__}: {e}")
+        return f
+
+    @case
+    def title():
+        # a title printed across the gutter and cut there (L ends at the gutter, R starts at it;
+        # kraken's padded boxes read the cut letter twice: "PA" | "ARTEM"); a heading centred in
+        # each column on one row (not one line: far apart); in R a second heading the unread-line
+        # finder already holds as +t1; then the bodies
+        L = [ln(120, ("AD", 150, 190), ("SECUNDAM", 210, 420), ("P,", 460, 500)),
+             ln(180, ("DE", 150, 190), ("FINE", 210, 300))] + body(260, 5, 20, 480)
+        R = [ln(120, ("iRTEM", 0, 120), ("SUMMULARUM", 140, 400)),
+             ln(180, ("QUID", 200, 260), ("SIT", 280, 330)),
+             ln(220, ("ADHUC", 30, 150), ("TAMEN", 170, 300), ("quo", 320, 380))] + body(260, 5, 30, 480)
+        extra = {(1, "R"): [{"id": P + "R-00+t1", "box": [530, 218, 880, 252], "text": "ADHUC TAMEN quo"}]}
+        kr = {P + "L-h01": "AD SECUNDAM PA", P + "R-h01": "ARTEM SUMMULARUM"}
+        for kraken, ttl in ((None, "AD SECUNDAM P,iRTEM SUMMULARUM"), (kr, "AD SECUNDAM PARTEM SUMMULARUM")):
+            toks, page, lines, txt, heads = run(L, R, kraken, extra)
+            # the body lines as they were before headings were kept: same text, box, line, no kind (finding 8)
+            for c, x0, off in (("L", 20, 0), ("R", 30, 500)):
+                for i in range(5):
+                    r = lines[f"{P}{c}-{i:02d}"]
+                    got = (txt[r["id"]], r["lbox"], r["line"], r.get("kind"))
+                    assert got == (f"verbum{i} et", [x0 + off, 260 + 40 * i, 480 + off, 290 + 40 * i], i, None), got
             # the running head is dropped; the cut title is one line, in L; each column heading
             # its own; the R heading the finder already holds stays the finder's line
-            assert heads == {"t9-p0001-L-00+h1": ("heading", -0.2, title),
-                             "t9-p0001-L-00+h2": ("heading", -0.1, "DE FINE"),
-                             "t9-p0001-R-00+h2": ("heading", -0.2, "QUID SIT")}, heads
-            assert lines["t9-p0001-R-00+t1"]["kind"] == "unread" and lines["t9-p0001-R-00+t1"]["line"] == -0.1
-            assert lines["t9-p0001-L-00+h1"]["lbox"] == [150, 120, 900, 150], lines["t9-p0001-L-00+h1"]["lbox"]
-            order = [t["lk"] for t in toks]
-            assert order.index("t9-p0001-L-00+h2") < order.index("t9-p0001-L-00") < order.index("t9-p0001-R-00+h2"), order
-            assert pages[1]["head_lines"] == 2 and pages[1]["heading_lines"] == 3, pages[1]
+            assert {k: (lines[k]["line"], t) for k, t in heads.items()} == {
+                P + "L-00+h1": (-0.2, ttl), P + "L-00+h2": (-0.1, "DE FINE"), P + "R-00+h2": (-0.2, "QUID SIT")}, heads
+            assert lines[P + "R-00+t1"]["kind"] == "unread" and lines[P + "R-00+t1"]["line"] == -0.1
+            assert lines[P + "L-00+h1"]["lbox"] == [150, 120, 900, 150], lines[P + "L-00+h1"]["lbox"]
+            # reading order: each column's lines top to bottom, L before R (finding 8)
+            seen = list(dict.fromkeys(t["lk"] for t in toks))
+            assert seen == [P + "L-00+h1", P + "L-00+h2"] + [f"{P}L-{i:02d}" for i in range(5)] + \
+                [P + "R-00+h2", P + "R-00+t1"] + [f"{P}R-{i:02d}" for i in range(5)], seen
+            assert page["head_lines"] == 2 and page["heading_lines"] == 3, page
+
+    @case
+    def f1_heading_on_column_with_no_body_line():
+        # L: a heading and then only a footnote; the heading takes the id line 00 would have
+        L = [ln(120, ("QUAESTIO", 150, 330), ("PRIMA", 350, 450)), ln(800, ("1)", 20, 50), ("nota", 60, 140))]
+        toks, page, lines, txt, heads = run(L, body(160, 5, 30, 480))
+        assert heads == {P + "L-00+h1": "QUAESTIO PRIMA"} and lines[P + "L-00+h1"]["line"] == -0.1, heads
+        assert P + "L-00" not in lines and page["heading_lines"] == 1, (sorted(lines), page)
+
+    @case
+    def f2_gutter_number_between_two_headings():
+        # the line number "10" sits in the gutter after L's heading: the seam is measured from the
+        # text (6.5 line heights apart: two headings), and the number goes
+        L = [ln(120, ("DE", 100, 160), ("ANIMA", 180, 320), ("10", 460, 495))] + body(200, 5, 20, 480)
+        R = [ln(120, ("QUAESTIO", 80, 250))] + body(200, 5, 30, 480)
+        heads = run(L, R)[4]
+        assert heads == {P + "L-00+h1": "DE ANIMA", P + "R-00+h1": "QUAESTIO"}, heads
+
+    @case
+    def f3_seam_letter_kept_when_not_doubled():
+        # halves 5 px apart (touching: one word), both kraken; the A ending L and the A starting R
+        # are two letters: kraken read no more than Tesseract, and the gutter cut no ink
+        L = [ln(120, ("THEO", 200, 300), ("LOGIA", 320, 495))] + body(200, 5, 20, 480)
+        R = [ln(120, ("ARISTOTELIS", 0, 200))] + body(200, 5, 30, 480)
+        heads = run(L, R, {P + "L-h01": "THEO LOGIA", P + "R-h01": "ARISTOTELIS"})[4]
+        assert heads == {P + "L-00+h1": "THEO LOGIAARISTOTELIS"}, heads
+
+    @case
+    def f3_doubled_letter_dropped():
+        # the doubled letter is there: the gutter cut ink (gap 0: Tesseract and kraken both read
+        # the cut I, t2 pdf p. 308), or kraken read a letter more than Tesseract (gap 6: "PHYSIC"
+        # for "PHYSI", as t2 pdf pp. 406, 430)
+        for tl, tr, kl, kr in ((("PHYSI", 400, 500), ("ICORUM", 0, 150), "PHYSI", "ICORUM"),
+                               (("PHYSI", 380, 494), ("CORUM", 0, 120), "PHYSIC", "CORUM")):
+            L = [ln(120, tl)] + body(200, 5, 20, 480)
+            R = [ln(120, tr)] + body(200, 5, 30, 480)
+            heads = run(L, R, {P + "L-h01": kl, P + "R-h01": kr})[4]
+            assert heads == {P + "L-00+h1": "PHYSICORUM"}, heads
+
+    @case
+    def f4_gutter_number_at_the_seam():
+        # kraken's L box takes in the line number: it is not the seam word.  PA ends 40 px before
+        # the gutter (1.3 line heights): no letter is cut, so two words
+        L = [ln(120, ("PA", 400, 460), ("10", 470, 500))] + body(200, 5, 20, 480)
+        R = [ln(120, ("ARTEM", 0, 120), ("SUMMULARUM", 140, 400))] + body(200, 5, 30, 480)
+        heads = run(L, R, {P + "L-h01": "PA 10", P + "R-h01": "ARTEM SUMMULARUM"})[4]
+        assert heads == {P + "L-00+h1": "PA ARTEM SUMMULARUM"}, heads
+
+    @case
+    def f4_tesseract_only_cut_letter():
+        # no kraken: Tesseract read the cut A on both sides (gap 0); one goes
+        L = [ln(120, ("PA", 400, 500))] + body(200, 5, 20, 480)
+        R = [ln(120, ("ARTEM", 0, 120), ("SUMMULARUM", 140, 400))] + body(200, 5, 30, 480)
+        heads = run(L, R)[4]
+        assert heads == {P + "L-00+h1": "PARTEM SUMMULARUM"}, heads
+
+    @case
+    def f5_finder_holds_one_half():
+        # left as it is (never on the three tomes): the R half the finder holds stays its +t1 line,
+        # and the L half stays a heading of its own
+        L = [ln(120, ("AD", 150, 190), ("SECUNDAM", 210, 420), ("PA", 460, 500))] + body(200, 5, 20, 480)
+        R = [ln(120, ("ARTEM", 0, 120), ("SUMMULARUM", 140, 400))] + body(200, 5, 30, 480)
+        extra = {(1, "R"): [{"id": P + "R-00+t1", "box": [500, 120, 900, 150], "text": "ARTEM SUMMULARUM"}]}
+        _, _, lines, txt, heads = run(L, R, {P + "L-h01": "AD SECUNDAM PA", P + "R-h01": "ARTEM SUMMULARUM"}, extra)
+        assert heads == {P + "L-00+h1": "AD SECUNDAM PA"} and txt[P + "R-00+t1"] == "ARTEM SUMMULARUM", (heads, txt)
+
+    @case
+    def f6_nearest_l_heading_takes_the_r_half():
+        # two L headings on R's row: the one at the gutter (5 px) is cut there, not the first (80 px)
+        L = [ln(120, ("INTRO", 300, 420)), ln(122, ("DUCTIO", 430, 495))] + body(200, 5, 20, 480)
+        R = [ln(120, ("NEM", 0, 100))] + body(200, 5, 30, 480)
+        heads = run(L, R)[4]
+        assert heads == {P + "L-00+h1": "INTRO", P + "L-00+h2": "DUCTIONEM"}, heads
+
+    @case
+    def f7_body_hyphen_not_into_a_heading():
+        # L's last body line ends "phi-"; R opens with a heading: the heading's word is its own
+        # (t3 pdf p. 117: L "ge-", R "QUÆSTIO IV.")
+        L = body(160, 4, 20, 480) + [ln(320, ("verbum4", 20, 380), ("phi-", 400, 480))]
+        R = [ln(120, ("LOSOPHIA", 150, 350))] + body(160, 5, 30, 480)
+        toks = run(L, R)[0]
+        got = [(t["raw"], t["lk"]) for t in toks if t["lk"] in (P + "L-04", P + "R-00+h1")]
+        assert got == [("verbum4", P + "L-04"), ("phi-", P + "L-04"), ("LOSOPHIA", P + "R-00+h1")], got
+
+    @case
+    def f7_heading_hyphen_goes_on_in_the_body():
+        # kept: a heading line that ends in a hyphen is a caps lead-in whose word goes on in line 00
+        # (t1 pdf p. 97 R: "QUANTUM AD SECUNDUM. In con-" / "ditionalibus"; all 11 such on the tomes)
+        L = [ln(120, ("QUANTUM", 20, 200), ("In", 220, 260), ("con-", 280, 480)),
+             ln(160, ("ditionalibus", 20, 300), ("sunt", 320, 400))] + body(200, 4, 20, 480)
+        toks = run(L, body(160, 5, 30, 480))[0]
+        t = next(t for t in toks if t.get("joined"))
+        assert (t["raw"], t["lk"], t["second"]["lk"]) == ("conditionalibus", P + "L-00+h1", P + "L-00"), t
+
+    if fails:
+        raise SystemExit("selftest failed:\n  " + "\n  ".join(fails))
     print("selftest ok")
 
 
