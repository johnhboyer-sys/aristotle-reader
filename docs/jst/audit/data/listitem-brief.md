# Review brief: compare_vn_ocr.py list_item (static read; findings only)

You are reviewing a small change. Do NOT edit any file. Do NOT run the full build or load data files under sources/ (they are 100+ MB). You may run only: `python3 -I docs/jst/compare/compare_vn_ocr.py --selftest` (fast).

## Context
`docs/jst/compare/compare_vn_ocr.py` builds printed lines per page column from OCR line records and drops footnotes at the foot of each column. A second footnote test cuts the column from the first line in the lowest 40% whose first word matches `^[\dIl]{1,2}\)` (`is_note`). On t1 pdf p. 681 that cut real body text: an enumerated list in the body ("4) Con-", "5) Omnia contraria ...", "2) Habere ...", "3) Habere ..."), 31 lines. The fix adds `list_item(ln, above)`: a line opening "N)" is a list item when the last "M)" found in the three lines above is N-1; such a line is not cut (and the loop still breaks, so no later line is considered either). Footnotes in this edition restart at 1) on each page.

The author reports: over all 193 columns the old test cuts in three tomes, the new rule spares only t1 p. 681 L and R; outside p. 681 every line id and its text is unchanged except t1 p. 682 L 0, which now receives "tum" (end of the hyphenated "dic-/tum" from p. 681 R 36). Five ids `t1-p0681-*+u*` (lines a later sweep had found under the cut) disappear; no ruling uses them.

## The diff
```diff
diff --git a/docs/jst/compare/compare_vn_ocr.py b/docs/jst/compare/compare_vn_ocr.py
index cb5970e10b..46f53e96be 100644
--- a/docs/jst/compare/compare_vn_ocr.py
+++ b/docs/jst/compare/compare_vn_ocr.py
@@ -127,6 +127,15 @@ def is_note(ln):
     return bool(re.match(r"^[\dIl]{1,2}\)", ln["words"][0][0]))
 
 
+def list_item(ln, above):
+    """A line opening "N)" whose number follows the last "M)" in the lines above: an item of a
+    list in the body, not a footnote (footnotes start each page at 1).  Over the three tomes
+    this spares t1 pdf p. 681 L ("4) Con-" / "5) Omnia") and R ("2) Habere" / "3) Habere") only."""
+    n = re.match(r"^(\d{1,2})\)", ln["words"][0][0])
+    prev = re.findall(r"(?<![\w(])(\d{1,2})\)", " ".join(w for l in above for w, _ in l["words"]))
+    return bool(n and prev and int(prev[-1]) == int(n.group(1)) - 1)
+
+
 NUMISH = re.compile(r"^(?=.*\d)[\dIil|/?s.,]{1,4}$")
 
 
@@ -312,10 +321,13 @@ def ocr_tokens(ocr_dir: Path, tome: str, kraken: dict = None, extra: dict = None
             # footnotes: a block at the foot of the column, in smaller type or numbered "1)"
             while body and ((med and body[-1]["x_size"] < 0.85 * med) or is_note(body[-1])):
                 body.pop(); page_info["note_lines"] += 1
-            # a numbered note whose continuation lines escaped the test above
+            # a numbered note whose continuation lines escaped the test above; not an item of a
+            # list the body is counting ("N)" after "N-1)" in the three lines above: t1 pdf p. 681)
             for k, ln in enumerate(body):
                 if k > len(body) * 0.6 and is_note(ln):
-                    page_info["note_lines"] += len(body) - k; body = body[:k]; break
+                    if not list_item(ln, body[max(0, k - 3):k]):
+                        page_info["note_lines"] += len(body) - k; body = body[:k]
+                    break
             off = gx if side == "R" else 0
             ids = [f"{tome}-p{p:04d}-{side}-{li:02d}" for li in range(len(body))]
             # a column with headings but no body line: they hang off the id its line 00 would have
@@ -779,6 +791,22 @@ def selftest():
         _, page, lines, txt, heads = run(L, R, head=False)
         assert heads == {P + "L-00+h1": "DE FINE"} and page["head_lines"] == 2, (heads, page)
 
+    @case
+    def f9_numbered_list_in_the_body_is_no_note():
+        # low in the column a line opens "3)" after body text holding "2)": an item of the body's
+        # list, so it and the lines after it stay body (t1 pdf p. 681 L "4) Con-" / "5) Omnia",
+        # R "2) Habere quanti-" / "3) Habere"); a "1)" there is still a note
+        L = body(160, 7, 20, 480) + [ln(440, ("vitia.", 20, 100), ("2)", 120, 150), ("Habere", 170, 300)),
+                                     ln(480, ("3)", 20, 50), ("Habere", 70, 200)), ln(520, ("nulum", 20, 120)),
+                                     ln(560, ("ipsum", 20, 120))]
+        lines = run(L, body(160, 5, 30, 480))[2]
+        got = [k for k in lines if k.startswith(P + "L-")]
+        assert got == [f"{P}L-{i:02d}" for i in range(11)], got
+        L[8] = ln(480, ("1)", 20, 50), ("Habere", 70, 200))
+        lines = run(L, body(160, 5, 30, 480))[2]
+        got = [k for k in lines if k.startswith(P + "L-")]
+        assert got == [f"{P}L-{i:02d}" for i in range(8)], got
+
     if fails:
         raise SystemExit("selftest failed:\n  " + "\n  ".join(fails))
     print("selftest ok")
```

## Questions
1. Is the rule correct for its stated case, and can it spare a real footnote? (E.g. a footnote "2)" whose preceding three lines happen to contain "1)" in body text such as a citation "art. 1)". Footnote 1) then 2): if note 1) was already popped by the first loop, could note 2) be spared by matching a "1)" in body text above?)
2. The `break` now happens even when the line is spared: a real footnote starting lower in the same column ("1) ...") is no longer cut by this loop. Is that a regression risk? The first `while` loop pops footnotes only from the bottom while lines are small type or open "N)"; reason about whether a real note block after a spared list item would survive into the body.
3. The regex for `prev` is `(?<![\w(])(\d{1,2})\)` over the joined words of the three lines above; is it consistent with `is_note`'s `[\dIl]` (OCR reads 1 as I or l)? Does the mismatch matter?
4. Does the selftest actually pin both behaviours (spared list; "1)" still cut)?
5. Anything else that is a real defect. No style comments.

## Output
A numbered list of findings, each: severity (defect / risk / nit), the line(s), a concrete input that shows it, and a suggested fix. If you find no defect, say so plainly and say what you checked.
