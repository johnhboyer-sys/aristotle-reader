# Review brief (static read only — do NOT run any script, selftest, or data; do not edit tracked files)

Review commit ea7c8a8248 in /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn: `hand_records(hand, lines, own)` in docs/jst/sweeps/find_unread.py, which appends hand-made line boxes (docs/jst/sweeps/hand-boxes.json, 30 entries {tome, page, col, box:[x0,y0,x1,y1], why}) to the finder's own records. Read find_unread.py whole and docs/jst/sweeps/read_unread.py (how ids +uN/+tN are assigned from a record's anchor and order — `ids()`), and the hand-boxes.json file.

Invariant the change must keep: every record the finder already wrote keeps its id and box (read_unread assigns ids from order within an anchor, so any hand record that sorts before or among the finder's own for the same anchor would shift ids). A hand box must be one printed body line below or above the right Tesseract line; it must be refused (run stops) if it overlaps a read Tesseract line.

Find concrete defects: inputs (a hand box, a column's lines, the finder's own records) for which hand_records gives a wrong anchor (above/below), a wrong side (+u vs +t), shifts an existing id, lets an overlapping box through, refuses a valid one, or mis-orders hand boxes among themselves. Also check each of the 30 entries in hand-boxes.json for internal consistency (y0<y1, x0<x1, boxes on one page/column do not overlap one another, order). For each: file:line, the exact input, what happens, what should. Say "No finding" for what you checked and found sound; list what you could not check. Findings only.

## The diff
commit ea7c8a8248a6605902c287e2c7fbed00d00642a9
Author: John Boyer <johnhboyer@gmail.com>
Date:   Fri Dec 11 13:22:51 2026 -0600

    JST: hand line boxes for four tome-1 column feet no rule reaches
    
    docs/jst/sweeps/hand-boxes.json: 30 boxes, each one printed body line, found
    from the page image (crops checked by eye): p. 119 R (heading CIRCA
    INDUCTIONEM and 15 lines to the rule), p. 164 R (2), p. 664 R (9), p. 715 R
    (3). find_unread appends them after its own records, never changing one; it
    stops if a hand box overlaps a read Tesseract line or would shift an id.
    Selftest first (failed: NameError), passes.
    
    Rebuilt: the first 2,076 records of unread.jsonl and read.jsonl are
    byte-identical; 30 new ids. Runs 24 -> 20 (2,201 -> 2,059 words; the four
    places held exactly 142). No line went from same or punct to differ. Ledger
    held 29, row gate 44, stale verdicts 4. Edits 2218 of 2218: the two new
    rows come from John's p25 taps (uncommitted, page not done), not from
    these lines.
    
    Not lines: p. 204 L, p. 713 L, p. 717 L runs are VN moving or copying
    sentences (cards); p. 164 R+u4 "renne" where the print has "reunte" (card).
    
    Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
    Claude-Session: https://claude.ai/code/session_013qEqWcN8sJSUoMss4Epxmt

diff --git a/docs/jst/sweeps/find_unread.py b/docs/jst/sweeps/find_unread.py
index 436817a3c5..b04812ed1b 100644
--- a/docs/jst/sweeps/find_unread.py
+++ b/docs/jst/sweeps/find_unread.py
@@ -19,13 +19,16 @@ its column,
   - it is at least an eighth of the column wide (narrower: a margin number).
 Boxes for one printed line that overlap in height are merged.
 Each record names the Tesseract lines above and below it, which is where VN's words
-for it now sit, unboxed.  Pages with no Tesseract lines (plates, title pages) are
-skipped; so is a page whose seg file is missing or empty, and the count says so.
+for it now sit, unboxed.  After them come the boxes of hand-boxes.json (hand_records):
+lines these rules miss, cut from the page image by eye.  Pages with no Tesseract lines
+(plates, title pages) are skipped; so is a page whose seg file is missing or empty, and
+the count says so.
 """
 import collections, json, sys
 from pathlib import Path
 
 W = Path("sources/john-of-st-thomas-vetera-novis/scan/work")
+HAND = Path(__file__).parent / "hand-boxes.json"
 
 
 def cut(boxes, gutter, slack=12):
@@ -120,6 +123,34 @@ def unread_on_page(K, T, tome_step=30, tally=None):
     return out
 
 
+def hand_records(hand, lines, own):
+    """Records for hand-boxes.json's boxes: printed lines no rule above reaches (each cut
+    from the page image by eye; the rules that would find them let footnotes in).  Named
+    like the finder's own (the Tesseract lines above and below).  read_unread.py numbers a
+    gap's lines by their tops, so a hand box must lie below every own record it shares a
+    neighbour with, or that record's id would move; and it must not sit on a read line."""
+    out = []
+    for h in hand:
+        T = [d for d in lines.get((h["tome"], h["page"]), []) if d["col"] == h["col"] and d.get("lbox")]
+        b, where = h["box"], f"hand box {h['tome']} p. {h['page']} {h['col']} {h['box']}"
+        if not T:
+            raise SystemExit(f"{where}: no Tesseract line in its column")
+        hit = [d["id"] for d in T if y_overlap(b, d["lbox"])]
+        if hit:
+            raise SystemExit(f"{where}: overlaps a read line ({hit[0]})")
+        above = [d for d in sorted(T, key=lambda d: d["lbox"][1]) if d["lbox"][1] < b[1]]
+        below = [d for d in sorted(T, key=lambda d: d["lbox"][1]) if d["lbox"][1] > b[1]]
+        r = {"tome": h["tome"], "page": h["page"], "col": h["col"], "box": b,
+             "above": above[-1]["id"] if above else None, "below": below[0]["id"] if below else None}
+        anchor = r["above"] or r["below"]
+        late = [o["box"][1] for o in own if (o["tome"], o["page"], o["col"]) == (r["tome"], r["page"], r["col"])
+                and (o["above"] or o["below"]) == anchor and o["box"][1] >= b[1]]
+        if late:
+            raise SystemExit(f"{where}: above an own record of the gap after {anchor} (top {late[0]})")
+        out.append(r)
+    return out
+
+
 def main(seg_dir, out_path):
     lines = collections.defaultdict(list)
     for l in open(W / "cmp-kraken/lines.jsonl", encoding="utf-8"):
