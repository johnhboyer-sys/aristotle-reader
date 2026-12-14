"""The I.2 (Rackham) rulings page: John's 18 Nov gold brought up to the rules he
set later (Supplied, preposition + object, every English word linked, Loose as
a phrasing that does not match the Greek). Same page as the I.3 rulings.

  python3 -I rulings-i2/build.py   # writes rulings-i2/page.html and items.json

"Yours" is the I.2 gold as test-i2/score_john.py builds it (his corrections over
my reference, with the NOUN_LOOSE amendment). It has no Supplied list.
"""
import json, re, sys, io, contextlib
from pathlib import Path

HERE = Path(__file__).parent
T3 = HERE.parent
I2 = T3.parent / "test-i2"
sys.path.insert(0, str(I2))
with contextlib.redirect_stdout(io.StringIO()):
    import score_john as SJ
d = SJ.d; W = d["words"]; form = dict(d["greek"]); order = [g for g, _ in d["greek"]]
pos = {g: i for i, g in enumerate(order)}
unit_of = {k: u for u in SJ.units for k in u}

ESENT = [(0, 78), (79, 98), (99, 117), (118, 152), (153, 178), (179, 186), (187, 221), (222, 244),
         (245, 305), (306, 345), (346, 375), (376, 390)]
GSENT = [("a18.4", "a22.4"), ("a22.5", "a23.4"), ("a23.5", "a24.6"), ("a24.7", "a26.4"), ("a26.5", "a27.2"),
         ("a27.3", "a28.0"), ("a28.1", "b2.0"), ("b2.1", "b3.6"), ("b4.0", "b7.3"), ("b7.4", "b9.3"),
         ("b9.4", "b10.7"), ("b10.8", "b11.6")]

def T(lit=(), loose=(), sup=()):
    return {"lit": sorted(lit), "loose": sorted(loose), "sup": sorted(sup)}
r = lambda a, b: list(range(a, b + 1))
JOIN = "Preposition and object as one unit (your I.3 rule). Labels unchanged."

