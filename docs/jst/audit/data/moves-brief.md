# Review brief: moving a span of text in the corrections ledger, and rows that wait for a ruling (static read)

FINDINGS ONLY. Do not edit any tracked file. Do not run any script and do not open any data file (the VN text, scan/work, or rulings files): everything you need is the code diff below plus reading the code files it touches. Reply with your findings.

## Context
`docs/jst/corrections/build_ledger.py` makes find/replace rows that correct a Latin text (VN, held in sections with ids) against a printed edition, from an editor's rulings. Two new things:
1. **A move.** VN puts the Categories chapter summaries for chapters 5-9 at the end of section 11000; the print has them later, after section 11012 ends. The editor ruled our text follows the print's order. `docs/jst/corrections/moves.tsv` has one row: cut a span (keyed by VN phrases unique in the tome) and paste it at the end of section 11012. In the ledger: `place_moves` (end of map_lines) takes the span's words off the printed lines they were placed on and sets them on the target lines (pp. 564-565), so rulings there make rows; the cut and paste become two rows numbered last, the paste carrying the span as already corrected by other rows; the round trip skips and counts them; `scan/work/ledger-moves.json` lets `docs/jst/review/tome_align.py` `ours_of` splice the span in when it builds our text. The build must stop if: cut or paste is off a paragraph boundary, an edit crosses the cut or touches its edges or inserts at either end or at the paste point, the moved text is already at the target, or a ruled target line has no VN words.
2. **Rows that wait.** `hand-fixes.tsv` gets a `needs` column: a row naming a line id is applied only when the editor's ruling file accepts that line; otherwise it is counted as waiting. Two such rows delete words VN inserted between printed lines (t1 pdf pp. 713, 717).

