# Review brief, second pass: fixes to the ledger move and waiting rows (static read)

FINDINGS ONLY. Do not edit any tracked file. Do not run any script and do not open any data file (VN text, scan/work, rulings). Read the code files named below as they are now. Reply with your findings.

You reviewed this work before; your first review is `docs/jst/audit/code-review-grok-2026-12-11-moves.md` (read it). An agent then fixed all eight points. Its account:
1. `tome_align.pieces_of` stops when two moves share a section, or a move's source and target are the same section (tests 32f, 32f2; 32g: two moves in separate sections work).
2. The build writes a `tail` (span's last 60 chars) to ledger-moves.json; `pieces_of` checks head, tail, and that the cut still ends a paragraph (tests 32d2-32d5).
3. Stops if the target holds the span's head or tail (32e, 32e2).
4. `check_move_edges` and `pieces_of` stop on any edit with `e0 <= at <= e1` at the paste point; the self-test now runs before any output is written ("nothing written" on failure) (tests 32b3-5 plus self-test asserts).
5. Tests for crossing the cut's end on both sides; `check_ruled_targets` requires a ruled target line to hold at least one span word; computed log counts; the redundant "target already holds the text" stop removed, the `cut_from` check now pinned.
6. `put_span` strips span tokens from every line, target lines included, before placing them.
7. `main` takes `accepted = frozenset(ruled)` before apply_hang and excluded-page removals; `hand_fixes` gates on it. (Admitted gap: the wiring line in main is untested.)
8. `column_page.align_column` and `column_runs` read text in `ours_of` order; edge widening stays inside a piece (tests 33-33d).
Admitted gap: `pieces_of` does not recheck that a stale paste point is still on a paragraph edge.

Measured by the orchestrator after the fixes: tests ok; build exit 0, 2,222 of 2,222 edits apply, held 27, waiting 2; line check 10 runs; ledger outputs byte-identical to before the fixes except ledger-moves.json gains `tail`.

## Full diff against the last commit (includes the original move work)
```
diff --git a/docs/jst/corrections/build_ledger.py b/docs/jst/corrections/build_ledger.py
index e6c87e6134..618c13477f 100644
--- a/docs/jst/corrections/build_ledger.py
+++ b/docs/jst/corrections/build_ledger.py
@@ -493,9 +493,191 @@ def map_lines(lines, vn, stats):
         ln["unmapped"] = bad
         stats["pieces unmapped"] += bad
         stats["lines with an unmapped VN piece"] += bool(bad)
+    place_moves(lines, vn, stats)
     return lines
 
 
+# ---------------- moves: VN text the print has in another place ----------------
+
+MOVES_TSV = Path(__file__).with_name("moves.tsv")
+MOVES_OUT = VN_DIR / "scan/work/ledger-moves.json"
+MOVES = {}   # tome -> [resolved move], set by place_moves
+
+
+def resolve_move(vn, m):
+    """A move's VN offsets, from its phrases: the cut (src, o0, o1) runs from the paragraph
+    break before cut_from to cut_to's end; the paste point (dst, at) is paste_after's end.
+    Stops unless each phrase is once in the tome, the cut runs from a paragraph's start to a
+    paragraph's end or its section's, the paste point is a paragraph's end or its section's,
+    and the target section does not already hold cut_from (the moved text starts with it)."""
+    def find(p):
+        return [(sid, x.start()) for sid, sec in vn.sections.items() for x in re.finditer(re.escape(p), sec["text"])]
+
+    def stop(why):
+        raise SystemExit(f"move {m['id']}: {why}")
+    ph = find(m["paste_after"])
+    if len(ph) != 1:
+        stop(f"paste_after {m['paste_after']!r} is in VN {len(ph)} times")
+    dst, at = ph[0][0], ph[0][1] + len(m["paste_after"])
+    cf = find(m["cut_from"])
+    if any(sid == dst for sid, _ in cf):
+        stop(f"the target section {dst} already holds {m['cut_from']!r}")
+    if len(cf) != 1:
+        stop(f"cut_from {m['cut_from']!r} is in VN {len(cf)} times")
+    src, p0 = cf[0]
+    t, d = vn.sections[src]["text"], vn.sections[dst]["text"]
+    if p0 < 2 or t[p0 - 2:p0] != "\n\n":
+        stop("the cut does not start a paragraph")
+    ct = find(m["cut_to"])
+    if len(ct) != 1 or ct[0][0] != src or ct[0][1] < p0:
+        stop(f"cut_to {m['cut_to']!r} is not once in VN, after cut_from")
+    o0, o1 = p0 - 2, ct[0][1] + len(m["cut_to"])
+    if o1 != len(t) and t[o1:o1 + 2] != "\n\n":
+        stop("the cut does not end a paragraph")
+    if at != len(d) and d[at:at + 2] != "\n\n":
+        stop("the paste point is not a paragraph's end")
+    return {"id": m["id"], "tome": vn.tome, "src": src, "o0": o0, "o1": o1, "dst": dst, "at": at,
+            "head": t[o0:o0 + 60], "tail": t[max(o1 - 60, o0):o1]}
+
+
+def check_move_edges(moves, edits):
+    """Stop on an edit (sid, o0, o1, new) that crosses a move's cut, starts at its start or
+    ends at its end, or is an insertion at either end; or that starts, ends, or crosses at
+    the paste point, or is an insertion there: corrected text would widen it into both
+    pieces, or set its words on the wrong side of a seam, and find_replace would make no
+    paste."""
+    for mv in moves:
+        a, b = mv["o0"], mv["o1"]
+        for e in edits:
+            sid, e0, e1 = e[:3]
+            if sid == mv["src"] and (e0 < a < e1 or e0 < b < e1 or e0 == a or e1 == b) \
+                    or sid == mv["dst"] and e0 <= mv["at"] <= e1:
+                raise SystemExit(f"move {mv['id']}: an edit crosses or touches its edge: {e[:3]}")
+
+
+def check_ruled_targets(lines, ruled):
+    """Stop on a ruled line among a move's target lines that holds none of the move's VN
+    words (other VN words there are the line build's, not the print's text): compare_tome
+    would make no row of John's ruling, or one against the wrong words, and say so only in a
+    count.  Returns {move id: [ruled target lines, those with none of its words]}."""
+    got, bad = collections.defaultdict(lambda: [0, 0]), []
+    for ln in lines:
+        if ln.get("move") and ln["id"] in ruled:
+            got[ln["move"]][0] += 1
+            if not ln["move_toks"]:
+                got[ln["move"]][1] += 1
+                bad.append(ln["id"])
+    if bad:
+        raise SystemExit(f"ruled lines a move's text should be on hold none of its VN words: {bad}")
+    return got
+
+
+def target_ids(spec, lines):
+    """The lines of target_lines ("t1-p0564-L-10..L-45 ..."), in the line build's order."""
+    rng = []
+    for part in spec.split():
+        x = re.fullmatch(r"(t\d)-p(\d{4})-([LRF])-(\d+)\.\.([LRF])-(\d+)", part)
+        if not x or x.group(3) != x.group(5):
+            raise SystemExit(f"moves.tsv: bad target range {part!r}")
+        rng.append((int(x.group(2)), x.group(3), int(x.group(4)), int(x.group(6))))
+    return [ln for ln in lines if any(ln["page"] == p and ln["col"] == c and a <= ln["line"] <= b for p, c, a, b in rng)]
+
+
+def place_moves(lines, vn, stats):
+    """moves.tsv: VN text the print has in another place (John, 12-11: our text follows the
+    print's order).  The span's VN tokens go onto the move's target lines (put_span).  No
+    text changes here: this
+    lets rulings on the target lines make rows (compare_tome finds VN's words only through
+    ln["toks"]).  The anchor is checked first, on the line build's own placement: after_line
+    holds the target section's last word before the paste point."""
+    MOVES[vn.tome] = []
+    if not MOVES_TSV.exists():
+        return
+    specs = list(csv.DictReader([l for l in open(MOVES_TSV, encoding="utf-8") if not l.startswith("#")], delimiter="\t"))
+    for m in specs:
+        if m["tome"] != vn.tome:
+            continue
+        mv = resolve_move(vn, m)
+        off = lambda k: vn.toks[vn.vt2tok[k]]          # (raw, sid, o0, o1) of vt token k
+        span = [k for k in range(len(vn.vt)) if vn.vt[k][3] == mv["src"] and mv["o0"] <= off(k)[2] < mv["o1"]]
+        last = max((k for k in range(len(vn.vt)) if vn.vt[k][3] == mv["dst"] and off(k)[2] < mv["at"]), default=None)
+        anchor = next((ln for ln in lines if ln["id"] == m["after_line"]), None)
+        if anchor is None or last is None or last not in anchor["toks"]:
+            raise SystemExit(f"move {m['id']}: the line build does not put section {mv['dst']}'s last word "
+                             f"before the paste point on {m['after_line']}")
+        targets = target_ids(m["target_lines"], lines)
+        taken = put_span(lines, targets, span, [vn.vt[k][0] for k in span])
+        for ln in targets:
+            ln["move"] = m["id"]
+        mv.update(words=len(span), taken=taken, targets=len(targets), held=sum(bool(ln["toks"]) for ln in targets),
+                  after_line=m["after_line"], why=m["why"])
+        MOVES[vn.tome].append(mv)
+        stats["move: span tokens taken off lines outside the target"] += len(taken)
+
+
+def put_span(lines, targets, span, words):
+    """A move's VN tokens (span, their words in words) onto its target lines, each on one
+    line only: off every line that holds one, then aligned with the print's words on the
+    target lines (C.opcodes): a VN word goes to its print partner's line, a run in a
+    replaced block by its place in the run, and a VN word with no partner to the line of
+    the word before it.  Each target line records the span's tokens on it (move_toks).
+    Returns the ids of the lines outside the targets they came off."""
+    tset = {id(ln) for ln in targets}
+    sset, taken = set(span), []
+    for ln in lines:
+        if not sset & set(ln["toks"]):
+            continue
+        if id(ln) not in tset:
+            taken.append(ln["id"])
+        for f in ("toks", "edge_toks", "nobox_toks"):
+            if f in ln:
+                ln[f] = [k for k in ln[f] if k not in sset]
+    pw = []                                       # the print's words: (fold, target index), halves joined
+    for ti, ln in enumerate(targets):
+        for w in ln["ocr"]:
+            f = C.fold(w)
+            if not f:
+                continue
+            if pw and pw[-1][2] and ti > pw[-1][1]:
+                pw[-1] = (pw[-1][0] + f, pw[-1][1], False)
+            else:
+                pw.append((f, ti, w.endswith("-")))
+    line_of, prev = [], 0
+    for tag, i1, i2, j1, j2 in C.opcodes(words, [x[0] for x in pw]):
+        for i in range(i1, i2):
+            if tag == "equal":
+                prev = pw[j1 + i - i1][1]
+            elif tag == "replace":
+                prev = pw[j1 + ((i - i1) * (j2 - j1)) // (i2 - i1)][1]
+            line_of.append(prev)
+    for k, ti in zip(span, line_of):
+        targets[ti]["toks"].append(k)
+    for ln in targets:
+        ln["toks"].sort()
+        ln["move_toks"] = [k for k in ln["toks"] if k in sset]
+    return taken
+
+
+def move_rows(mv, vn, line_by_id):
+    """The move's two rows, numbered after every other: the cut, (src, o0, o1, ""), and the
+    paste, (dst, at, at, the span as corrected; find_replace sets it).  vn_reads and
+    should_read show the span's first and last six words; the find/replace pair carries it all."""
+    words = re.findall(r"\S+", re.sub(r"\^\[[^\]]*\]", "", vn.sections[mv["src"]]["text"][mv["o0"]:mv["o1"]]).replace("#", ""))
+    short = " ".join(words[:6]) + " … " + " ".join(words[-6:])
+    out = []
+    for part, sid, e0, e1, lid in (("cut", mv["src"], mv["o0"], mv["o1"], (mv["taken"] or [mv["after_line"]])[0]),
+                                   ("paste", mv["dst"], mv["at"], mv["at"], mv["after_line"])):
+        ln, sec = line_by_id[lid], vn.sections[sid]
+        out.append({"tome": mv["tome"], "vn_part": Path(sec["file"]).stem.replace(".la-en", ""), "vn_file": sec["file"],
+                    "vn_section": sid, "print_location": loc_str(mv["tome"], [ln]),
+                    "sort": (mv["tome"], ln["page"], ln["col"], ln["line"], 0), "source_file": MOVES_TSV.name, "lines": [],
+                    "vn_context": f"[[{short}]]" if part == "cut" else "… " + " ".join(sec["text"][:e0].split()[-6:]) + " [[]]",
+                    "vn_reads": short if part == "cut" else "", "should_read": "" if part == "cut" else short,
+                    "kind": "moved text", "basis": BASIS_JOHN, "status": f"move {mv['id']} ({part}): {mv['why']}",
+                    "edit": (sid, e0, e1, ""), "move": (part, mv["id"])})
+    return out
+
+
 # ---------------- comparison ----------------
 
 def print_units(lines, ruled_text):
@@ -1357,7 +1539,7 @@ def count_occ(s, sub):
 def find_replace(rows, vn_by_tome):
     """For each row, a find string unique in its section's current text and its
     replacement; edits in one section are applied in row order."""
-    cur, applied = {}, collections.defaultdict(list)
+    cur, applied, moved = {}, collections.defaultdict(list), {}
     for r in rows:
         r["find"], r["replace"] = "", ""
         if not r.get("edit"):
@@ -1367,6 +1549,22 @@ def find_replace(rows, vn_by_tome):
         vn = vn_by_tome[r["tome"]]
         if sid not in cur:
             cur[sid] = vn.sections[sid]["text"]
+        if r.get("move") and r["move"][0] == "cut":
+            # the span as corrected by the edits before it (edits inside it are carried with it)
+            if any(x[0] < o0 < x[1] or x[0] < o1 < x[1] for x in applied[sid]):
+                raise SystemExit(f"move {r['move'][1]}: an edit crosses the cut")
+            t = cur[sid]
+            a = o0 + sum(x[2] for x in applied[sid] if x[1] <= o0)
+            b = o1 + sum(x[2] for x in applied[sid] if x[1] <= o1)
+            if count_occ(t, t[a:b]) != 1:
+                raise SystemExit(f"move {r['move'][1]}: the cut is not once in section {sid}")
+            moved[r["move"][1]] = r["find"] = t[a:b]
+            cur[sid] = t[:a] + t[b:]
+            applied[sid].append((o0, o1, a - b))
+            continue
+        if r.get("move"):            # the paste: the cut's text, after its anchor
+            new = moved[r["move"][1]]
+            r["edit"] = (sid, o0, o1, new)
         clash = [x for x in applied[sid] if x[0] < o1 and o0 < x[1] or (o0 == o1 and x[0] <= o0 < x[1])]
         if clash:
             r["status"] = (r["status"] + "; " if r["status"] else "") + "check: overlaps an earlier edit in this section"
@@ -1411,13 +1609,23 @@ def find_replace(rows, vn_by_tome):
 
 # ---------------- hand fixes ----------------
 
-def hand_fixes(L, vn_by_tome, line_by_id, stats):
+def hand_fixes(L, vn_by_tome, line_by_id, stats, accepted, lines=None):
     """Apply hand-fixes.tsv: rows no rule gets right.  An entry that matches no row, or
-    more than one, stops the build, so a rebuild that changes the rows shows here."""
-    lines = [l for l in open(HAND, encoding="utf-8") if not l.startswith("#")]
+    more than one, stops the build, so a rebuild that changes the rows shows here.  An
+    entry with `needs` (line ids) waits for John's accept on each of those lines (accepted:
+    the ids accepted in any rulings file, as read, before the line build sets any aside):
+    until then it makes no row and is counted; an add's phrase is checked all the same."""
+    if lines is None:
+        lines = [l for l in open(HAND, encoding="utf-8") if not l.startswith("#")]
     for e in csv.DictReader(lines, delimiter="\t"):
         e = {k: (v or "").replace("\\n", "\n") for k, v in e.items()}   # "\n" in a field: VN's paragraph break
         act, at, match = e["action"], e["line"], e["match"]
+        needs = e.get("needs", "").split()
+        waiting = [n for n in needs if n not in accepted]
+        if waiting and not (act.startswith("add") or act == "insert"):
+            stats["skip: hand fix waiting for John's ruling (needs)"] += 1
+            stats.setdefault("_waiting", []).append((act, at, " ".join(waiting)))
+            continue
         if act.startswith("add") or act == "insert":
             tome = at[:2]
             vn = vn_by_tome[tome]
@@ -1446,6 +1654,12 @@ def hand_fixes(L, vn_by_tome, line_by_id, stats):
             text = vn.sections[sid]["text"]
             if not e["should_read"] and text[o1:o1 + 1] == " ":
                 o1 += 1
+            elif not e["should_read"] and text[o0 - 1:o0] == " ":
+                o0 -= 1          # no space after the words (a paragraph's end): the one before them
+            if waiting:
+                stats["skip: hand fix waiting for John's ruling (needs)"] += 1
+                stats.setdefault("_waiting", []).append((act, at, " ".join(waiting)))
+                continue
             ln = line_by_id[at]
             sec = vn.sections[sid]
             row = {"tome": tome, "vn_part": Path(sec["file"]).stem.replace(".la-en", ""), "vn_file": sec["file"],
@@ -1625,11 +1839,14 @@ def round_trip(rows, vn_by_tome, all_lines, ruled_text, stats):
     pos = {t: {ln["id"]: i for i, ln in enumerate(all_lines[t])} for t in all_lines}
     by_sec = collections.defaultdict(list)
     for r in rows:
-        if r.get("edit"):
+        if r.get("edit") and not r.get("move"):
             sid, o0, o1, new = r["edit"]
             by_sec[(r["tome"], sid)].append((o0, o1, new))
     looked = 0
     for r in rows:
+        if r.get("move"):
+            stats["round trip: move rows, checked by the move check and the line check"] += 1
+            continue
         e = r.get("edit")
         if not e:
             r["review"] = r.get("review") or "round trip: the row has no edit to check"
@@ -1763,6 +1980,10 @@ def row_gate(rows, vn_by_tome, words):
     fault shows the day it appears (row-gate.tsv).  It lists; it removes nothing."""
     out = []
     for r in rows:
+        if r.get("move"):
+            out.append((r["n"], r["print_location"], r["basis"][:30], r["vn_reads"][:80], r["should_read"][:120],
+                        f"move: {r['move'][0]} {r['move'][1]}"))
+            continue
         why = []
         vw = UNIT.findall(vnconv(r["vn_reads"]).replace("*", ""))
         pw = UNIT.findall(vnconv(r["should_read"]))
@@ -1808,7 +2029,77 @@ def section_with(vn_by_tome, phrase):
     return hits
 
 
-def self_test(rows, misprints, vn_by_tome):
+def stops(f):
+    """Does f stop the build?"""
+    try:
+        f()
+    except SystemExit:
+        return True
+    return False
+
+
+class FakeVN:
+    tome = "t0"
+
+    def __init__(self, texts):
+        self.sections = {sid: {"text": t} for sid, t in texts.items()}
+
+
+def self_test(rows, misprints, vn_by_tome, line_by_id):
+    # moves (moves.tsv): the build stops on a cut or a paste point off a paragraph's edge, on
+    # text the target already holds, on an edit across the cut or at its edges or at the paste
+    # point, and on a ruled target line holding none of the move's VN words
+    spec = {"id": "x", "tome": "t0", "cut_from": "## HEAD", "cut_to": "Cc dd.", "paste_after": "Ee ff."}
+    src = "Aa bb.\n\n## HEAD\n\nCc dd."
+    mv = resolve_move(FakeVN({1: src, 2: "Ee ff."}), spec)
+    assert (mv["src"], mv["o0"], mv["o1"], mv["dst"], mv["at"]) == (1, src.index("\n\n##"), len(src), 2, 6)
+    assert stops(lambda: resolve_move(FakeVN({1: "Aa bb. ## HEAD\n\nCc dd.", 2: "Ee ff."}), spec))     # cut mid-paragraph
+    assert stops(lambda: resolve_move(FakeVN({1: src + " Gg.", 2: "Ee ff."}), spec))                  # cut ends mid-paragraph
+    assert stops(lambda: resolve_move(FakeVN({1: src, 2: "Ee ff. Hh."}), spec))                       # paste mid-paragraph
+    assert stops(lambda: resolve_move(FakeVN({1: "Aa bb.", 2: "Ee ff." + src[6:]}), spec))           # already moved
+    o0, o1 = mv["o0"], mv["o1"]
+    assert stops(lambda: check_move_edges([mv], [(1, 3, o0 + 4, "x")]))       # an edit across the cut
+    assert stops(lambda: check_move_edges([mv], [(1, o0 + 4, o1 + 0, "x")]))  # ... ending at its end
+    assert stops(lambda: check_move_edges([mv], [(1, o1 - 1, o1 + 1, "x")]))  # an edit across the cut's end
+    assert stops(lambda: check_move_edges([mv], [(1, o0, o0 + 4, "x")]))      # starting at its start
+    assert stops(lambda: check_move_edges([mv], [(1, o0, o0, "x")]))          # an insertion at the cut's start
+    assert stops(lambda: check_move_edges([mv], [(1, o1, o1, "x")]))          # ... at its end
+    assert stops(lambda: check_move_edges([mv], [(2, 6, 6, "x")]))            # ... at the paste point
+    assert stops(lambda: check_move_edges([mv], [(2, 6, 9, "x")]))            # an edit starting at the paste point
+    assert stops(lambda: check_move_edges([mv], [(2, 4, 6, "x")]))            # ... ending at it
+    assert stops(lambda: check_move_edges([mv], [(2, 4, 8, "x")]))            # ... across it
+    assert not stops(lambda: check_move_edges([mv], [(1, o0 + 4, o0 + 6, "x"), (2, 0, 2, "x"), (1, 0, 2, "x")]))
+    # a ruled target line holding VN words, none of them the move's, stops; one with a word of
+    # the move's does not, and is counted
+    assert stops(lambda: check_ruled_targets([{"id": "a", "move": "x", "toks": [5], "move_toks": []}], {"a": {}}))
+    assert check_ruled_targets([{"id": "a", "move": "x", "toks": [5, 7], "move_toks": [7]}, {"id": "b", "toks": []}],
+                               {"a": {}, "b": {}}) == {"x": [1, 0]}
+    # put_span: a span token the line build already set on a target line ends on one line only
+    # (span 1-3, "aa bb cc"; the line build put 1 and 2 outside the targets and 2 on the wrong
+    # target line too)
+    out_, t0_, t1_ = ({"id": "o", "toks": [1, 2], "ocr": []}, {"id": "t0", "toks": [9], "ocr": ["aa", "bb"]},
+                      {"id": "t1", "toks": [2], "ocr": ["cc"]})
+    assert put_span([out_, t0_, t1_], [t0_, t1_], [1, 2, 3], ["aa", "bb", "cc"]) == ["o"]
+    assert (out_["toks"], t0_["toks"], t1_["toks"], t0_["move_toks"], t1_["move_toks"]) == ([], [1, 2, 9], [3], [1, 2], [3])
+    # a hand fix with `needs` makes no row until John accepts its lines, and one when he has
+    hand = [l for l in open(HAND, encoding="utf-8") if not l.startswith("#")]
+    head, need = hand[0], [l for l in hand[1:] if (next(csv.DictReader([hand[0], l], delimiter="\t")).get("needs") or "").strip()]
+    assert len(need) >= 2, "no hand fix with `needs` to test"
+    ids = {i for l in need for i in next(csv.DictReader([head, l], delimiter="\t"))["needs"].split()}
+    c, Lw = collections.Counter(), Ledger()
+    hand_fixes(Lw, vn_by_tome, line_by_id, c, {}, [head] + need)
+    assert not Lw.rows and c["skip: hand fix waiting for John's ruling (needs)"] == len(need)
+    # ... it gates on the accepts as read (main's `accepted`), so an accept the line build sets
+    # aside later (apply_hang drops a column's foot from `ruled`) still makes the row
+    ruled_ = {i: {"detail": "x"} for i in ids}
+    accepted_ = frozenset(ruled_)
+    ruled_.clear()
+    c, La = collections.Counter(), Ledger()
+    hand_fixes(La, vn_by_tome, line_by_id, c, accepted_, [head] + need)
+    assert len(La.rows) == len(need) and not c["skip: hand fix waiting for John's ruling (needs)"]
+    for r in La.rows:      # a deletion takes one space with it, after the words or else before them
+        sid, e0, e1, new = r["edit"]
+        assert new == "" and vn_by_tome[r["tome"]].sections[sid]["text"][e0:e1] in (" " + r["vn_reads"], r["vn_reads"] + " ")
     # a stale verdict holds when VN's words only moved at the line's edges, away from it
     # (t3 pdf p. 150 R 0, t3 pdf p. 158 R 0), not when its own words moved (t2 pdf p. 370 L 45)
     # or the line's words changed inside (t2 pdf p. 882 L 36, "fulminis. Si" became "ful-")
@@ -1879,7 +2170,11 @@ def self_test(rows, misprints, vn_by_tome):
         for sid, s in vn.sections.items():
             texts[(s["file"], sid)] = s["text"]
     applied, failed = 0, []
+    nwords = lambda: sum(len(UNIT.findall(t)) for t in texts.values())
+    before_moves = None
     for r in rows:
+        if r.get("move") and before_moves is None:
+            before_moves = nwords()
         if not r["find"]:
             failed.append((r["n"], "no find string", r["status"]))
             continue
@@ -1891,6 +2186,24 @@ def self_test(rows, misprints, vn_by_tome):
             continue
         texts[k] = t.replace(r["find"], r["replace"], 1)
         applied += 1
+    # each move: two rows, the last ones; with every row made, the span's first and last
+    # eight words are once in the tome, in the target section, and no word is gained or lost
+    mrows = [r for r in rows if r.get("move")]
+    nm = sum(len(v) for v in MOVES.values())
+    if len(mrows) != 2 * nm or rows[len(rows) - len(mrows):] != mrows:
+        fails.append(f"move rows: {len(mrows)} for {nm} moves, or not last")
+    for r in mrows:
+        if r["move"][0] != "cut":
+            continue
+        mv = next(m for t in MOVES.values() for m in t if m["id"] == r["move"][1])
+        ws = list(re.finditer(r"\S+", r["find"]))
+        tt = {k: v for k, v in texts.items() if k[1] in vn_by_tome[mv["tome"]].sections}
+        for name, ph in (("first", r["find"][ws[0].start():ws[7].end()]), ("last", r["find"][ws[-8].start():ws[-1].end()])):
+            where = [k[1] for k, v in tt.items() for _ in range(count_occ(v, ph))]
+            if where != [mv["dst"]]:
+                fails.append(f"move {mv['id']}: its {name} eight words are in sections {where}, not once in {mv['dst']}")
+    if before_moves is not None and nwords() != before_moves:
+        fails.append(f"the moves change the word count: {before_moves} -> {nwords()}")
     return fails, conv, applied, failed
 
 
@@ -1923,6 +2236,9 @@ def main():
     for lid, (detail, src) in EXTRA.items():
         ruled.setdefault(lid, {"detail": detail, "file": src, "tier": 0})
     print(f"ids ruled (accept, after overrides): {len(ruled)} (+{len(EXTRA)} from HANDOFF-JST.md)")
+    # John's accepts as read, for hand fixes that wait on them (`needs`): the line build may
+    # set a ruled line aside below (apply_hang, excluded pages), and the accept still stands
+    accepted = frozenset(ruled)
 
     recs = [json.loads(l) for l in open(MACHINE, encoding="utf-8")]
     print(f"machine verdicts: {MACHINE.name}: {len(recs)} records")
@@ -1939,10 +2255,11 @@ def main():
     recs = [r for r in recs if r["id"] not in unsure]
     L = Ledger()
     vn_by_tome, mapped = {}, {}
-    unmapped_ruled = []
+    unmapped_ruled, ruled_targets = [], {}
     for tome in ("t1", "t2", "t3"):
         vn_by_tome[tome] = VN(tome)
         mapped[tome] = map_lines(by_tome[tome], vn_by_tome[tome], stats)
+        ruled_targets.update(check_ruled_targets(mapped[tome], ruled))
         unmapped_ruled += [ln["id"] for ln in mapped[tome] if ln["id"] in ruled and ln["unmapped"]]
     words = Words(vn_by_tome)
     reiser_pages()
@@ -1995,17 +2312,36 @@ def main():
                 L.misprints.append(r); noted += 1
                 break
     stats["skip: misprint VN's own note already records (misprint list)"] = noted
-    hand_fixes(L, vn_by_tome, {ln["id"]: ln for t in by_tome.values() for ln in t}, stats)
+    line_by_id = {ln["id"]: ln for t in by_tome.values() for ln in t}
+    hand_fixes(L, vn_by_tome, line_by_id, stats, accepted)
+    moves = [mv for t in ("t1", "t2", "t3") for mv in MOVES[t]]
+    check_move_edges(moves, [r["edit"] for r in L.rows if r.get("edit")])
     rows = sorted(L.rows, key=lambda r: (r["sort"][0], r["sort"][1], r["sort"][2], r["sort"][3], r["sort"][4]))
+    rows += [r for mv in moves for r in move_rows(mv, vn_by_tome[mv["tome"]], line_by_id)]   # numbered last
     for n, r in enumerate(rows, 1):
         r["n"] = n
     round_trip(rows, vn_by_tome, ALL_LINES, {k: v["detail"] for k, v in ruled.items()}, stats)
     # rows the round trip holds stay out of the export until reviewed (held-review.tsv)
     held_rt = [r for r in rows if r.get("review")]
     rows = [r for r in rows if not r.get("review")]
+    check_move_edges(moves, [r["edit"] for r in rows if r.get("edit") and not r.get("move")])   # the round trip widens some
     for n, r in enumerate(rows, 1):
         r["n"] = n
     find_replace(rows, vn_by_tome)
+    mis = sorted(L.misprints, key=lambda r: r["sort"])
+    for n, r in enumerate(mis, 1):
+        r["n"] = n
+        r["find"] = r["replace"] = ""
+    # the self-test before any output is written: a failing ledger (a move whose paste made
+    # no find string, say) leaves the files as they were
+    fails, conv, applied, failed = self_test(rows, mis, vn_by_tome, line_by_id)
+    if fails or failed:
+        for f in failed[:30]:
+            print(f"  edit not applied: row {f[0]}: {f[1]}: {f[2]!r}")
+        for f in fails:
+            print(f"SELF-TEST FAIL: {f}")
+        print(f"self-test: edits applied cleanly to a copy of VN: {applied} of {len(rows)}; nothing written")
+        return 1
     with open(OUT / "held-review.tsv", "w", encoding="utf-8", newline="") as f:
         w = csv.writer(f, delimiter="\t", lineterminator="\n")
         w.writerow(["print_location", "basis", "vn_reads", "should_read", "lines", "why"])
@@ -2013,10 +2349,6 @@ def main():
             w.writerow([str(x).replace("\t", " ").replace("\n", "\\n") for x in
                         (r["print_location"], r["basis"], r["vn_reads"], r["should_read"], " ".join(r.get("lines", [])), r["review"])])
     print(f"held for review (the round trip): {len(held_rt)} -> {OUT / 'held-review.tsv'}")
-    mis = sorted(L.misprints, key=lambda r: r["sort"])
-    for n, r in enumerate(mis, 1):
-        r["n"] = n
-        r["find"] = r["replace"] = ""
 
     OUT.mkdir(parents=True, exist_ok=True)
     for path, rs in ((OUT / "vn-corrections.tsv", rows), (OUT / "vn-emended-misprints.tsv", mis)):
@@ -2035,7 +2367,11 @@ def main():
     (VN_DIR / "scan/work/ledger-edits.json").write_text(json.dumps(
         [{"n": r["n"], "tome": r["tome"], "sid": r["edit"][0], "o0": r["edit"][1], "o1": r["edit"][2],
           "new": r["edit"][3], "lines": r.get("lines", []), "review": r.get("review", ""), "status": r.get("status", "")}
-         for r in rows if r.get("edit")], ensure_ascii=False))
+         for r in rows if r.get("edit") and not r.get("move")], ensure_ascii=False))
+    # the moves, at VN's own offsets, for tome_align.ours_of to splice (kept out of ledger-edits.json,
+    # where the cut would blank its text on the column pages)
+    MOVES_OUT.write_text(json.dumps([{k: mv[k] for k in ("id", "tome", "src", "o0", "o1", "dst", "at", "head", "tail")}
+                                     for mv in moves], ensure_ascii=False, indent=1) + "\n")
     (VN_DIR / "scan/work/ledger-lines.json").write_text(json.dumps(
         {"made_from": str(LINES), "rows": by_line, "footnotes": sorted(FOOTNOTE_IDS)}, ensure_ascii=False))
     with open(VN_DIR / "scan/work/stale-verdicts.jsonl", "w", encoding="utf-8") as f:
@@ -2060,6 +2396,13 @@ def main():
           f"({stats['pieces unmapped']} pieces)")
     print(f"ruled lines with an unmapped VN piece: {len(unmapped_ruled)} {unmapped_ruled[:10]}")
     print(f"ruled lines with no VN words near them: {stats['ruled lines with no VN words near them']} {stats.get('_unplaced', [])[:10]}")
+    print(f"moves: {len(moves)}" + "".join(
+        f"; {mv['id']} cut {mv['src']}[{mv['o0']}:{mv['o1']}] {mv['words']} words -> after {mv['dst']}[{mv['at']}]; "
+        f"anchor {mv['after_line']} confirmed by {LINES.name}; span tokens taken off {len(mv['taken'])} lines outside "
+        f"the target {mv['taken']}; target lines holding VN words: {mv['held']} of {mv['targets']}; "
+        f"ruled target lines: {ruled_targets.get(mv['id'], [0, 0])[0]}, with none of its words: "
+        f"{ruled_targets.get(mv['id'], [0, 0])[1]}" for mv in moves) + f" -> {MOVES_OUT.name}")
+    print(f"hand fixes waiting for John's ruling (needs): {len(stats.get('_waiting', []))} {stats.get('_waiting', [])}")
     print("ledger rows by basis and kind:")
     for (b, k), n in sorted(collections.Counter((r["basis"], r["kind"]) for r in rows).items()):
         print(f"  {n:5d}  {b} / {k}")
@@ -2069,20 +2412,13 @@ def main():
     for k, n in sorted(stats.items()):
         if k.startswith(("skip", "flag", "machine", "ruled lines whose", "round trip")) and not k.startswith("_"):
             print(f"  {n:6d}  {k}")
-    for k in ("_overlap", "_machine_unfound", "_machine_unplaced", "_edge", "_vn_has"):
+    for k in ("_overlap", "_machine_unfound", "_machine_unplaced", "_edge", "_vn_has", "_waiting"):
         if stats.get(k):
             print(f"{k[1:]}: {len(stats[k])}; first: {stats[k][:5]}")
 
     row_gate(rows, vn_by_tome, words)
-    fails, conv, applied, failed = self_test(rows, mis, vn_by_tome)
     print(f"self-test: rows differing only by VN's conventions: {conv}")
     print(f"self-test: edits applied cleanly to a copy of VN: {applied} of {len(rows)}")
-    for f in failed[:30]:
-        print(f"  edit not applied: row {f[0]}: {f[1]}: {f[2]!r}")
-    for f in fails:
-        print(f"SELF-TEST FAIL: {f}")
-    if fails or failed:
-        return 1
     print("self-test passed")
     return 0
 
diff --git a/docs/jst/corrections/hand-fixes.tsv b/docs/jst/corrections/hand-fixes.tsv
index 02a4268ea7..c76fa6c04a 100644
--- a/docs/jst/corrections/hand-fixes.tsv
+++ b/docs/jst/corrections/hand-fixes.tsv
@@ -4,8 +4,9 @@
 # action: drop | should (new should_read) | misprint (to the misprint list) | respan (VN's
 # span and the print's words, for a word VN has in another place) | add / add-misprint
 # (match is a VN phrase, unique in the tome; vn_reads the words in it to change) | insert
-# (match is a VN phrase with ^ where the print's words go).
-action	line	match	vn_reads	should_read	why
+# (match is a VN phrase with ^ where the print's words go).  needs: line ids that must carry John's
+# accept (any rulings file) before the entry makes a row; until then the build counts it as waiting.
+action	line	match	vn_reads	should_read	why	needs
 drop	t3-p0398-R	exThomae			machine join of a half-line kraken misread; VN right
 drop	t2-p0629-L	incompailis			ink incompa-|tibilis; VN right (audit 2e)
 drop	t2-p0221-R	ficiunt ad cuiuscumque rei constitudependent			Tesseract put the column's top line at its foot (audit 2f)
@@ -42,3 +43,5 @@ add	t2-p0545-L-44	ministrantis.\n\nRequiritur ergo, ut instrumentum sit instrume
 drop	t3-p0127-R	MagBañez			John, p05: the ruled line starts "Bañez" because "Mag." ends the line above (ink "refert Mag. | Bañez", 12-10); VN right
 drop	t3-p0262-L	reperiru			p05: the ruled reading "riru" is a misread; ink "repe-|riri" (12-10); VN right
 drop	t3-p0320-L	ARTICULUS			p05: ink has the heading "ARTICULUS II." above "QUOMODO"; VN keeps it as section data (heading_number 2), so its text is right
+add	t1-p0713-L-14	Et illis suppositis loquimur de dependentia rei ab aliquo extrinseco in specificatione sua.	loquimur de dependentia rei ab aliquo extrinseco in specificatione sua.		John, review page 28 (VN errors on the ink): VN adds words the print lacks between L 14 and L 15	t1-p0713-L-14
+add	t1-p0717-L-45	cum non sit in aliqua re afficiendo ipsam, dicitur subiectum	in aliqua re afficiendo ipsam, dicitur		John, review page 28 (VN errors on the ink): VN adds words the print lacks between L 45 and L 46	t1-p0717-L-45
diff --git a/docs/jst/review/column_page.py b/docs/jst/review/column_page.py
index 8dc2075faa..e333d05fdb 100644
--- a/docs/jst/review/column_page.py
+++ b/docs/jst/review/column_page.py
@@ -15,7 +15,9 @@ from pathlib import Path
 ROOT = Path(__file__).resolve().parents[3]
 sys.path.insert(0, str(ROOT / "docs/jst/corrections"))
 sys.path.insert(0, str(ROOT / "docs/jst/compare"))
+sys.path.insert(0, str(ROOT / "docs/jst/review"))
 import build_ledger as B  # noqa: E402
+import tome_align as T  # noqa: E402
 from PIL import Image  # noqa: E402
 
 W = ROOT / "sources/john-of-st-thomas-vetera-novis/scan/work"
@@ -84,43 +86,37 @@ def letters(w):
     return sum(c.isalpha() for c in B.vnconv(w))
 
 
-def align_column(vn, cl, edits, rt, head="", tail=""):
+def align_column(vn, cl, edits, rt, head="", tail="", moves=()):
     """Our text for one column (VN with the edits made), set to its printed lines: {line
     index: [(word, edit state, matched)]}, and the print's words [(word, line index, cut)].
     head: the previous column's last printed word, tail: the next column's first; a word the
     print breaks from one column to the next is joined with them, and only this column's
-    part of it is shown."""
+    part of it is shown.  moves: build_ledger's (tome_align.load_moves); our text follows them."""
     toks = sorted({vn.vt2tok[k] for ln in cl for k in ln["toks"]})
-    # VN's stretch for the column, section by section, one word wider at each end (a word the
-    # print breaks across the column's edge may sit on the neighbouring column)
-    spans = collections.OrderedDict()
-    for t in toks:
-        _, sid, o0, o1 = vn.toks[t]
-        a, b = spans.get(sid, (o0, o1))
-        spans[sid] = (min(a, o0), max(b, o1))
-    sids = list(spans)
-    first, last_ = sids[0], sids[-1]
-    t0 = vn.sections[first]["text"]
-    a, b = spans[first]
-    core = dict(spans)
-    m = list(re.finditer(r"\S+", t0[:a]))
-    spans[first] = (m[-1].start() if m else a, b)
-    t1 = vn.sections[last_]["text"]
-    a, b = spans[last_]
-    m = re.search(r"\S+", t1[b:])
-    spans[last_] = (a, b + m.end() if m else b)
+    # VN's stretch for the column, piece by piece in our order (a move's span after its paste
+    # point), one word wider at each end within its piece (a word the print breaks across the
+    # column's edge may sit on the neighbouring column)
+    sp = T.stretches(vn, toks, T.pieces_of(vn, edits, moves))
+    core = [list(x[:3]) for x in sp]
+    spans = [list(x[:3]) for x in sp]
+    sid, a, b, pa, pb = sp[0]
+    m = list(re.finditer(r"\S+", vn.sections[sid]["text"][pa:a]))
+    spans[0][1] = pa + m[-1].start() if m else a
+    sid, a, b, pa, pb = sp[-1]
+    m = re.search(r"\S+", vn.sections[sid]["text"][b:pb])
+    spans[-1][2] = b + m.end() if m else b
 
     def ours_of(sp):
         out = []
-        for sid, (a, b) in sp.items():
+        for sid, a, b in sp:
             s, tag = corrected(vn, sid, a, b, edits)
             out += words(s, tag)
         return out
     ours = ours_of(spans)
     # how many of our words each extra stretch makes, counted on the whole span (a stretch
     # that cuts through a note makes none, or takes one away)
-    pad_first = max(len(ours) - len(ours_of({**spans, first: (core[first][0], spans[first][1])})), 0)
-    pad_last = max(len(ours) - len(ours_of({**spans, last_: (spans[last_][0], core[last_][1])})), 0)
+    pad_first = max(len(ours) - len(ours_of([[spans[0][0], core[0][1], spans[0][2]]] + spans[1:])), 0)
+    pad_last = max(len(ours) - len(ours_of(spans[:-1] + [[spans[-1][0], spans[-1][1], core[-1][2]]])), 0)
     # the print's words, line by line; a word the print breaks at a line's end is one word
     # here, and remembers where it breaks ("instru-" + "mentis": cut after 6 letters).  Only
     # the next line holds the rest: a line no reader read (kraken's "" for "ponit." on t1
@@ -191,7 +187,7 @@ def main():
     if not cl:
         raise SystemExit(f"no lines for {tome} p. {page} {col}")
     edits = [e for e in json.load(open(W / "ledger-edits.json")) if e["tome"] == tome]
-    by_line, pw = align_column(vn, cl, edits, ruled_text())
+    by_line, pw = align_column(vn, cl, edits, ruled_text(), moves=T.load_moves(tome))
     # the images
     img = Image.open(W / f"john-q/pages/{PAGES[tome]}-p{page:04d}.png").convert("L")
     boxes = [json.loads(l) for l in open(W / "cmp-kraken/lines.jsonl", encoding="utf-8")
diff --git a/docs/jst/review/column_runs.py b/docs/jst/review/column_runs.py
index 43a03054d4..9e08782e31 100644
--- a/docs/jst/review/column_runs.py
+++ b/docs/jst/review/column_runs.py
@@ -14,6 +14,7 @@ from pathlib import Path
 
 sys.path.insert(0, str(Path(__file__).parent))
 import column_page as CP  # noqa: E402
+import tome_align as T  # noqa: E402
 B = CP.B
 
 
@@ -34,6 +35,7 @@ def main():
         vns[tome] = vn
         lines = B.map_lines(by_tome[tome], vn, collections.Counter())
         edits = [e for e in edits_all if e["tome"] == tome]
+        pieces = T.pieces_of(vn, edits, T.load_moves(tome))      # our order: a move's span after its paste point
         cols = collections.defaultdict(list)
         for ln in lines:
             cols[(ln["page"], ln["col"])].append(ln)
@@ -54,13 +56,8 @@ def main():
             if not toks or len(pj) < 20:
                 tally["columns skipped: no VN words or under 20 printed words"] += 1
                 continue
-            spans = collections.OrderedDict()
-            for t in toks:
-                _, sid, o0, o1 = vn.toks[t]
-                a, b = spans.get(sid, (o0, o1))
-                spans[sid] = (min(a, o0), max(b, o1))
             ours = []
-            for sid, (a, b) in spans.items():
+            for sid, a, b, _, _ in T.stretches(vn, toks, pieces):
                 s, tag = CP.corrected(vn, sid, a, b, edits)
                 ours += CP.words(s, tag)
             if not 0.6 <= len(ours) / len(pj) <= 1.6:
diff --git a/docs/jst/review/test_tome_align.py b/docs/jst/review/test_tome_align.py
index 71edd40942..8989fbc18b 100644
--- a/docs/jst/review/test_tome_align.py
+++ b/docs/jst/review/test_tome_align.py
@@ -1,7 +1,7 @@
 """Tests for tome_align.place: our words set on the printed lines by one alignment over the
 whole tome.
 
-    python3 -I docs/jst/review/test_tome_align.py      -> "selftest ok"
+    uv run -q --with pillow python -I docs/jst/review/test_tome_align.py   -> "selftest ok"
 """
 import sys
 from pathlib import Path
@@ -143,6 +143,112 @@ check("29b a dash keeps its line", got == {0: ["speciem,"], 1: ["—", "Sed", "c
 check("30 a number with stop and comma restored", T.edge_numbers("L", ["solutione", "ad"], ["solutione", "ad", "3.,"])
       == ["solutione", "ad", "3.,"])
 
+# a move (build_ledger's ledger-moves.json): a span cut from section A and pasted at the end of
+# section B, with an edit inside it; our words follow the print's order, the edit made and tagged
+class FakeVN:
+    tome = "t0"
+
+    def __init__(self, texts):
+        self.sections = {sid: {"text": t} for sid, t in texts.items()}
+
+
+A = "Aa bb.\n\n## HEAD\n\nCc dd ee."
+vn = FakeVN({1: A, 2: "Ff gg.", 3: "Hh ii."})
+o0, o1 = A.index("\n\n## HEAD"), len(A)
+mv = [{"id": "m", "tome": "t0", "src": 1, "o0": o0, "o1": o1, "dst": 2, "at": len(vn.sections[2]["text"]),
+       "head": A[o0:o0 + 9], "tail": A[o1 - 6:o1]}]
+ed = [{"sid": 1, "o0": A.index("dd"), "o1": A.index("dd") + 2, "new": "DD", "review": ""}]
+got = T.ours_of(vn, ed, mv)
+check("31 move spliced", [w for w, _ in got] == ["Aa", "bb.", "Ff", "gg.", "HEAD", "Cc", "DD", "ee.", "Hh", "ii."]
+      and dict(got)["DD"] == "ok")
+check("31b no move: VN's order", [w for w, _ in T.ours_of(vn, ed, [])]
+      == ["Aa", "bb.", "HEAD", "Cc", "DD", "ee.", "Ff", "gg.", "Hh", "ii."])
+
+
+def stops(f):
+    try:
+        f()
+    except SystemExit:
+        return True
+    return False
+
+
+def ed1(sid, a, b, new="x"):
+    return [{"sid": sid, "o0": a, "o1": b, "new": new, "review": ""}]
+
+
+check("32 an edit across the cut stops", stops(lambda: T.ours_of(vn, ed1(1, A.index("bb"), A.index("HEAD")), mv)))
+vz = FakeVN({1: A + "\n\nZz.", 2: "Ff gg.", 3: "Hh ii."})      # the cut ends a paragraph, not its section
+check("32a an edit across the cut's end stops", stops(lambda: T.ours_of(vz, ed1(1, o1 - 1, o1 + 3), mv)))
+check("32a2 a paragraph after the cut stays", [w for w, _ in T.ours_of(vz, [], mv)]
+      == ["Aa", "bb.", "Zz.", "Ff", "gg.", "HEAD", "Cc", "dd", "ee.", "Hh", "ii."])
+check("32b an insertion at the paste point stops", stops(lambda: T.ours_of(vn, ed1(2, 6, 6, " x"), mv)))
+# a paste point inside its section: an edit that starts at it, ends at it, or crosses it stops
+vp = FakeVN({1: A, 2: "Ff gg.\n\nJj kk.", 3: "Hh ii."})
+mp = [dict(mv[0], at=6)]
+check("32b2 a paste inside a section", [w for w, _ in T.ours_of(vp, ed1(2, 0, 2, "FF"), mp)]
+      == ["Aa", "bb.", "FF", "gg.", "HEAD", "Cc", "dd", "ee.", "Jj", "kk.", "Hh", "ii."])
+check("32b3 an edit starting at the paste point stops", stops(lambda: T.ours_of(vp, ed1(2, 6, 9), mp)))
+check("32b4 an edit ending at the paste point stops", stops(lambda: T.ours_of(vp, ed1(2, 3, 6), mp)))
+check("32b5 an edit across the paste point stops", stops(lambda: T.ours_of(vp, ed1(2, 3, 9), mp)))
+moved = FakeVN({1: A, 2: "Ff gg." + A[o0:], 3: "Hh ii."})       # VN's text already holds the paste
+check("32c text already at the target stops", stops(lambda: T.ours_of(moved, [], mv)))
+gone = FakeVN({1: "Aa bb.", 2: "Ff gg." + A[o0:], 3: "Hh ii."})     # ... or the whole move
+check("32d text no longer at the source stops", stops(lambda: T.ours_of(gone, [], mv)))
+# a stale ledger-moves.json: the span no longer reads as it did at its start or its end, or the
+# cut no longer ends a paragraph
+check("32d2 the span's start changed", stops(lambda: T.ours_of(FakeVN({1: A.replace("HEAD", "HXAD"), 2: "Ff gg."}), [], mv)))
+check("32d3 text added before the cut", stops(lambda: T.ours_of(FakeVN({1: "X" + A, 2: "Ff gg."}), [], mv)))
+check("32d4 the span's end changed", stops(lambda: T.ours_of(FakeVN({1: A.replace("ee.", "EE."), 2: "Ff gg."}), [], mv)))
+check("32d5 the cut no longer ends a paragraph", stops(lambda: T.ours_of(FakeVN({1: A + " Zz.", 2: "Ff gg."}), [], mv)))
+# the target already holds the span as corrected (an edit inside it), or holds its end only
+check("32e the corrected span already at the target", stops(lambda: T.ours_of(
+    FakeVN({1: A, 2: "Ff gg." + A[o0:].replace("dd", "DD")}), [], mv)))
+check("32e2 the span's end already at the target", stops(lambda: T.ours_of(
+    FakeVN({1: A, 2: "Ff gg." + A[o0:].replace("HEAD", "HXAD")}), [], mv)))
+# two moves that share a section stop; two in sections of their own both move
+m2 = {"id": "m2", "tome": "t0", "src": 1, "o0": 0, "o1": 6, "dst": 3, "at": 6, "head": "Aa", "tail": "bb."}
+check("32f two moves from one section stop", stops(lambda: T.ours_of(vn, [], mv + [m2])))
+m2b = {"id": "m2b", "tome": "t0", "src": 3, "o0": 0, "o1": 6, "dst": 2, "at": 6, "head": "Hh", "tail": "ii."}
+check("32f2 two moves into one section stop", stops(lambda: T.ours_of(vn, [], mv + [m2b])))
+C3 = "Hh ii.\n\nJj."
+v4 = FakeVN({1: A, 2: "Ff gg.", 3: C3, 4: "Kk."})
+m3 = {"id": "m3", "tome": "t0", "src": 3, "o0": 6, "o1": len(C3), "dst": 4, "at": 3, "head": "\n\nJj", "tail": "Jj."}
+check("32g two moves, sections of their own", [w for w, _ in T.ours_of(v4, [], mv + [m3])]
+      == ["Aa", "bb.", "Ff", "gg.", "HEAD", "Cc", "dd", "ee.", "Hh", "ii.", "Kk.", "Jj."])
+
+# column_page.align_column (and column_runs, through T.stretches) read a column's VN text in
+# our order: on a column holding the target's last words and then the moved span, the span
+# comes after them, and no word from before the cut is pulled in (t1 pdf p. 564)
+import re  # noqa: E402
+import column_page as CP  # noqa: E402
+
+
+class VNtok(FakeVN):
+    def __init__(self, texts):
+        super().__init__(texts)
+        self.toks = [(None, sid, m.start(), m.end()) for sid, t in texts.items() for m in re.finditer(r"\S+", t)]
+        self.vt2tok = {i: i for i in range(len(self.toks))}
+
+
+S8 = "Aa bb.\n\nKk ll mm."
+v8 = VNtok({1: S8, 2: "Ff gg.", 3: "Hh."})
+m8 = [{"id": "m", "tome": "t0", "src": 1, "o0": 6, "o1": len(S8), "dst": 2, "at": 6, "head": "\n\nKk", "tail": "mm."}]
+cl = [{"id": "a", "toks": [5, 6], "ocr": ["Ff", "gg."]}, {"id": "b", "toks": [2, 3, 4], "ocr": ["Kk", "ll", "mm."]}]
+by_line, _ = CP.align_column(v8, cl, [], {}, moves=m8)
+check("33 a column with moved text: our order", {k: [w for w, _, _ in v] for k, v in by_line.items()}
+      == {0: ["Ff", "gg."], 1: ["Kk", "ll", "mm."]})
+# a column that starts with the span, or ends before the paste point, is widened only within
+# its piece: the word before the cut (printed on its old page) is not pulled in, nor the target's
+# word after the paste point
+by_line, _ = CP.align_column(v8, [{"id": "b", "toks": [2, 3, 4], "ocr": ["bb.", "Kk", "ll", "mm."]}], [], {}, moves=m8)
+check("33c no word from before the cut", [w for w, _, _ in by_line[0]] == ["Kk", "ll", "mm."])
+v9 = VNtok({1: S8, 2: "Ff gg.\n\nJj.", 3: "Hh."})
+by_line, _ = CP.align_column(v9, [{"id": "a", "toks": [5, 6], "ocr": ["Ff", "gg.", "Jj."]}], [], {}, moves=m8)
+check("33d no word from after the paste point", [w for w, _, _ in by_line[0]] == ["Ff", "gg."])
+check("33b stretches in our order", T.stretches(v8, [2, 3, 4, 5, 6], T.pieces_of(v8, [], m8))
+      == [(2, 0, 6, 0, 6), (1, 8, len(S8), 6, len(S8))])
+
 if fails:
     print("FAIL:", *fails, sep="\n  ")
     sys.exit(1)
diff --git a/docs/jst/review/tome_align.py b/docs/jst/review/tome_align.py
index 414bf04420..1b4859da9c 100644
--- a/docs/jst/review/tome_align.py
+++ b/docs/jst/review/tome_align.py
@@ -22,7 +22,7 @@ place() rules:
     lacks, an excluded page, a heading kraken did not read) goes on no line: it is returned
     apart, after the line before it, and the print words of that block go without ours.
 """
-import re, sys
+import json, re, sys
 from pathlib import Path
 
 HERE = Path(__file__).resolve().parent
@@ -125,16 +125,78 @@ def place(ours, plines, breaks=()):
     return by_line, runs
 
 
-def ours_of(vn, edits):
-    """Our words for the whole tome, section by section, as column_page shows them."""
+def load_moves(tome):
+    """build_ledger's moves for a tome (scan/work/ledger-moves.json)."""
     import column_page as CP
+    return [m for m in json.load(open(CP.W / "ledger-moves.json")) if m["tome"] == tome]
+
+
+def pieces_of(vn, edits, moves):
+    """VN's text in our order, [(sid, a, b)]: section by section, with each move's span [o0, o1)
+    taken out of section src and set after offset `at` of section dst.  Stops if two moves
+    share a section; if the span no longer reads as it did (its head and its tail) or no
+    longer ends a paragraph or its section; if dst already holds the span's head or tail
+    (moved already, perhaps as corrected); or if an edit crosses the cut, is an insertion at
+    one of its edges, or starts, ends, or crosses at the paste point."""
+    pieces = {sid: [(sid, 0, len(sec["text"]))] for sid, sec in vn.sections.items()}
+    used = set()
+    for m in moves:
+        src, dst, o0, o1, at = m["src"], m["dst"], m["o0"], m["o1"], m["at"]
+
+        def stop(why):
+            raise SystemExit(f"move {m['id']}: {why}")
+        if src == dst or {src, dst} & used:
+            stop(f"sections {src} and {dst}: another move uses one of them (not supported)")
+        used |= {src, dst}
+        t, d = vn.sections[src]["text"], vn.sections[dst]["text"]
+        span = t[o0:o1]
+        if not span.startswith(m["head"]):
+            stop(f"section {src} at {o0} no longer reads {m['head']!r}")
+        if not span.endswith(m["tail"]):
+            stop(f"section {src} before {o1} no longer reads {m['tail']!r}")
+        if o1 != len(t) and t[o1:o1 + 2] != "\n\n":
+            stop(f"section {src} at {o1} is no longer a paragraph's end")
+        if m["head"].strip() in d or m["tail"].strip() in d:
+            stop(f"section {dst} already holds the moved text")
+        for e in edits:
+            if (e["sid"] == src and (e["o0"] < o0 < e["o1"] or e["o0"] < o1 < e["o1"] or e["o0"] == e["o1"] in (o0, o1))
+                    or e["sid"] == dst and e["o0"] <= at <= e["o1"]):
+                stop(f"an edit at the move's edge: {e}")
+        pieces[src] = [(src, 0, o0), (src, o1, len(t))]
+        pieces[dst] = [(dst, 0, at), (src, o0, o1), (dst, at, len(d))]
+    return [p for sid in vn.sections for p in pieces[sid]]
+
+
+def ours_of(vn, edits, moves=None):
+    """Our words for the whole tome, in our order (pieces_of), as column_page shows them.
+    moves: build_ledger's ledger-moves.json by default; [] for none."""
+    import column_page as CP
+    if moves is None:
+        moves = load_moves(vn.tome)
     out = []
-    for sid, sec in vn.sections.items():
-        s, tag = CP.corrected(vn, sid, 0, len(sec["text"]), edits)
+    for sid, a, b in pieces_of(vn, edits, moves):
+        if a == b:
+            continue
+        s, tag = CP.corrected(vn, sid, a, b, edits)
         out += [(w, st) for w, st in CP.words(s, tag) if w.strip("#")]
     return out
 
 
+def stretches(vn, toks, pieces):
+    """The pieces (pieces_of) that VN tokens (indices into vn.toks: a column's) fall in, in
+    our order, each narrowed to the tokens' stretch: [(sid, a, b, piece's start, piece's end)]."""
+    where = {}
+    for i, (sid, pa, pb) in enumerate(pieces):
+        where.setdefault(sid, []).append((pa, pb, i))
+    got = {}
+    for t in toks:
+        _, sid, o0, o1 = vn.toks[t]
+        i = next(i for pa, pb, i in where[sid] if pa <= o0 < pb)
+        a, b = got.get(i, (o0, o1))
+        got[i] = (min(a, o0), max(b, o1))
+    return [(pieces[i][0], a, b, pieces[i][1], pieces[i][2]) for i, (a, b) in sorted(got.items())]
+
+
 def reading_order(lines):
     """The page's lines in the order the print reads them.  Columns are read in turn (L, then
     R), except where a heading runs across both: its halves stand at one height, each after a
```

## Questions
1. Is each of your eight first-pass findings actually fixed? Name any that is not, with an input that still triggers it.
2. Did a fix introduce a new defect (a check that stops a valid build, a stop that can never fire, outputs still written before a failure on some path, a change in behaviour for builds with no moves)?
3. Is the untested wiring in item 7 correct as written?
Each finding: file and line, a concrete input, the effect. Say "no findings" if none.