# (sentence, kind, note, [(tokens, proposed)])
ITEMS = [
 (1, "Join", JOIN, [(["a19.2", "a19.3"], T([16, 17, 18, 19]))]),
 (1, "Join", "Preposition and object as one unit. “Only” had no Greek: διὰ τοῦτο is just “for the sake of this”, so “only” adds sense: Loose.",
  [(["a19.7", "a19.8"], T(r(26, 30), [25]))]),
 (1, "Join", JOIN, [(["a20.1", "a20.2"], T(r(38, 43)))]),
 (1, "Not linked", "“Which … obviously” had no Greek. Rackham turns πρόεισι γάρ (“for it goes on”) into a relative clause: “which” recasts γάρ, Loose; “obviously” renders the emphasis of γε, Loose.",
  [(["a20.5"], T([], [44])), (["a20.7"], T([], [46]))]),
 (1, "Join", "Preposition and object as one unit. “Ad infinitum” is Latin for εἰς ἄπειρον word for word: Literal.",
  [(["a20.8", "a20.9"], T([51, 52]))]),
 (1, "Supplied", "“End” names what τοῦτ' points to (your implied-noun ruling, now Supplied).",
  [(["a21.9"], T([66, 67, 68], [], [69]))]),
 (1, "Not linked", "“Indeed” had no Greek. καί is “and”; “indeed” adds emphasis: Loose.",
  [(["a22.2"], T([74], [75]))]),
 (2, "Join", "Preposition and object as one unit. “For … life” Literal, “the conduct of” Loose, as you had them.",
  [(["a22.8", "a22.9", "a22.10"], T([94, 98], [95, 96, 97]))]),
 (2, "Supplied", "“Supreme Good” names what αὐτοῦ points to: Supplied.",
  [(["a23.1"], T([84, 85], [], [86, 87]))]),
 (3, "Not linked", "“It not” had no Greek. τυγχάνοιμεν is “we would hit”; Rackham makes “it” the subject and “us” the object (“enable us”), so “it … enable us” is Loose and “to attain” Literal. “Not” repeats the question's “Will not”: Supplied, with ἄν.",
  [(["a24.4"], T([105, 106], [100, 103, 104])), (["a24.3"], T([99], [], [101]))]),
 (3, "Not linked", "“To aim at” had no Greek. σκοπός is the mark one aims at; “to aim at” spells that out beyond “a target”: Loose.",
  [(["a24.0"], T([113, 114], [115, 116, 117]))]),
 (4, "Supplied", "εἰ δ' οὕτω has no verb: “this be” is supplied to complete it.",
  [(["a25.0"], T([121], [], [119, 120]))]),
 (4, "Supplied", "“Supreme Good” names what αὐτό points to: Supplied.",
  [(["a25.5"], T([137], [], [138, 139]))]),
 (4, "Not linked", "“It is the object” had no Greek. τίνος (“of which”) has no verb: “it is” is supplied, and “the object” recasts the genitive: Loose.",
  [(["a26.0"], T([142, 143], [151, 152], [149, 150]))]),
 (5, "Not linked", "“That this supreme End must be the object” had no Greek. δόξειε δ' ἂν τῆς κυριωτάτης leaves “to belong to” understood; Rackham repeats the whole clause: Supplied, with δόξειε.",
  [(["a26.5"], T([154, 156], [], r(157, 164)))]),
 (5, "Supplied", "“Of the sciences” names the noun τῆς κυριωτάτης leaves understood: Supplied.",
  [(["a26.8", "a26.9"], T([165, 166, 167, 168], [], [169, 170, 171]))]),
 (5, "Not linked", "“Some science” had no Greek, and “which is” was Loose. Both complete the English around an understood noun: Supplied.",
  [(["a27.1"], T([176], [], [174, 175])), (["a27.2"], T([177, 178], [], [172, 173]))]),
 (6, "Supplied", "πολιτική leaves ἐπιστήμη understood: “science of” is Supplied.",
  [(["a27.5", "a27.6"], T([183, 186], [], [184, 185]))]),
 (7, "Join", JOIN, [(["a28.7", "a28.8", "a28.9"], T([200, 201]))]),
 (7, "Supplied", "“Branches of knowledge” names what ποίας leaves understood: Supplied.",
  [(["b1.1"], T([203], [], [204, 205, 206]))]),
 (7, "Supplied", "“Classes of the citizens” names who ἑκάστους means, from the context: Supplied.",
  [(["b1.2"], T([207, 208], [], [209, 210, 211, 212]))]),
 (7, "Join", "μέχρι with its object as one unit. “Point” names what τίνος leaves understood: Supplied.",
  [(["b1.5", "b1.6"], T([217, 218, 219], [], [220]))]),
 (8, "Not linked", "“That” had no Greek. ὁρῶμεν … οὔσας is a participle after a verb of seeing; “that … are” spells it out as a clause: Literal, with οὔσας.",
  [(["b3.2"], T([224, 239]))]),
 (8, "Join", "Preposition and object as one unit. “The political science” names what ταύτην points to: “the” Literal, “political science” Supplied.",
  [(["b3.0", "b3.1"], T([240, 241, 242], [], [243, 244]))]),
 (9, "Same pattern", "χρωμένης is active, “using”. Rackham turns it passive (“the rest are employed by this one”), so the user becomes the agent: “are employed by” Loose. “Inasmuch as” stays Literal.",
  [(["b4.0"], T([245, 247], [253, 254, 255]))]),
 (9, "Your rule", "νομοθετούσης is a participle, with no person: “it” is Supplied.",
  [(["b5.2"], T([259, 262, 263, 264, 265, 266], [], [260]))]),
 (9, "Your rule", "Infinitives have no person: “people” (πράττειν) and “they” (ἀπέχεσθαι) are Supplied.",
  [(["b5.5"], T([270], [], [268])), (["b5.8"], T([276, 277, 278], [], [274]))]),
 (9, "Same pattern", "τίνων is neuter, “what things”: a plain “things” for a neuter is Literal.",
  [(["b5.7"], T([272, 273]))]),
 (9, "Supplied", "“Science” names what ταύτης points to: Supplied.",
  [(["b6.1"], T([281, 282], [], [283]))]),
 (9, "Supplied", "τὰ leaves τέλη understood: “ends” is Supplied.",
  [(["b6.5"], T([286], [], [287]))]),
 (9, "Supplied", "“The end of the science of Politics” spells out what τοῦτ' refers to: Supplied.",
  [(["b6.9"], T([], [], r(299, 305)))]),
 (10, "Your rule", "“The Good” is a subject the translator names for ἐστιν: Supplied.",
  [(["b7.8"], T([316], [], [314, 315]))]),
 (10, "Supplied", "“Good” is the noun the neuter adjectives and τό leave understood: Supplied for each.",
  [(["b8.2"], T([335], [], [334, 339])), (["b8.5"], T([337, 338], [], [339])), (["b8.6"], T([327], [], [328]))]),
 (11, "Supplied", "ἀγαπητόν has no verb: “is” is Supplied.",
  [(["b9.4"], T([355, 356, 357], [], [354]))]),
 (11, "Same pattern", "ἑνί is masculine, “one person”: “person” is Literal. “To secure the good” carries over λαβεῖν and the understood “good”: Supplied, and shared by the three datives.",
  [(["b9.8"], T([350, 351, 352], [], [346, 347, 348, 349])), (["b10.5"], T([363, 364, 365], [], [359, 360, 361, 362])),
   (["b10.7"], T([367, 368], [], [359, 360, 361, 362]))]),
 (11, "Not linked", "“Is” had no Greek: Supplied. “A … achievement” names the noun the comparatives leave understood: Supplied for each.",
  [(["b10.1"], T([371], [], [369, 370, 375])), (["b10.4"], T([373, 374], [], [375]))]),
]

