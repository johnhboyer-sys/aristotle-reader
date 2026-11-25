"""The I.3 rulings page: each finding of review-i3-redo.md, sentence by sentence,
with John's current reading beside the proposed one.

  python3 -I rulings/build.py [snapshot]   # default john-snap-3; writes rulings/page.html

Every item lists, for each unit it touches, the proposed {lit, loose, sup}
(English word indices into i3.json). The same items drive the database writes
once John has ruled (rulings/apply.py, to come), so they must be exact.
"""
import json, re, sys, runpy, io, contextlib
from pathlib import Path

HERE = Path(__file__).parent
T3 = HERE.parent
SNAP = sys.argv[1] if len(sys.argv) > 1 else "john-snap-5"
sys.argv = ["x", "--all", f"--db={SNAP}"]
with contextlib.redirect_stdout(io.StringIO()):
    R = runpy.run_path(str(T3 / "score_i3.py"))
d = R["d"]; W = d["words"]; form = dict(d["greek"]); order = R["order"]; pos = R["pos"]
glit, gloose, gsup = R["glit"], R["gloose"], R["gsup"]
cur_unit = {k: u for u in R["units"] for k in u}

# English sentences (word index ranges) and Greek sentences (first, last token)
ESENT = [(0, 15), (16, 38), (39, 68), (69, 89), (90, 101), (102, 164), (165, 177), (178, 204), (205, 226),
         (227, 243), (244, 273), (274, 288), (289, 313), (314, 339), (340, 352), (353, 376), (377, 394),
         (395, 415), (416, 437)]
GSENT = [("b11.7", "b12.6"), ("b12.7", "b14.3"), ("b14.4", "b16.8"), ("b16.9", "b18.2"), ("b18.3", "b19.4"),
         ("b19.5", "b22.3"), ("b22.4", "b23.5"), ("b23.6", "b25.7"), ("b25.8", "b27.3"), ("b27.4", "b28.7"),
         ("b28.8", "a1.10"), ("a2.0", "a3.0"), ("a3.1", "a4.3"), ("a4.4", "a6.2"), ("a6.3", "a7.2"),
         ("a7.3", "a8.7"), ("a8.8", "a9.6"), ("a10.0", "a11.6"), ("a11.7", "a13.0")]

def T(lit=(), loose=(), sup=()):
    return {"lit": sorted(lit), "loose": sorted(loose), "sup": sorted(sup)}
NONE = T()
r = lambda a, b: range(a, b + 1)