Measured results (the implementer's, rechecked by the orchestrator): all 2,222 edits apply to a copy of VN; held rows unchanged at 27; a second build changes nothing; the span's first and last 8 words occur once, in 11012, not in 11000; the line check's runs of unplaced words fell 14 -> 10, status changed only on pp. 518, 564, 565; 164 of 177 target lines read the same as the print.

## The diff
```
diff --git a/docs/jst/corrections/build_ledger.py b/docs/jst/corrections/build_ledger.py
index e6c87e6134..83e843cb46 100644
--- a/docs/jst/corrections/build_ledger.py
+++ b/docs/jst/corrections/build_ledger.py
@@ -493,9 +493,169 @@ def map_lines(lines, vn, stats):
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
+    and the target section does not already hold the text."""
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
+    if t[o0:o1].strip() in d:
+        stop(f"the target section {dst} already holds the text")
+    return {"id": m["id"], "tome": vn.tome, "src": src, "o0": o0, "o1": o1, "dst": dst, "at": at, "head": t[o0:o0 + 60]}
+
+
+def check_move_edges(moves, edits):
+    """Stop on an edit (sid, o0, o1, new) that crosses a move's cut, starts at its start or
+    ends at its end, or is an insertion at either end or at the paste point: corrected text
+    would widen it into both pieces, or set its words on the wrong side of a seam."""
+    for mv in moves:
+        a, b = mv["o0"], mv["o1"]
+        for e in edits:
+            sid, e0, e1 = e[:3]
+            if sid == mv["src"] and (e0 < a < e1 or e0 < b < e1 or e0 == a or e1 == b) \
+                    or sid == mv["dst"] and e0 == e1 == mv["at"]:
+                raise SystemExit(f"move {mv['id']}: an edit crosses or touches its edge: {e[:3]}")
+
+
+def check_ruled_targets(lines, ruled):
+    """Stop on a ruled line among a move's target lines that holds no VN words: compare_tome
+    would make no row of John's ruling, and say so only in a count."""
+    bad = [ln["id"] for ln in lines if ln.get("move") and ln["id"] in ruled and not ln["toks"]]
+    if bad:
+        raise SystemExit(f"ruled lines a move's text should be on hold no VN words: {bad}")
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
+    print's order).  The span's VN tokens come off every line outside the move's target
+    lines and go onto them, aligned with the print's words there (C.opcodes): a VN word goes
+    to its print partner's line, a run in a replaced block by its place in the run, and a
+    VN word with no partner to the line of the word before it.  No text changes here: this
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
+        tset = {id(ln) for ln in targets}
+        sset, taken = set(span), []
+        for ln in lines:
+            if id(ln) in tset or not sset & set(ln["toks"]):
+                continue
+            taken.append(ln["id"])
+            for f in ("toks", "edge_toks", "nobox_toks"):
+                if f in ln:
+                    ln[f] = [k for k in ln[f] if k not in sset]
+        pw = []                                       # the print's words: (fold, target index), halves joined
+        for ti, ln in enumerate(targets):
+            for w in ln["ocr"]:
+                f = C.fold(w)
+                if not f:
+                    continue
+                if pw and pw[-1][2] and ti > pw[-1][1]:
+                    pw[-1] = (pw[-1][0] + f, pw[-1][1], False)
+                else:
+                    pw.append((f, ti, w.endswith("-")))
+        line_of, prev = [], 0
+        for tag, i1, i2, j1, j2 in C.opcodes([vn.vt[k][0] for k in span], [x[0] for x in pw]):
+            for i in range(i1, i2):
+                if tag == "equal":
+                    prev = pw[j1 + i - i1][1]
+                elif tag == "replace":
+                    prev = pw[j1 + ((i - i1) * (j2 - j1)) // (i2 - i1)][1]
+                line_of.append(prev)
+        for k, ti in zip(span, line_of):
+            targets[ti]["toks"].append(k)
+        for ln in targets:
+            ln["toks"].sort()
+            ln["move"] = m["id"]
+        mv.update(words=len(span), taken=taken, targets=len(targets), held=sum(bool(ln["toks"]) for ln in targets),
+                  after_line=m["after_line"], why=m["why"])
+        MOVES[vn.tome].append(mv)
+        stats["move: span tokens taken off lines outside the target"] += len(taken)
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
@@ -1357,7 +1517,7 @@ def count_occ(s, sub):
 def find_replace(rows, vn_by_tome):
     """For each row, a find string unique in its section's current text and its
     replacement; edits in one section are applied in row order."""
-    cur, applied = {}, collections.defaultdict(list)
+    cur, applied, moved = {}, collections.defaultdict(list), {}
     for r in rows:
         r["find"], r["replace"] = "", ""
         if not r.get("edit"):
@@ -1367,6 +1527,22 @@ def find_replace(rows, vn_by_tome):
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
@@ -1411,13 +1587,23 @@ def find_replace(rows, vn_by_tome):
 
 # ---------------- hand fixes ----------------
 
-def hand_fixes(L, vn_by_tome, line_by_id, stats):
+def hand_fixes(L, vn_by_tome, line_by_id, stats, ruled, lines=None):
     """Apply hand-fixes.tsv: rows no rule gets right.  An entry that matches no row, or
-    more than one, stops the build, so a rebuild that changes the rows shows here."""
-    lines = [l for l in open(HAND, encoding="utf-8") if not l.startswith("#")]
+    more than one, stops the build, so a rebuild that changes the rows shows here.  An
+    entry with `needs` (line ids) waits for John's accept on each of those lines (in any
+    rulings file): until then it makes no row and is counted; an add's phrase is checked
+    all the same."""
+    if lines is None:
+        lines = [l for l in open(HAND, encoding="utf-8") if not l.startswith("#")]
     for e in csv.DictReader(lines, delimiter="\t"):
         e = {k: (v or "").replace("\\n", "\n") for k, v in e.items()}   # "\n" in a field: VN's paragraph break
         act, at, match = e["action"], e["line"], e["match"]
+        needs = e.get("needs", "").split()
+        waiting = [n for n in needs if n not in ruled]
+        if waiting and not (act.startswith("add") or act == "insert"):
+            stats["skip: hand fix waiting for John's ruling (needs)"] += 1
+            stats.setdefault("_waiting", []).append((act, at, " ".join(waiting)))
+            continue
         if act.startswith("add") or act == "insert":
             tome = at[:2]
             vn = vn_by_tome[tome]
@@ -1446,6 +1632,12 @@ def hand_fixes(L, vn_by_tome, line_by_id, stats):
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
@@ -1625,11 +1817,14 @@ def round_trip(rows, vn_by_tome, all_lines, ruled_text, stats):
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
@@ -1763,6 +1958,10 @@ def row_gate(rows, vn_by_tome, words):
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
@@ -1808,7 +2007,59 @@ def section_with(vn_by_tome, phrase):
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
+    # point, and on a ruled target line holding no VN words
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
+    assert stops(lambda: check_move_edges([mv], [(1, o0, o0 + 4, "x")]))      # starting at its start
+    assert stops(lambda: check_move_edges([mv], [(1, o0, o0, "x")]))          # an insertion at the cut's start
+    assert stops(lambda: check_move_edges([mv], [(1, o1, o1, "x")]))          # ... at its end
+    assert stops(lambda: check_move_edges([mv], [(2, 6, 6, "x")]))            # ... at the paste point
+    assert not stops(lambda: check_move_edges([mv], [(1, o0 + 4, o0 + 6, "x"), (2, 0, 2, "x"), (1, 0, 2, "x")]))
+    assert stops(lambda: check_ruled_targets([{"id": "a", "move": "x", "toks": []}], {"a": {}}))
+    assert not stops(lambda: check_ruled_targets([{"id": "a", "move": "x", "toks": [5]}, {"id": "b", "toks": []}],
+                                                 {"a": {}, "b": {}}))
+    # a hand fix with `needs` makes no row until John accepts its lines, and one when he has
+    hand = [l for l in open(HAND, encoding="utf-8") if not l.startswith("#")]
+    head, need = hand[0], [l for l in hand[1:] if (next(csv.DictReader([hand[0], l], delimiter="\t")).get("needs") or "").strip()]
+    assert len(need) >= 2, "no hand fix with `needs` to test"
+    ids = {i for l in need for i in next(csv.DictReader([head, l], delimiter="\t"))["needs"].split()}
+    c, Lw = collections.Counter(), Ledger()
+    hand_fixes(Lw, vn_by_tome, line_by_id, c, {}, [head] + need)
+    assert not Lw.rows and c["skip: hand fix waiting for John's ruling (needs)"] == len(need)
+    c, La = collections.Counter(), Ledger()
+    hand_fixes(La, vn_by_tome, line_by_id, c, {i: {"detail": "x"} for i in ids}, [head] + need)
+    assert len(La.rows) == len(need) and not c["skip: hand fix waiting for John's ruling (needs)"]
+    for r in La.rows:      # a deletion takes one space with it, after the words or else before them
+        sid, e0, e1, new = r["edit"]
+        assert new == "" and vn_by_tome[r["tome"]].sections[sid]["text"][e0:e1] in (" " + r["vn_reads"], r["vn_reads"] + " ")
     # a stale verdict holds when VN's words only moved at the line's edges, away from it
     # (t3 pdf p. 150 R 0, t3 pdf p. 158 R 0), not when its own words moved (t2 pdf p. 370 L 45)
     # or the line's words changed inside (t2 pdf p. 882 L 36, "fulminis. Si" became "ful-")
@@ -1879,7 +2130,11 @@ def self_test(rows, misprints, vn_by_tome):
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
@@ -1891,6 +2146,24 @@ def self_test(rows, misprints, vn_by_tome):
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
 
 
@@ -1943,6 +2216,7 @@ def main():
     for tome in ("t1", "t2", "t3"):
         vn_by_tome[tome] = VN(tome)
         mapped[tome] = map_lines(by_tome[tome], vn_by_tome[tome], stats)
+        check_ruled_targets(mapped[tome], ruled)
         unmapped_ruled += [ln["id"] for ln in mapped[tome] if ln["id"] in ruled and ln["unmapped"]]
     words = Words(vn_by_tome)
     reiser_pages()
@@ -1995,14 +2269,19 @@ def main():
                 L.misprints.append(r); noted += 1
                 break
     stats["skip: misprint VN's own note already records (misprint list)"] = noted
-    hand_fixes(L, vn_by_tome, {ln["id"]: ln for t in by_tome.values() for ln in t}, stats)
+    line_by_id = {ln["id"]: ln for t in by_tome.values() for ln in t}
+    hand_fixes(L, vn_by_tome, line_by_id, stats, ruled)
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
@@ -2035,7 +2314,11 @@ def main():
     (VN_DIR / "scan/work/ledger-edits.json").write_text(json.dumps(
         [{"n": r["n"], "tome": r["tome"], "sid": r["edit"][0], "o0": r["edit"][1], "o1": r["edit"][2],
           "new": r["edit"][3], "lines": r.get("lines", []), "review": r.get("review", ""), "status": r.get("status", "")}
-         for r in rows if r.get("edit")], ensure_ascii=False))
+         for r in rows if r.get("edit") and not r.get("move")], ensure_ascii=False))
+    # the moves, at VN's own offsets, for tome_align.ours_of to splice (kept out of ledger-edits.json,
+    # where the cut would blank its text on the column pages)
+    MOVES_OUT.write_text(json.dumps([{k: mv[k] for k in ("id", "tome", "src", "o0", "o1", "dst", "at", "head")}
+                                     for mv in moves], ensure_ascii=False, indent=1) + "\n")
     (VN_DIR / "scan/work/ledger-lines.json").write_text(json.dumps(
         {"made_from": str(LINES), "rows": by_line, "footnotes": sorted(FOOTNOTE_IDS)}, ensure_ascii=False))
     with open(VN_DIR / "scan/work/stale-verdicts.jsonl", "w", encoding="utf-8") as f:
@@ -2060,6 +2343,12 @@ def main():
           f"({stats['pieces unmapped']} pieces)")
     print(f"ruled lines with an unmapped VN piece: {len(unmapped_ruled)} {unmapped_ruled[:10]}")
     print(f"ruled lines with no VN words near them: {stats['ruled lines with no VN words near them']} {stats.get('_unplaced', [])[:10]}")
+    print(f"moves: {len(moves)}" + "".join(
+        f"; {mv['id']} cut {mv['src']}[{mv['o0']}:{mv['o1']}] {mv['words']} words -> after {mv['dst']}[{mv['at']}]; "
+        f"anchor {mv['after_line']} confirmed by {LINES.name}; span tokens taken off {len(mv['taken'])} lines outside "
+        f"the target {mv['taken']}; target lines holding VN words: {mv['held']} of {mv['targets']}; "
+        f"ruled target lines with none: 0" for mv in moves) + f" -> {MOVES_OUT.name}")
+    print(f"hand fixes waiting for John's ruling (needs): {len(stats.get('_waiting', []))} {stats.get('_waiting', [])}")
     print("ledger rows by basis and kind:")
     for (b, k), n in sorted(collections.Counter((r["basis"], r["kind"]) for r in rows).items()):
         print(f"  {n:5d}  {b} / {k}")
@@ -2069,12 +2358,12 @@ def main():
     for k, n in sorted(stats.items()):
         if k.startswith(("skip", "flag", "machine", "ruled lines whose", "round trip")) and not k.startswith("_"):
             print(f"  {n:6d}  {k}")
-    for k in ("_overlap", "_machine_unfound", "_machine_unplaced", "_edge", "_vn_has"):
+    for k in ("_overlap", "_machine_unfound", "_machine_unplaced", "_edge", "_vn_has", "_waiting"):
         if stats.get(k):
             print(f"{k[1:]}: {len(stats[k])}; first: {stats[k][:5]}")
 
     row_gate(rows, vn_by_tome, words)
-    fails, conv, applied, failed = self_test(rows, mis, vn_by_tome)
+    fails, conv, applied, failed = self_test(rows, mis, vn_by_tome, line_by_id)
     print(f"self-test: rows differing only by VN's conventions: {conv}")
     print(f"self-test: edits applied cleanly to a copy of VN: {applied} of {len(rows)}")
     for f in failed[:30]:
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
diff --git a/docs/jst/review/test_tome_align.py b/docs/jst/review/test_tome_align.py
index 71edd40942..ca543d7895 100644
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
@@ -143,6 +143,45 @@ check("29b a dash keeps its line", got == {0: ["speciem,"], 1: ["—", "Sed", "c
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
+o0 = A.index("\n\n## HEAD")
+mv = [{"id": "m", "tome": "t0", "src": 1, "o0": o0, "o1": len(A), "dst": 2, "at": len(vn.sections[2]["text"]),
+       "head": A[o0:o0 + 9]}]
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
+check("32 an edit across the cut stops", stops(lambda: T.ours_of(
+    vn, [{"sid": 1, "o0": A.index("bb"), "o1": A.index("HEAD"), "new": "x", "review": ""}], mv)))
+check("32b an insertion at the paste point stops", stops(lambda: T.ours_of(
+    vn, [{"sid": 2, "o0": 6, "o1": 6, "new": " x", "review": ""}], mv)))
+moved = FakeVN({1: A, 2: "Ff gg." + A[o0:], 3: "Hh ii."})       # VN's text already holds the paste
+check("32c text already at the target stops", stops(lambda: T.ours_of(moved, [], mv)))
+gone = FakeVN({1: "Aa bb.", 2: "Ff gg." + A[o0:], 3: "Hh ii."})     # ... or the whole move
+check("32d text no longer at the source stops", stops(lambda: T.ours_of(gone, [], mv)))
+
 if fails:
     print("FAIL:", *fails, sep="\n  ")
     sys.exit(1)
diff --git a/docs/jst/review/tome_align.py b/docs/jst/review/tome_align.py
index 414bf04420..44173a6ae5 100644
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
@@ -125,13 +125,37 @@ def place(ours, plines, breaks=()):
     return by_line, runs
 
 
-def ours_of(vn, edits):
-    """Our words for the whole tome, section by section, as column_page shows them."""
+def ours_of(vn, edits, moves=None):
+    """Our words for the whole tome, section by section, as column_page shows them.  A move
+    (build_ledger's ledger-moves.json, the default; [] for none) takes VN's text [o0, o1) out
+    of section src and sets it, as corrected, after offset `at` of section dst.  It stops if
+    the span no longer starts with its head, if dst already holds the span, or if an edit
+    crosses the cut or is an insertion at one of its edges or at the paste point."""
     import column_page as CP
+    if moves is None:
+        moves = [m for m in json.load(open(CP.W / "ledger-moves.json")) if m["tome"] == vn.tome]
+    pieces = {sid: [(sid, 0, len(sec["text"]))] for sid, sec in vn.sections.items()}
+    for m in moves:
+        src, dst, o0, o1, at = m["src"], m["dst"], m["o0"], m["o1"], m["at"]
+        span = vn.sections[src]["text"][o0:o1]
+        if not span.startswith(m["head"]):
+            raise SystemExit(f"move {m['id']}: section {src} at {o0} no longer reads {m['head']!r}")
+        if span.strip() in vn.sections[dst]["text"]:
+            raise SystemExit(f"move {m['id']}: section {dst} already holds the moved text")
+        for e in edits:
+            if (e["sid"] == src and (e["o0"] < o0 < e["o1"] or e["o0"] < o1 < e["o1"] or e["o0"] == e["o1"] in (o0, o1))
+                    or e["sid"] == dst and e["o0"] == e["o1"] == at):
+                raise SystemExit(f"move {m['id']}: an edit at the move's edge: {e}")
+        n = len(vn.sections[src]["text"])
+        pieces[src] = [(src, 0, o0), (src, o1, n)]
+        pieces[dst] = [(dst, 0, at), (src, o0, o1), (dst, at, len(vn.sections[dst]["text"]))]
     out = []
-    for sid, sec in vn.sections.items():
-        s, tag = CP.corrected(vn, sid, 0, len(sec["text"]), edits)
-        out += [(w, st) for w, st in CP.words(s, tag) if w.strip("#")]
+    for sid in vn.sections:
+        for s_, a, b in pieces[sid]:
+            if a == b:
+                continue
+            s, tag = CP.corrected(vn, s_, a, b, edits)
+            out += [(w, st) for w, st in CP.words(s, tag) if w.strip("#")]
     return out
 
 
--- new file docs/jst/corrections/moves.tsv
# Moves: VN text the print has in another place.  build_ledger.py cuts VN's text from the paragraph
# break before cut_from to cut_to's end and sets it after paste_after (two rows, numbered last); the
# span's VN words go on target_lines for the rulings there.  Each phrase must be once in the tome, the
# cut and the paste point must fall at paragraph edges, and after_line must hold paste_after's last
# word in the line build, or the build stops.  Design: docs/jst/audit/data/moves-design.md.
id	tome	cut_from	cut_to	paste_after	after_line	target_lines	why
cat-summa-5-9	t1	## SUMMA TEXTUS ARISTOTELIS DE PRAEDICAMENTIS	Quando, ut esse in tali vel tali tempore.	quae ex dictis manet probata.	t1-p0564-R-09	t1-p0564-L-10..L-45 t1-p0564-R-10..R-43 t1-p0565-L-00..L-52 t1-p0565-R-00..R-53	John 12-11 (plan page, step 6): the Summa of Categories cap. 5-9 follows q. 14, as in the print
```

## Questions
1. Can the move be applied twice, or not at all, while every check passes (e.g. ours_of splicing when the ledger already pasted, a stale ledger-moves.json, the VN file one day already having the move)?
2. Can a correction row inside the span be lost, applied at the old place, or applied twice? Can text at the cut's or paste's edges be dropped or duplicated (whitespace, paragraph breaks, footnote markers)?
3. Is any of the new stop conditions unreachable, or checked against something that compares a thing to itself (so it is green forever)? Do the self-test cases really fail when the guarded code is removed?
4. `needs` gating: can a waiting row be applied without the ruling (e.g. a flagged or rejected ruling counted as accepted), or an accepted one skipped? Are rows without `needs` unchanged in behaviour?
5. Anything else in the diff that changes behaviour outside the move and the two waiting rows.
Each finding: file and line, a concrete input, the effect. Say "no findings" if none.