# Round 2 (2026-11-23): John chose the I.3 convention for English repeated in a clause
# that borrows another clause's words ("i think they follow 1.3 rule"): it goes under the
# Greek words it repeats. "Yours" is now the round-1 gold (gold2.py), and sentences 10-11
# show as one because the card spans them.  python3 -I rulings-i2/build.py --round2
R2 = "--round2" in sys.argv
if R2:
    sys.path.insert(0, str(HERE))
    with contextlib.redirect_stdout(io.StringIO()):
        import gold2
    unit_of = {k: u for u in gold2.UNITS for k in u}
    GSENT = GSENT[:9] + [("b7.4", "b10.7")] + GSENT[11:]
    ESENT = ESENT[:9] + [(306, 375)] + ESENT[11:]
    ITEMS = [
     (10, "Repeat", "Your I.3 rule: English repeated in a clause that borrows another clause's words goes under the Greek words it repeats. "
      "“To secure the good” (twice) repeats λαβεῖν καὶ σῴζειν (“to attain and to preserve”) and τό (“the good of the state”): "
      "“to secure” Supplied, shared by λαβεῖν and σῴζειν; “the good” Supplied under τό. ἑνί, ἔθνει and πόλεσιν keep only their own words.",
      [(["b8.6"], T([327], [], [328, 348, 349, 361, 362])),
       (["b9.1"], T([341, 342], [], [346, 347, 359, 360])),
       (["b9.3"], T([344, 345], [], [346, 347, 359, 360])),
       (["b9.8"], T([350, 351, 352])),
       (["b10.5"], T([363, 364, 365])),
       (["b10.7"], T([367, 368]))]),
    ]