# (sentence, kind, note, [(tokens, proposed)])
ITEMS = [
 # 1
 (1, "Your rule", "διασαφηθείη is 3rd person, so “it” spells out the ending (like γινώσκει “he”): Literal. “Achieves” is the frame for a passive verb: Loose.",
  [(["b12.6"], T([6, 8], [7]))]),
 (1, "Not in the Greek", "ἂν with the optative is potential, “would”. Ostwald firms it to a future.",
  [(["b11.9"], T([], [2]))]),
 (1, "Join", "Preposition and object as one unit. κατά is “in accordance with”, so “within the limits of” is Ostwald's paraphrase.",
  [(["b12.2", "b12.3", "b12.4", "b12.5"], T([13, 14, 15], r(9, 12)))]),
 # 2
 (2, "Greek misread", "λόγοι are the discussions: “the treatment” is Literal, “of … subjects” is Ostwald's. The unit takes ἐν and ἅπασι with it, so “the treatment of” is no longer claimed twice.",
  [(["b13.3", "b13.4", "b13.5", "b13.6"], T([21, 22, 23, 25], [24, 26], [36]))]),
 (2, "Greek misread", "οὐδ' carries the negation that “any more than” exists to express. Join ὥσπερ οὐδ'; the English is an idiom for it, so Loose.",
  [(["b13.8", "b14.0"], T([], [28, 29, 30]))]),
 (2, "Join", "Preposition and object as one unit.",
  [(["b14.1", "b14.2", "b14.3"], T([35, 37, 38]))]),
 # 3
 (3, "Greek misread", "Here δοκεῖν means “seem”, and its subject is τὰ καλὰ καὶ τὰ δίκαια: “so that they seem to exist by convention only”. Ostwald recasts it as “some people believe that”: Loose. (I framed this one wrongly yesterday.)",
  [(["b16.2"], T([], [56, 57, 58, 59]))]),
 (3, "Same pattern", "ἔχει is “has”; “present” is another verb. Loose, as συμβαίνειν → “bring” already is.",
  [(["b15.6"], T([], [49]))]),
 # 4
 (4, "Greek misread", "πολλοῖς is masculine: the many people the goods harm (“harms befall many from them”). “In … cases” recasts it: “many” Literal, “in … cases” Loose.",
  [(["b17.8"], T([83], [82, 84]))]),
 (4, "Same pattern", "ἔχει is “has”; “presents” is another verb. Loose.",
  [(["b17.3"], T([], [75]))]),
 # 5
 (5, "Same pattern", "τινες is masculine, “some people”: “men” is the noun it means. Literal, as with ὁ νέος “a young man”.",
  [(["b18.5"], T([94]))]),
 (5, "Join", "Preposition and object as one unit.",
  [(["b18.7", "b19.0"], T([96, 97]))]),
 (5, "Join", "Preposition and object as one unit.",
  [(["b19.3", "b19.4"], T([100, 101]))]),
 # 6
 (6, "Your rule", "ἀγαπητόν has no person; “we” is added (its subject is the “us” that λέγοντας agrees with): Supplied. “Must be satisfied” is what ἀγαπητόν means: Literal.",
  [(["b19.5"], T([120, 121, 122], [], [119]))]),
 (6, "Join", "περὶ τοιούτων as one unit: “of such” Literal, “subjects” Supplied. “In” goes with “a discussion”, Ostwald's noun for the participle.",
  [(["b19.7", "b19.8"], T([106, 107], [], [108])), (["b20.3"], T([104, 105], [103]))]),
 (6, "Not linked", "“A basis” had no Greek. Join ἐκ τοιούτων: “from … of this kind” Literal, “a basis” Supplied (the noun the Greek leaves understood), “which has to start” Loose.",
  [(["b20.1", "b20.2"], T([113, 116, 117, 118], [109, 110, 111, 112], [114, 115]))]),
 (6, "Linked twice", "“With a … sketch” was Loose under παχυλῶς and Literal under τύπῳ. Give it all to τύπῳ: LSJ has τύπῳ “in outline, in general”, citing this line, so “with a general sketch” is Literal. παχυλῶς keeps “rough”.",
  [(["b20.4"], T([129])), (["b20.6"], T([127, 128, 131, 132]))]),
 (6, "Not linked", "“And” in “the subject and the basis” is καὶ b21.7.",
  [(["b21.7"], T([136]))]),
 (6, "Linked twice", "“Consist of” is one frame serving both phrases, like “Problems of”: Loose on both. “Matters that” is τῶν, “the things”: Literal. “The subject” and “the basis” turn prepositions into nouns: Loose. “That” leaves ὡς ἐπὶ τὸ πολύ.",
  [(["b21.1", "b21.2"], T([144, 145], [134, 135, 142, 143])),
   (["b21.8", "b21.9"], T([], [137, 138, 142, 143])),
   (["b21.3", "b21.4", "b21.5", "b21.6"], T(r(149, 152), [146, 147, 148, 153, 154, 155]))]),
 (6, "Not linked", "“When” turns λέγοντας into a clause: Loose. “Of a” (“the basis of a discussion”) moves here from ἐκ τοιούτων.",
  [(["b22.0"], T([141], [133, 139, 140]))]),
 (6, "Linked twice", "“Be” was Loose under τοιαῦτα and Supplied under συμπεραίνεσθαι. It stays Supplied with “must”.",
  [(["b22.1"], T(r(161, 164)))]),
 # 7
 (7, "Greek misread", "τὸν is τρόπον's article, so the three words are one unit. “In the same” Literal; τρόπος is “way”, so “spirit” is Loose.",
  [(["b22.4", "b22.5", "b22.7"], T([174, 175, 176], [177]))]),
 (7, "Same pattern", "ἕκαστα is “each”; “various” is not. Loose.",
  [(["b23.3"], T([], [166]))]),
 # 8
 (8, "Greek misread", "ἐπὶ governs τοσοῦτον, not ἐπιζητεῖν: ἐπὶ τοσοῦτον … ἐφ' ὅσον, “to such a degree … as”. Split it from the verb and join it to τοσοῦτον.",
  [(["b24.5"], T([185, 186])), (["b24.2", "b24.3"], T([187, 188], [189]))]),
 (8, "Join", "Preposition and object as one unit.",
  [(["b24.6", "b24.7", "b25.0"], T([191, 192, 193], [], [194, 195]))]),
 (8, "Not in the Greek", "ἐφ' ὅσον is “to the extent that”; “which” recasts it as a plain relative. Loose.",
  [(["b25.1", "b25.2"], T([], [196]))]),
 (8, "Same pattern", "“At hand” adds sense rather than naming something the Greek leaves understood. Loose.",
  [(["b25.4", "b25.5"], T([199, 200, 201], [202, 203]))]),
 # 9
 (9, "Not in the Greek", "Nothing in the Greek says “strict”, as nothing says “foolish”. Loose.",
  [(["b27.2"], T([223], [222]))]),
 # 10
 (10, "Not in the Greek", "κρίνει is “judges”; the Greek has no “can”. Loose.",
  [(["b27.6"], T([230], [229]))]),
 (10, "Same pattern", "ἕκαστος is masculine, “each person”: “man” is the noun it means. Literal.",
  [(["b27.4"], T([227, 228]))]),
 # 11
 (11, "Join", "Preposition and object as one unit (καθ' ends line 28, ἕκαστον starts a1).",
  [(["b28.8", "a1.0"], T([248, 249, 250], [], [251]))]),
 (11, "Linked twice", "The third “a good judge” was Supplied under ἀγαθὸς κριτής and Loose under ὁ πεπαιδευμένος. Keep it Supplied only.",
  [(["a1.7", "a1.10"], T([266, 267, 268, 269, 270, 273]))]),
 # 13
 (13, "Your rule", "ἄπειρος is an adjective, with no person: “he” is Supplied. “Has” recasts the adjective: Loose.",
  [(["a3.1"], T([292, 293], [291], [290]))]),
 (13, "Greek misread", "“These” in “these actions form the basis” is τούτων: Literal. Only “actions” is Supplied. “The basis” turns ἐκ into a noun: Loose.",
  [(["a3.3", "a3.7"], T([294, 295, 296], [], [304])), (["a3.11", "a4.0"], T([303], [305, 306, 307]))]),
 (13, "Same pattern", "“Subject matter” turns περί into a noun: Loose. “Form” is one frame serving both phrases, so both hold it, and οἱ λόγοι lets it go.",
  [(["a4.2", "a4.3"], T([], [305, 309, 310])), (["a3.8", "a3.9"], T([312, 313], [311]))]),
 (13, "Same pattern", "κατά is “pertaining to”: “which … demands of him” is Ostwald's. Only “life” is Literal.",
  [(["a3.4", "a3.5", "a3.6"], T([298], [297, 299, 300, 301]))]),
 # 14
 (14, "Not linked", "“He” in “since he follows” had no Greek. ὢν is a participle, with no person: Supplied.",
  [(["a4.9"], T([315], [], [316]))]),
 (14, "Same pattern", "“Of this kind of study” names what the Greek leaves understood, like “of study” at b25. Supplied.",
  [(["a5.5", "a5.6"], T([328, 329], [], r(330, 334)))]),
 # 15
 (15, "Your rule", "νέος is an adjective, with no person: “he is” is Supplied. Both adjectives claimed it; it belongs to νέος.",
  [(["a6.6"], T([343], [], [341, 342])), (["a7.2"], T([347]))]),
 (15, "Same pattern", "“In” spells out the accusative of respect, as “in the actions” and “to the morally weak” spell out their cases. Literal.",
  [(["a6.7", "a6.8"], T([344, 345])), (["a7.0", "a7.1"], T([348, 349]))]),
 # 16
 (16, "Linked twice", "“A matter of” was under both παρά and διά. Join παρὰ τὸν χρόνον: it keeps “is a matter of” (Loose), with “time” Literal. διά keeps “of”.",
  [(["a7.5", "a7.6", "a7.7"], T([361], [356, 358, 359, 360])), (["a8.0"], T([363]))]),
 (16, "Same pattern", "κατὰ πάθος is “according to emotion”; “under the influence of” is Ostwald's. Loose.",
  [(["a8.2", "a8.3"], T([376], [371, 372, 373, 374, 375]))]),
 (16, "Same pattern", "ἕκαστα is “each thing”; “all” is not. Loose.",
  [(["a8.7"], T([], [368, 369, 370]))]),
 # 17
 (17, "Same pattern", "A masculine substantive means “a person who …”: “of person” is Literal, as with ὁ νέος “a young man”.",
  [(["a8.8", "a8.10"], T([381, 382, 383, 384, 385]))]),
 (17, "Same pattern", "γίνεται ἀνόνητος is “becomes useless”; “brings no benefit” recasts it. “Brings” Loose; the second “brings” stays Supplied.",
  [(["a9.3"], T([], [378], [389]))]),
 (17, "Not linked", "“None” in “it brings none” repeats ἀνόνητος: Supplied.",
  [(["a9.0"], T([379, 380], [], [390]))]),
 # 18
 (18, "Not in the Greek", "ποιεῖσθαι τὰς ὀρέξεις is to form or have one's desires; “regulate” interprets. Loose.",
  [(["a10.0", "a10.6"], T([396, 397], [398]))]),
 (18, "Join", "Preposition and object as one unit.",
  [(["a10.2", "a10.3"], T([403, 405, 406], [404]))]),
 (18, "Same pattern", "πολυωφελές is “very beneficial”: the meaning survives the change to a verb, as ἀνόνητος → “no benefit” and βλάβας → “harmful”. Literal. “Will” for ἂν εἴη (“would be”) is Loose.",
  [(["a11.0", "a11.1", "a11.2"], T([408, 409], [407]))]),
 # 19
 (19, "Linked twice", "μέν held all of “So much by way of a preface”, on top of ταῦτα and πεφροιμιάσθω. It gets nothing, as in your first pass.",
  [(["a11.9"], NONE)]),
 (19, "Linked twice", "Ostwald has one “and”, the last καί's. καὶ a12.1 gets nothing, as in your first pass.",
  [(["a12.1"], NONE)]),
 (19, "Join", "Preposition and object as one unit.",
  [(["a11.8", "a12.0"], T([423, 424, 425]))]),
]

