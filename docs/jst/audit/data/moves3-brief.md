# Review brief, third pass: four small fixes to the ledger move (static read)

FINDINGS ONLY. Do not edit any tracked file. Do not run any script and do not open any data file. Read the code files as they are now. Reply with your findings.

Your second review is `docs/jst/audit/code-review-grok-2026-12-11-moves2.md` (read it). It found four holes; an agent fixed them:
1. Paste-point check: now stops only for `e0 == at or e0 < at < e1` (an edit ending exactly at `at` is allowed: find_replace shifts it and pastes after; tome_align's `corrected` gives the edit to the first piece only). End-to-end self-test: "Ee FF." + span. Tests 32b1, 32b4 (allowed), 32b, 32b3, 32b5 (stop).
2. `held_runs`: stops when the destination already holds half or more of the span's eight-word runs (case and punctuation ignored). Half, not one: on the real data one other section shares one eight-word run with the span; the destination shares none. Tests 32e3 (stop), 32e4 (valid move passes).
3. `resolve_move` stores `anchor` (the 60 characters before `at`) in ledger-moves.json; `pieces_of` checks the anchor and the paragraph edge at `at`. Tests 32h, 32h2, 32h4 (stop), 32h3 (paragraph added after the paste point: passes).
4. `put_span` drops edge/unboxed marks on span tokens only on lines outside the targets; on a target line the line build's mark stays if the token stays there.
Orchestrator's measurements after: tests ok; build exit 0, 2,222 of 2,222 edits, held 27, waiting 2; line check unchanged; outputs byte-identical except ledger-moves.json gains `anchor`.

## The delta (before these four fixes -> now)
```
--- a/docs/jst/corrections/build_ledger.py
+++ b/docs/jst/corrections/build_ledger.py
@@ -537,21 +537,21 @@
     if at != len(d) and d[at:at + 2] != "\n\n":
         stop("the paste point is not a paragraph's end")
     return {"id": m["id"], "tome": vn.tome, "src": src, "o0": o0, "o1": o1, "dst": dst, "at": at,
-            "head": t[o0:o0 + 60], "tail": t[max(o1 - 60, o0):o1]}
+            "head": t[o0:o0 + 60], "tail": t[max(o1 - 60, o0):o1], "anchor": d[max(at - 60, 0):at]}
 
 
 def check_move_edges(moves, edits):
     """Stop on an edit (sid, o0, o1, new) that crosses a move's cut, starts at its start or
-    ends at its end, or is an insertion at either end; or that starts, ends, or crosses at
-    the paste point, or is an insertion there: corrected text would widen it into both
-    pieces, or set its words on the wrong side of a seam, and find_replace would make no
-    paste."""
+    ends at its end, or is an insertion at either end; or that starts or crosses at the
+    paste point, or is an insertion there: corrected text would widen it into both pieces,
+    or set its words on the wrong side of a seam, and find_replace would make no paste.  An
+    edit that ends at the paste point, before it, is made, and the span follows it."""
     for mv in moves:
         a, b = mv["o0"], mv["o1"]
         for e in edits:
             sid, e0, e1 = e[:3]
             if sid == mv["src"] and (e0 < a < e1 or e0 < b < e1 or e0 == a or e1 == b) \
-                    or sid == mv["dst"] and e0 <= mv["at"] <= e1:
+                    or sid == mv["dst"] and (e0 == mv["at"] or e0 < mv["at"] < e1):
                 raise SystemExit(f"move {mv['id']}: an edit crosses or touches its edge: {e[:3]}")
 
 
@@ -620,7 +620,9 @@
     line only: off every line that holds one, then aligned with the print's words on the
     target lines (C.opcodes): a VN word goes to its print partner's line, a run in a
     replaced block by its place in the run, and a VN word with no partner to the line of
-    the word before it.  Each target line records the span's tokens on it (move_toks).
+    the word before it.  Each target line records the span's tokens on it (move_toks).  A
+    span token's edge and unboxed marks (edge_toks, nobox_toks) go with the lines outside
+    the targets; on a target line the line build's own stay if the token stays there.
     Returns the ids of the lines outside the targets they came off."""
     tset = {id(ln) for ln in targets}
     sset, taken = set(span), []
@@ -630,7 +632,7 @@
         if id(ln) not in tset:
             taken.append(ln["id"])
         for f in ("toks", "edge_toks", "nobox_toks"):
-            if f in ln:
+            if f in ln and (f == "toks" or id(ln) not in tset):
                 ln[f] = [k for k in ln[f] if k not in sset]
     pw = []                                       # the print's words: (fold, target index), halves joined
     for ti, ln in enumerate(targets):
@@ -655,6 +657,9 @@
     for ln in targets:
         ln["toks"].sort()
         ln["move_toks"] = [k for k in ln["toks"] if k in sset]
+        for f in ("edge_toks", "nobox_toks"):
+            if f in ln:
+                ln[f] = [k for k in ln[f] if k not in sset or k in ln["move_toks"]]
     return taken
 
 
@@ -2052,7 +2057,7 @@
     spec = {"id": "x", "tome": "t0", "cut_from": "## HEAD", "cut_to": "Cc dd.", "paste_after": "Ee ff."}
     src = "Aa bb.\n\n## HEAD\n\nCc dd."
     mv = resolve_move(FakeVN({1: src, 2: "Ee ff."}), spec)
-    assert (mv["src"], mv["o0"], mv["o1"], mv["dst"], mv["at"]) == (1, src.index("\n\n##"), len(src), 2, 6)
+    assert (mv["src"], mv["o0"], mv["o1"], mv["dst"], mv["at"], mv["anchor"]) == (1, src.index("\n\n##"), len(src), 2, 6, "Ee ff.")
     assert stops(lambda: resolve_move(FakeVN({1: "Aa bb. ## HEAD\n\nCc dd.", 2: "Ee ff."}), spec))     # cut mid-paragraph
     assert stops(lambda: resolve_move(FakeVN({1: src + " Gg.", 2: "Ee ff."}), spec))                  # cut ends mid-paragraph
     assert stops(lambda: resolve_move(FakeVN({1: src, 2: "Ee ff. Hh."}), spec))                       # paste mid-paragraph
@@ -2066,7 +2071,16 @@
     assert stops(lambda: check_move_edges([mv], [(1, o1, o1, "x")]))          # ... at its end
     assert stops(lambda: check_move_edges([mv], [(2, 6, 6, "x")]))            # ... at the paste point
     assert stops(lambda: check_move_edges([mv], [(2, 6, 9, "x")]))            # an edit starting at the paste point
-    assert stops(lambda: check_move_edges([mv], [(2, 4, 6, "x")]))            # ... ending at it
+    assert not stops(lambda: check_move_edges([mv], [(2, 3, 6, "x")]))        # one ending at it, before it, is made:
+    fr = [{"tome": "t0", "edit": (2, 3, 6, "FF."), "status": ""},             # the edit, then the span
+          {"tome": "t0", "edit": (1, o0, o1, ""), "status": "", "move": ("cut", "x")},
+          {"tome": "t0", "edit": (2, 6, 6, ""), "status": "", "move": ("paste", "x")}]
+    tx = {1: src, 2: "Ee ff."}
+    find_replace(fr, {"t0": FakeVN(tx)})
+    for r in fr:
+        assert not r["status"] and count_occ(tx[r["edit"][0]], r["find"]) == 1, r
+        tx[r["edit"][0]] = tx[r["edit"][0]].replace(r["find"], r["replace"], 1)
+    assert tx == {1: "Aa bb.", 2: "Ee FF." + src[o0:]}, tx
     assert stops(lambda: check_move_edges([mv], [(2, 4, 8, "x")]))            # ... across it
     assert not stops(lambda: check_move_edges([mv], [(1, o0 + 4, o0 + 6, "x"), (2, 0, 2, "x"), (1, 0, 2, "x")]))
     # a ruled target line holding VN words, none of them the move's, stops; one with a word of
@@ -2081,6 +2095,14 @@
                       {"id": "t1", "toks": [2], "ocr": ["cc"]})
     assert put_span([out_, t0_, t1_], [t0_, t1_], [1, 2, 3], ["aa", "bb", "cc"]) == ["o"]
     assert (out_["toks"], t0_["toks"], t1_["toks"], t0_["move_toks"], t1_["move_toks"]) == ([], [1, 2, 9], [3], [1, 2], [3])
+    # ... and edge and unboxed marks: one earned on a line outside the targets goes, and one a
+    # target line had from the line build stays if the token stays on that line
+    out_ = {"id": "o", "toks": [1], "edge_toks": [1], "nobox_toks": [1], "ocr": []}
+    t0_ = {"id": "t0", "toks": [2, 3, 9], "edge_toks": [2, 9], "nobox_toks": [3], "ocr": ["aa", "bb"]}
+    t1_ = {"id": "t1", "toks": [], "ocr": ["cc"]}
+    put_span([out_, t0_, t1_], [t0_, t1_], [1, 2, 3], ["aa", "bb", "cc"])
+    assert (out_["edge_toks"], out_["nobox_toks"], t0_["toks"], t0_["edge_toks"], t0_["nobox_toks"], t1_["toks"]) \
+        == ([], [], [1, 2, 9], [2, 9], [], [3]) and "edge_toks" not in t1_
     # a hand fix with `needs` makes no row until John accepts its lines, and one when he has
     hand = [l for l in open(HAND, encoding="utf-8") if not l.startswith("#")]
     head, need = hand[0], [l for l in hand[1:] if (next(csv.DictReader([hand[0], l], delimiter="\t")).get("needs") or "").strip()]
@@ -2370,7 +2392,7 @@
          for r in rows if r.get("edit") and not r.get("move")], ensure_ascii=False))
     # the moves, at VN's own offsets, for tome_align.ours_of to splice (kept out of ledger-edits.json,
     # where the cut would blank its text on the column pages)
-    MOVES_OUT.write_text(json.dumps([{k: mv[k] for k in ("id", "tome", "src", "o0", "o1", "dst", "at", "head", "tail")}
+    MOVES_OUT.write_text(json.dumps([{k: mv[k] for k in ("id", "tome", "src", "o0", "o1", "dst", "at", "head", "tail", "anchor")}
                                      for mv in moves], ensure_ascii=False, indent=1) + "\n")
     (VN_DIR / "scan/work/ledger-lines.json").write_text(json.dumps(
         {"made_from": str(LINES), "rows": by_line, "footnotes": sorted(FOOTNOTE_IDS)}, ensure_ascii=False))
--- a/docs/jst/review/tome_align.py
+++ b/docs/jst/review/tome_align.py
@@ -131,13 +131,25 @@
     return [m for m in json.load(open(CP.W / "ledger-moves.json")) if m["tome"] == tome]
 
 
+def held_runs(span, d, n=8):
+    """The share of the span's runs of n words (case and punctuation set aside) that d holds."""
+    norm = lambda s: re.findall(r"\w+", s.casefold())
+    sw, dw = norm(span), norm(d)
+    runs = [tuple(sw[i:i + n]) for i in range(len(sw) - n + 1)]
+    have = {tuple(dw[i:i + n]) for i in range(len(dw) - n + 1)}
+    return sum(r in have for r in runs) / len(runs) if runs else 0
+
+
 def pieces_of(vn, edits, moves):
     """VN's text in our order, [(sid, a, b)]: section by section, with each move's span [o0, o1)
     taken out of section src and set after offset `at` of section dst.  Stops if two moves
     share a section; if the span no longer reads as it did (its head and its tail) or no
-    longer ends a paragraph or its section; if dst already holds the span's head or tail
-    (moved already, perhaps as corrected); or if an edit crosses the cut, is an insertion at
-    one of its edges, or starts, ends, or crosses at the paste point."""
+    longer ends a paragraph or its section; if dst no longer reads the anchor right before
+    `at`, or `at` is no longer a paragraph's end or its section's; if dst already holds the
+    span's head or tail, or half its runs of eight words (moved already, perhaps as
+    corrected); or if an edit crosses the cut, is an insertion at one of its edges, or
+    starts or crosses at the paste point (one that ends there, before it, is made, and the
+    span follows it)."""
     pieces = {sid: [(sid, 0, len(sec["text"]))] for sid, sec in vn.sections.items()}
     used = set()
     for m in moves:
@@ -156,11 +168,13 @@
             stop(f"section {src} before {o1} no longer reads {m['tail']!r}")
         if o1 != len(t) and t[o1:o1 + 2] != "\n\n":
             stop(f"section {src} at {o1} is no longer a paragraph's end")
-        if m["head"].strip() in d or m["tail"].strip() in d:
+        if at > len(d) or not d[:at].endswith(m["anchor"]) or at < len(d) and d[at:at + 2] != "\n\n":
+            stop(f"section {dst} at {at} no longer reads {m['anchor'][-30:]!r} before it, at a paragraph's end")
+        if m["head"].strip() in d or m["tail"].strip() in d or held_runs(span, d) >= 0.5:
             stop(f"section {dst} already holds the moved text")
         for e in edits:
             if (e["sid"] == src and (e["o0"] < o0 < e["o1"] or e["o0"] < o1 < e["o1"] or e["o0"] == e["o1"] in (o0, o1))
-                    or e["sid"] == dst and e["o0"] <= at <= e["o1"]):
+                    or e["sid"] == dst and (e["o0"] == at or e["o0"] < at < e["o1"])):
                 stop(f"an edit at the move's edge: {e}")
         pieces[src] = [(src, 0, o0), (src, o1, len(t))]
         pieces[dst] = [(dst, 0, at), (src, o0, o1), (dst, at, len(d))]
--- a/docs/jst/review/test_tome_align.py
+++ b/docs/jst/review/test_tome_align.py
@@ -156,7 +156,7 @@
 vn = FakeVN({1: A, 2: "Ff gg.", 3: "Hh ii."})
 o0, o1 = A.index("\n\n## HEAD"), len(A)
 mv = [{"id": "m", "tome": "t0", "src": 1, "o0": o0, "o1": o1, "dst": 2, "at": len(vn.sections[2]["text"]),
-       "head": A[o0:o0 + 9], "tail": A[o1 - 6:o1]}]
+       "head": A[o0:o0 + 9], "tail": A[o1 - 6:o1], "anchor": "Ff gg."}]
 ed = [{"sid": 1, "o0": A.index("dd"), "o1": A.index("dd") + 2, "new": "DD", "review": ""}]
 got = T.ours_of(vn, ed, mv)
 check("31 move spliced", [w for w, _ in got] == ["Aa", "bb.", "Ff", "gg.", "HEAD", "Cc", "DD", "ee.", "Hh", "ii."]
@@ -177,19 +177,31 @@
     return [{"sid": sid, "o0": a, "o1": b, "new": new, "review": ""}]
 
 
+def order(v, edits, moves):
+    """Our words, or the stop's message."""
+    try:
+        return [w for w, _ in T.ours_of(v, edits, moves)]
+    except SystemExit as x:
+        return str(x)
+
+
 check("32 an edit across the cut stops", stops(lambda: T.ours_of(vn, ed1(1, A.index("bb"), A.index("HEAD")), mv)))
 vz = FakeVN({1: A + "\n\nZz.", 2: "Ff gg.", 3: "Hh ii."})      # the cut ends a paragraph, not its section
 check("32a an edit across the cut's end stops", stops(lambda: T.ours_of(vz, ed1(1, o1 - 1, o1 + 3), mv)))
 check("32a2 a paragraph after the cut stays", [w for w, _ in T.ours_of(vz, [], mv)]
       == ["Aa", "bb.", "Zz.", "Ff", "gg.", "HEAD", "Cc", "dd", "ee.", "Hh", "ii."])
 check("32b an insertion at the paste point stops", stops(lambda: T.ours_of(vn, ed1(2, 6, 6, " x"), mv)))
-# a paste point inside its section: an edit that starts at it, ends at it, or crosses it stops
+# an edit that ends at the paste point, wholly before it, is made, and the span follows it
+check("32b1 an edit ending at the paste point, then the span", order(vn, ed1(2, 3, 6, "GG."), mv)
+      == ["Aa", "bb.", "Ff", "GG.", "HEAD", "Cc", "dd", "ee.", "Hh", "ii."])
+# a paste point inside its section: an edit that starts at it or crosses it stops
 vp = FakeVN({1: A, 2: "Ff gg.\n\nJj kk.", 3: "Hh ii."})
 mp = [dict(mv[0], at=6)]
 check("32b2 a paste inside a section", [w for w, _ in T.ours_of(vp, ed1(2, 0, 2, "FF"), mp)]
       == ["Aa", "bb.", "FF", "gg.", "HEAD", "Cc", "dd", "ee.", "Jj", "kk.", "Hh", "ii."])
 check("32b3 an edit starting at the paste point stops", stops(lambda: T.ours_of(vp, ed1(2, 6, 9), mp)))
-check("32b4 an edit ending at the paste point stops", stops(lambda: T.ours_of(vp, ed1(2, 3, 6), mp)))
+check("32b4 an edit ending at the paste point is made, then the span", order(vp, ed1(2, 3, 6, "GG."), mp)
+      == ["Aa", "bb.", "Ff", "GG.", "HEAD", "Cc", "dd", "ee.", "Jj", "kk.", "Hh", "ii."])
 check("32b5 an edit across the paste point stops", stops(lambda: T.ours_of(vp, ed1(2, 3, 9), mp)))
 moved = FakeVN({1: A, 2: "Ff gg." + A[o0:], 3: "Hh ii."})       # VN's text already holds the paste
 check("32c text already at the target stops", stops(lambda: T.ours_of(moved, [], mv)))
@@ -206,14 +218,31 @@
     FakeVN({1: A, 2: "Ff gg." + A[o0:].replace("dd", "DD")}), [], mv)))
 check("32e2 the span's end already at the target", stops(lambda: T.ours_of(
     FakeVN({1: A, 2: "Ff gg." + A[o0:].replace("HEAD", "HXAD")}), [], mv)))
-# two moves that share a section stop; two in sections of their own both move
-m2 = {"id": "m2", "tome": "t0", "src": 1, "o0": 0, "o1": 6, "dst": 3, "at": 6, "head": "Aa", "tail": "bb."}
+# ... or holds it with both its ends changed (a span longer than head and tail together)
+L2 = " ".join(f"Verbum{i:02d}" for i in range(20)) + "."
+A2 = "Aa bb.\n\n## HEAD\n\n" + L2
+p0 = A2.index("\n\n## HEAD")
+ml = [{"id": "ml", "tome": "t0", "src": 1, "o0": p0, "o1": len(A2), "dst": 2, "at": 6,
+       "head": A2[p0:p0 + 60], "tail": A2[len(A2) - 60:], "anchor": "Ff gg."}]
+both = A2[p0:].replace("Verbum01", "VERBUM01").replace("Verbum18", "VERBUM18")
+check("32e3 the span with both ends changed already at the target", len(A2) - p0 > 120 and stops(lambda: T.ours_of(
+    FakeVN({1: A2, 2: "Ff gg." + both}), [], ml)))
+check("32e4 ... and the same span not there yet moves", order(FakeVN({1: A2, 2: "Ff gg."}), [], ml)[:4]
+      == ["Aa", "bb.", "Ff", "gg."])
+# a stale paste point: the target's text before it, or the paragraph's end after it, changed
+check("32h text added after the paste point stops", stops(lambda: T.ours_of(FakeVN({1: A, 2: "Ff gg. Hh ii."}), [], mv)))
+check("32h2 text added before the paste point stops", stops(lambda: T.ours_of(FakeVN({1: A, 2: "X" + "Ff gg."}), [], mv)))
+check("32h4 a paragraph added before the paste point stops", stops(lambda: T.ours_of(FakeVN({1: A, 2: "Zz yy.\n\nFf gg."}), [], mv)))
+check("32h3 a paragraph added after the paste point is no stop", order(FakeVN({1: A, 2: "Ff gg.\n\nNn."}), [], mv)
+      == ["Aa", "bb.", "Ff", "gg.", "HEAD", "Cc", "dd", "ee.", "Nn."])
+# two moves that share a section stop; two in sections of their own both move
+m2 = {"id": "m2", "tome": "t0", "src": 1, "o0": 0, "o1": 6, "dst": 3, "at": 6, "head": "Aa", "tail": "bb.", "anchor": "Hh ii."}
 check("32f two moves from one section stop", stops(lambda: T.ours_of(vn, [], mv + [m2])))
-m2b = {"id": "m2b", "tome": "t0", "src": 3, "o0": 0, "o1": 6, "dst": 2, "at": 6, "head": "Hh", "tail": "ii."}
+m2b = {"id": "m2b", "tome": "t0", "src": 3, "o0": 0, "o1": 6, "dst": 2, "at": 6, "head": "Hh", "tail": "ii.", "anchor": "Ff gg."}
 check("32f2 two moves into one section stop", stops(lambda: T.ours_of(vn, [], mv + [m2b])))
 C3 = "Hh ii.\n\nJj."
 v4 = FakeVN({1: A, 2: "Ff gg.", 3: C3, 4: "Kk."})
-m3 = {"id": "m3", "tome": "t0", "src": 3, "o0": 6, "o1": len(C3), "dst": 4, "at": 3, "head": "\n\nJj", "tail": "Jj."}
+m3 = {"id": "m3", "tome": "t0", "src": 3, "o0": 6, "o1": len(C3), "dst": 4, "at": 3, "head": "\n\nJj", "tail": "Jj.", "anchor": "Kk."}
 check("32g two moves, sections of their own", [w for w, _ in T.ours_of(v4, [], mv + [m3])]
       == ["Aa", "bb.", "Ff", "gg.", "HEAD", "Cc", "dd", "ee.", "Hh", "ii.", "Kk.", "Jj."])
 
@@ -233,7 +262,7 @@
 
 S8 = "Aa bb.\n\nKk ll mm."
 v8 = VNtok({1: S8, 2: "Ff gg.", 3: "Hh."})
-m8 = [{"id": "m", "tome": "t0", "src": 1, "o0": 6, "o1": len(S8), "dst": 2, "at": 6, "head": "\n\nKk", "tail": "mm."}]
+m8 = [{"id": "m", "tome": "t0", "src": 1, "o0": 6, "o1": len(S8), "dst": 2, "at": 6, "head": "\n\nKk", "tail": "mm.", "anchor": "Ff gg."}]
 cl = [{"id": "a", "toks": [5, 6], "ocr": ["Ff", "gg."]}, {"id": "b", "toks": [2, 3, 4], "ocr": ["Kk", "ll", "mm."]}]
 by_line, _ = CP.align_column(v8, cl, [], {}, moves=m8)
 check("33 a column with moved text: our order", {k: [w for w, _, _ in v] for k, v in by_line.items()}
```

## Questions
1. Is each of the four actually closed? An input that still gets through, if not.
2. Does a fix stop a valid build or let a wrong one through (e.g. 32h3's "paragraph added after the paste point" passing while the anchor check should have caught a changed destination; the half threshold too loose for a short span; a span with fewer than eight words)?
3. Anything else new in the delta.
Each finding: file and line, a concrete input, the effect. Say "no findings" if none.