# Round 3 (2026-11-23): phrases v5 and v6 (all three models) call Loose or Supplied where
# John's 18 Nov gold has Literal. Base = gold2 (rounds applied so far).
#   python3 -I rulings-i2/build.py --round3
R3 = "--round3" in sys.argv
if R3:
    sys.path.insert(0, str(HERE))
    with contextlib.redirect_stdout(io.StringIO()):
        import gold2
    unit_of = {k: u for u in gold2.UNITS for k in u}
    ITEMS = [
     (1, "Supplied", "“One ultimate End” names what τοῦτο points to. “End” is already Supplied; “one ultimate” is part of the same added name, so Supplied with it. “This” stays Literal.",
      [(["a21.9"], T([66], [], [67, 68, 69]))]),
     (2, "Loose", "Rackham makes it a question that expects yes, “Will … not”, though the Greek has no οὐ: Loose, on that ground. Against: LSJ says ἆρ’ οὖν “is used to draw an affirmative inference”, which supports his reading.",
      [(["a22.5"], T([], [79, 80]))]),
     (2, "Loose", "μεγάλην ἔχει ῥοπήν is “has great weight” (LSJ ῥοπή: “weight, decisive influence”; ῥ. ἔχειν “have influence”). “Be of great importance” recasts the verb: “be of” Loose.",
      [(["a23.3"], T([], [88, 90]))]),
     (4, "Loose", "Rule 7: “attempt” carries πειρατέον’s meaning and stays Literal with “ought to”; “make an” is the frame built around the noun: Loose.",
      [(["a25.1"], T([123, 124, 127], [125, 126], [122]))]),
     (4, "Loose", "περιλαμβάνω in LSJ: “embrace”, “grasp”, “comprehend, include”. “Determine” is not among its senses: Loose. “To” stays Literal (infinitive).",
      [(["a25.4"], T([128], [129]))]),
     (7, "Loose", "ἑκάστους is “each” (LSJ, plural: “all and each severally”). “Different” is not a sense of the word: Loose. “The” stays Literal; “classes of the citizens” stays Supplied.",
      [(["b1.2"], T([207], [208], [209, 210, 211, 212]))]),
     (8, "Loose", "ὑπό with the accusative can mean subjection (LSJ: “of subjection, control, dependence”). “Subordinate to” turns the preposition into an adjective with its own frame (rule 6): Loose. “The” stays Literal; “political science” stays Supplied.",
      [(["b3.0", "b3.1"], T([242], [240, 241], [243, 244]))]),
     (9, "Supplied", "One δεῖ governs both infinitives. The second “shall” repeats it in the clause that borrows it, so by the I.3 rule it goes under δεῖ as Supplied. The first stays Literal.",
      [(["b5.4"], T([269], [], [275]))]),
     (9, "Supplied", "LSJ: ἀπέχεσθαί τινος “hold oneself off a thing, abstain or desist from it”, with no second verb. “Doing” is a verb the Greek leaves out: Supplied. “Refrain from” stays Literal; “they” stays Supplied.",
      [(["b5.8"], T([276, 277], [], [274, 278]))]),
     (10, "Loose", "LSJ glosses γε “at least, at any rate”, and gives “nevertheless” for γε μήν; here it is γε alone: Loose, on that ground. Against: LSJ also lists γε “to heighten a contrast or opposition” after conditional clauses, as here after εἰ καί.",
      [(["b8.3"], T([], [326]))]),
     (11, "Loose", "ἀγαπητόν is “to be acquiesced in (as the least in a choice of evils)”; ἀγαπητόν ἐστι “one must be content” (LSJ). “Better than nothing” paraphrases that: Loose. “Is” stays Supplied.",
      [(["b9.4"], T([], [355, 356, 357], [354]))]),
     (11, "Loose", "καί is “and” (LSJ: “copulative, joining words and sentences”). LSJ renders it “or” only in set phrases (“little or nothing”, “two or three”); here it joins nation and cities, so “or” is Loose.",
      [(["b10.6"], T([], [366]))]),
    ]

# --- checks ---
gs_of = {}
for i, (a, b) in enumerate(GSENT, 1):
    for g in order[pos[a]:pos[b] + 1]: gs_of[g] = i
assert len(gs_of) == len(order), "the sentences must cover every token"
seen = {}
for n, (s, kind, note, rows) in enumerate(ITEMS):
    for toks, t in rows:
        for k in toks:
            assert k in pos, (n, k)
            assert gs_of[k] == s, f"item {n}: {k} is in sentence {gs_of[k]}, not {s}"
            assert k not in seen, f"{k} in items {seen[k]} and {n}"
            seen[k] = n
        allw = t["lit"] + t["loose"] + t["sup"]
        assert len(allw) == len(set(allw)), (n, "word in two lists")
        a, b = ESENT[s - 1]
        assert all(a <= w <= b for w in allw), (n, "word outside its sentence", [w for w in allw if not a <= w <= b])

def cur(toks):
    us = list(dict.fromkeys(unit_of[k] for k in toks))
    if R2 or R3:
        g = [gold2.GOLD[u] for u in us]
        return {k: sorted(set().union(*(x[i] for x in g))) for i, k in enumerate(("lit", "loose", "sup"))}
    L = sorted(set().union(*(SJ.G_lit[u] for u in us)))
    return {"lit": L, "loose": sorted(set().union(*(SJ.G_all[u] for u in us)) - set(L)), "sup": []}

# after the proposals, no English word unlinked except the ones nobody claims
claimed = (set().union(*(set().union(*g) for g in gold2.GOLD.values())) if R2 or R3 else set().union(*SJ.G_all.values())) | {w for _, _, _, rows in ITEMS for _, t in rows for w in t["lit"] + t["loose"] + t["sup"]}
print("still unlinked:", [f"{w}:{W[w]}" for w in range(len(W)) if w not in claimed])