# --- checks: every token known, every word in range, rows in their sentence ---
gs_of = {}
for i, (a, b) in enumerate(GSENT, 1):
    for g in order[pos[a]:pos[b] + 1]: gs_of[g] = i
seen_tok = {}
for n, (s, kind, note, rows) in enumerate(ITEMS):
    for toks, t in rows:
        for k in toks:
            assert k in pos, (n, k)
            assert gs_of[k] == s, f"item {n}: {k} is in sentence {gs_of[k]}, not {s}"
            assert k not in seen_tok, f"{k} in items {seen_tok[k]} and {n}"
            seen_tok[k] = n
        allw = t["lit"] + t["loose"] + t["sup"]
        assert len(allw) == len(set(allw)), (n, "word in two lists")
        a, b = ESENT[s - 1]
        assert all(0 <= w < len(W) for w in allw), n

def cur(toks):
    U = lambda m: sorted(set().union(*(m[k] for k in toks)))
    l = U(glit); return {"lit": l, "loose": sorted(set(U(gloose)) - set(l)), "sup": sorted(set(U(gsup)) - set(l))}

def units_now(toks):
    return list(dict.fromkeys("+".join(cur_unit[k]) for k in toks))

# English offsets for rendering
wpos = [(m.start(), m.end()) for m in re.finditer(r"[A-Za-z’'-]+", d["english"])]
eng = d["english"]
sentences = []
for i, ((ga, gb), (ea, eb)) in enumerate(zip(GSENT, ESENT), 1):
    toks = order[pos[ga]:pos[gb] + 1]
    end = wpos[eb][1]
    while end < len(eng) and eng[end] in ".;:,·)’”": end += 1
    sentences.append({"n": i, "greek": [[k, form[k]] for k in toks], "bekker": ("1094" if ga[0] == "b" else "1095") + ga.split(".")[0],
                      "eng": eng[wpos[ea][0]:end], "end": end, "w0": ea, "w1": eb})