@@ -142,6 +173,7 @@ def main(seg_dir, out_path):
                 ys = sorted(d["lbox"][1] for d in T if d["col"] == c and d.get("lbox"))
                 st += [b - a for a, b in zip(ys, ys[1:]) if b > a]
         tome_step[t] = sorted(st)[len(st) // 2] if st else 30
+    own = []
     with open(out_path, "w", encoding="utf-8") as f:
         for (tome, page), T in sorted(lines.items()):
             p = Path(seg_dir) / f"{tome}-{page:04d}.json"
@@ -157,8 +189,12 @@ def main(seg_dir, out_path):
                 continue
             tally["pages compared"] += 1
             for col, b, above, below in unread_on_page(cut(boxes, gut[(tome, page)]), T, tome_step[tome], tally):
-                f.write(json.dumps({"tome": tome, "page": page, "col": col, "box": b, "above": above, "below": below}) + "\n")
+                own.append({"tome": tome, "page": page, "col": col, "box": b, "above": above, "below": below})
+                f.write(json.dumps(own[-1]) + "\n")
                 tally["unread lines"] += 1
+        for r in hand_records(json.load(open(HAND, encoding="utf-8")), lines, own):
+            f.write(json.dumps(r) + "\n")
+            tally["unread lines from hand-boxes.json"] += 1
     for k, v in tally.items():
         print(f"{v:7d}  {k}")
     if not tally["pages compared"]:
@@ -203,6 +239,21 @@ def selftest():
     # keeps the old bound of two spacings below the last line
     K6 = [("R", [600, 400 + 30 * i, 900, 412 + 30 * i]) for i in range(4)]            # no box over a read line
     assert [b[1] for _, b, _, _ in unread_on_page(K6, T3)] == [400, 430], unread_on_page(K6, T3)
+    # hand boxes (hand-boxes.json): lines no rule reaches, appended after the finder's own
+    # records with their neighbours named the same way; an own record keeps its id
+    own = [{"tome": "t1", "page": 3, "col": "L", "box": [100, 430, 400, 450], "above": "x-L-09", "below": None}]
+    hand = [{"tome": "t1", "page": 3, "col": "L", "box": [100, 470, 400, 490], "why": "foot"},
+            {"tome": "t1", "page": 3, "col": "L", "box": [100, 70, 400, 90], "why": "top"}]
+    got = hand_records(hand, {("t1", 3): T}, own)
+    assert got == [{"tome": "t1", "page": 3, "col": "L", "box": [100, 470, 400, 490], "above": "x-L-09", "below": None},
+                   {"tome": "t1", "page": 3, "col": "L", "box": [100, 70, 400, 90], "above": None, "below": "x-L-00"}], got
+    for bad, why in (([100, 400, 400, 420], "above an own record"),    # would take +u1 from the record at 430
+                     ([100, 158, 400, 178], "a read line")):           # x-L-02's height: not an unread line
+        try:
+            hand_records([{"tome": "t1", "page": 3, "col": "L", "box": bad, "why": ""}], {("t1", 3): T}, own)
+            raise AssertionError(f"{why}: passed")
+        except SystemExit as e:
+            assert why in str(e), e
     print("selftest ok")
 
 