wpos = [(m.start(), m.end()) for m in re.finditer(r"[A-Za-z’'-]+", d["english"])]
assert len(wpos) == len(W)
eng = d["english"]
sentences = []
for i, ((ga, gb), (ea, eb)) in enumerate(zip(GSENT, ESENT), 1):
    toks = order[pos[ga]:pos[gb] + 1]
    end = wpos[eb][1]
    while end < len(eng) and eng[end] in ".;:,·?)’”": end += 1
    sentences.append({"n": i, "greek": [[k, form[k]] for k in toks], "bekker": ("1094" + ga.split(".")[0]),
                      "eng": eng[wpos[ea][0]:end], "end": end, "w0": ea, "w1": eb})
items = []
for n, (s, kind, note, rows) in enumerate(ITEMS):
    k = sum(1 for x in ITEMS[:n] if x[0] == s) + 1
    items.append({"id": f"s{s}-{k}", "s": s, "kind": kind, "note": note,
                  "rows": [{"toks": toks, "greek": " ".join(form[t] for t in toks),
                            "now": list(dict.fromkeys("+".join(unit_of[t]) for t in toks)),
                            "yours": cur(toks), "prop": p} for toks, p in rows]})
    for row in items[-1]["rows"]:
        if row["yours"] == row["prop"] and row["now"] == ["+".join(row["toks"])]:
            print("no change:", items[-1]["id"], row["greek"])

CX = HERE / ("codex-review-r2.json" if R2 else "codex-review-r3.json" if R3 else "codex-review.json")
if CX.exists():
    cx = json.loads(CX.read_text())
    def cxrows(rows):
        out = []
        for rr in rows:
            toks = rr["tokens"]; assert all(t in pos for t in toks), rr
            p = {k: sorted(set(rr.get(k, []))) for k in ("lit", "loose", "sup")}
            assert all(0 <= w < len(W) for k in p for w in p[k]), rr
            out.append({"toks": toks, "greek": " ".join(form[t] for t in toks), "now": list(dict.fromkeys("+".join(unit_of[t]) for t in toks)),
                        "yours": cur(toks), "prop": p})
        return out
    srcs = lambda e: [{"ref": x["ref"], "quote": x["quote"],
                       "url": (f"https://grammata.pages.dev/smyth/{m.group(1)}" if (m := re.search(r"Smyth\s*§?\s*(\d+)", x["ref"])) else "")}
                      for x in e.get("sources", [])]
    byid = {e["id"]: e for e in cx["items"]}
    assert set(byid) == {i["id"] for i in items}, "Codex ids differ from the page's"
    for it in items:
        e = byid[it["id"]]
        it["codex"] = {"verdict": e["verdict"], "reason": e["reason"], "sources": srcs(e), "rows": cxrows(e.get("rows", []))}
    for n, e in enumerate(cx.get("new", []), 1):
        items.append({"id": f"cx{n}", "s": gs_of[e["tokens"][0]], "kind": "Codex: new", "note": e["reason"], "rows": [],
                      "codex": {"verdict": "new", "reason": "", "sources": srcs(e), "rows": cxrows([e])}})
    items.sort(key=lambda i: (i["s"], i["id"].startswith("cx")))

data = {"snapshot": "I.2 gold, rounds applied so far (gold2.py)" if R3 else "I.2 gold, round 1 applied (gold2.py)" if R2 else "I.2 gold (test-i2)", "crib": {}, "eng": eng, "form": form, "words": [[a, b] for a, b in wpos],
        "sentences": sentences, "items": items}
tpl = (T3 / "rulings" / "template.html").read_text().replace("I.3 Rulings", "I.2 Rulings, round 2" if R2 else "I.2 Rulings, round 3" if R3 else "I.2 Rulings")
(HERE / ("page-r2.html" if R2 else "page-r3.html" if R3 else "page.html")).write_text(tpl.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False)))
json.dump({"items": [{"id": i["id"], "rows": [{"toks": r_["toks"], "prop": r_["prop"]} for r_ in i["rows"]],
                      "codex": [{"toks": r_["toks"], "prop": r_["prop"]} for r_ in (i.get("codex") or {}).get("rows", [])]} for i in items]},
          open(HERE / ("items-r2.json" if R2 else "items-r3.json" if R3 else "items.json"), "w"), ensure_ascii=False, indent=1)
print(len(items), "items in", len({i['s'] for i in items}), "sentences")