items = []
for n, (s, kind, note, rows) in enumerate(ITEMS):
    k = sum(1 for x in ITEMS[:n] if x[0] == s) + 1
    items.append({"id": f"s{s}-{k}", "s": s, "kind": kind, "note": note,
                  "rows": [{"toks": toks, "greek": " ".join(form[t] for t in toks), "now": units_now(toks),
                            "yours": cur(toks), "prop": p} for toks, p in rows]})
    for row in items[-1]["rows"]:
        if row["yours"] == row["prop"] and row["now"] == ["+".join(row["toks"])]:
            print("no change:", items[-1]["id"], row["greek"])
# --- Codex's source-checked review (rulings/codex-review.json), if present ---
CX = HERE / "codex-review.json"
if CX.exists():
    cx = json.loads(CX.read_text())
    def cxrows(rows):
        out = []
        for r in rows:
            toks = [t for t in r["tokens"] if t in pos]
            assert toks == r["tokens"], r
            p = {k: sorted(set(r.get(k, []))) for k in ("lit", "loose", "sup")}
            assert all(0 <= w < len(W) for k in p for w in p[k]), r
            out.append({"toks": toks, "greek": " ".join(form[t] for t in toks), "now": units_now(toks), "yours": cur(toks), "prop": p})
        return out
    srcs = lambda e: [{"ref": x["ref"], "quote": x["quote"],
                       "url": (f"https://grammata.pages.dev/smyth/{m.group(1)}" if (m := re.search(r"Smyth\s*§?\s*(\d+)", x["ref"])) else "")}
                      for x in e.get("sources", [])]
    byid = {e["id"]: e for e in cx["items"]}
    assert set(byid) == {i["id"] for i in items}, "Codex ids differ from the page's"
    for it in items:
        e = byid[it["id"]]
        it["codex"] = {"verdict": e["verdict"], "reason": e["reason"], "sources": srcs(e), "rows": cxrows(e.get("rows", []))}
    for n, e in enumerate(cx["new"], 1):
        s_ = gs_of[e["tokens"][0]]
        items.append({"id": f"cx{n}", "s": s_, "kind": "Codex: new", "note": e["reason"], "rows": [],
                      "codex": {"verdict": "new", "reason": "", "sources": srcs(e), "rows": cxrows([e])}})
    items.sort(key=lambda i: (i["s"], i["id"].startswith("cx")))
# --- the sourced word-for-word crib (rulings/crib.json, gated by crib_check.py), if present ---
crib = {}
CR = HERE / "crib-verified.json"   # copied from crib.json only after crib_check.py passes
if CR.exists():
    cr = json.loads(CR.read_text())
    tk = {t["id"]: t for t in cr["tokens"]}
    for sx in cr["sentences"]:
        crib[sx["n"]] = {"literal": sx.get("literal", ""),
                         "cons": [{"name": c.get("name", ""), "n": c.get("smyth") or c.get("gmt"), "quote": c.get("quote", ""),
                                   "url": f"https://grammata.pages.dev/smyth/{c['smyth']}" if c.get("smyth") else "",
                                   "src": "Smyth" if c.get("smyth") else "GMT", "toks": c.get("tokens", [])} for c in sx.get("constructions", [])],
                         "words": {k: {"gloss": tk[k].get("gloss", ""), "parse": tk[k].get("parse", ""), "lemma": tk[k].get("lemma", ""), "lsj": tk[k].get("lsj", "")}
                                   for k, _ in next(s_ for s_ in sentences if s_["n"] == sx["n"])["greek"] if k in tk}}
data = {"snapshot": SNAP, "crib": crib, "eng": eng, "form": form, "words": [[a, b] for a, b in wpos], "sentences": sentences, "items": items}
tpl = (HERE / "template.html").read_text()
(HERE / "page.html").write_text(tpl.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False)))
json.dump({"snapshot": SNAP, "items": [{"id": i["id"], "rows": [{"toks": r["toks"], "prop": r["prop"]} for r in i["rows"]],
                                          "codex": [{"toks": r["toks"], "prop": r["prop"]} for r in (i.get("codex") or {}).get("rows", [])]} for i in items]},
          open(HERE / "items.json", "w"), ensure_ascii=False, indent=1)
print(len(items), "items in", len({i['s'] for i in items}), "sentences")
