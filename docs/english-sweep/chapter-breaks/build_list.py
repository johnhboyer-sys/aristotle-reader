"""Check findings.py against the live text; write proposed-changes.json and LIST.md.

  python3 -I docs/english-sweep/chapter-breaks/build_list.py <dir of live book files>

Stops if a Greek word or English phrase is not where findings.py says, or stands there twice.
"""
import json, re, sys, unicodedata
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import audit as A, findings as N

B = A.load(sys.argv[1])
SLOT = {**{(w, n): s for (w, s), n in {("Cat", "english"): "Edghill", ("Cat", "ross"): "Taylor", ("Cat", "overlays.owen"): "Owen",
        ("Int", "english"): "Edghill, Taylor, Owen", ("APr", "ross"): "Owen", ("APo", "english"): "Mure", ("APo", "ross"): "Bouchier",
        ("DA", "ross"): "Wallace", ("Pol", "ross"): "Ellis", ("Rhet", "ross"): "Roberts", ("Top", "ross"): "Owen", ("SE", "ross"): "Owen"}.items()}}
TITLE = dict(EE="Eudemian Ethics", GA="Generation of Animals", HA="History of Animals", MM="Magna Moralia", PA="Parts of Animals",
             Pol="Politics", Rhet="Rhetoric", Cat="Categories", Int="De Interpretatione", IA="Progression of Animals", VV="Virtues and Vices",
             AthPol="Athenian Constitution", APo="Posterior Analytics", APr="Prior Analytics", Cael="On the Heavens", GC="Generation and Corruption",
             Juv="On Youth", Meta="Metaphysics", Oec="Economics", SE="Sophistical Refutations", Sens="On Sense", Top="Topics", Isa="Isagoge", DA="On the Soul")
ONE = {"Cat", "Int", "IA", "VV", "AthPol", "Juv", "SE", "Sens", "Isa"}
ROM = "0 I II III IV V VI VII VIII IX X XI XII XIII XIV".split()
EEBOOK = {4: "VII", 5: "VIII"}                # the site's books 4 and 5 are the edition's VII and VIII
fold = lambda s: re.sub(r"[^a-zα-ω]", "", unicodedata.normalize("NFD", s.lower()).replace("ς", "σ"))
sp = lambda s: re.sub(r"\s+", " ", s).strip()

out = []
for r in N.R:
    segs = B[r["work"], r["book"]]; slot = SLOT.get((r["work"], r["who"]), "english"); c = str(r["chapter"])
    flat = []
    for s in segs:
        col = s["id"].split(":")[1]
        for l in s["greek"]:
            for i, t in enumerate(l["tokens"]): flat.append((f"{col}{l['n']}{l.get('sub', '')}", i, t["t"], l["n"]))
    st = next((s, x) for s in segs for x in s.get("chapterStarts") or [] if x["chapter"] == c)
    col = st[0]["id"].split(":")[1]
    here = next(k for k, f in enumerate(flat) if f[0].startswith(col) and f[3] >= st[1]["beforeLine"]
                and (f[3] > st[1]["beforeLine"] or f[1] >= st[1]["wordIndex"]))
    line, word = r["theirs"].split(" ")
    hits = [k for k, f in enumerate(flat) if f[0] == line and fold(f[2]) == fold(word)] or \
           [k for k, f in enumerate(flat) if f[0] == line and fold(f[2]).startswith(fold(word))]
    if r["work"] == "Cat" and word == "ὑπὲρ": hits = hits[-1:]
    # the word may stand twice in the line: take the one that opens a clause
    if len(hits) > 1:
        def after_stop(k):
            t = next(l for s in segs if line.startswith(s["id"].split(":")[1]) for l in s["greek"] if f"{s['id'].split(':')[1]}{l['n']}{l.get('sub', '')}" == line)
            o = t["tokens"][flat[k][1]]["o"]; return not t["text"][:o].strip() or bool(re.search(r"[.·;·,—]\s*—?\s*$", t["text"][:o]))
        hits = [k for k in hits if after_stop(k)]
    assert len(hits) == 1, (r["work"], c, r["theirs"], [flat[k] for k in hits])
    there = hits[0]; a, b = sorted((here, there)); between = flat[a:b]
    show = lambda k: " ".join(f[2] for f in flat[k:k + 5])
    pcs = {}
    for k, _, t in A.english_pieces(segs, slot): pcs[k] = pcs.get(k, "") + " " + A.FN.sub("", t)
    order = [k for k in pcs if k]; prev = pcs[order[order.index(c) - 1]]; prev, cur = sp(prev), sp(pcs[c])
    late = there > here; rec = dict(r, slot=slot, bekker_now=flat[here][0], greek_now=show(here), word_now=flat[here][1],
        bekker_theirs=flat[there][0], greek_theirs=show(there), word_theirs=flat[there][1], translator_starts="later" if late else "earlier",
        greek_lines=len({f[0] for f in between}), greek_words=len(between), translator_opens=" ".join(cur.split()[:9]))
    if r["english"]:
        src = prev if late else cur; n = src.count(r["english"]); at = src.rfind(r["english"])
        assert n >= 1 and (n == 1 or late), (r["work"], c, r["who"], r["english"], n)
        before = src[:at].rstrip(); rec["clean"] = bool(re.search(r"[.?!][’'”\")\]]*$", before))
        piece = src[at:] if late else src[:at].strip()
        rec["english_piece"] = " ".join(piece.split()[:8]); rec["english_piece_words"] = len(piece.split())
        rec["english_piece_ends"] = " ".join(piece.split()[-6:])
        if not rec["clean"] and r["kind"] in "bc": print("inside a sentence:", r["work"], c, r["who"], "…" + before[-40:], "|", r["english"])
    out.append(rec)

def ref(r):
    b = EEBOOK.get(r["book"]) if r["work"] == "EE" else None
    return f"{TITLE[r['work']]} " + ("" if r["work"] in ONE else f"{b or ROM[r['book']]}.") + str(r["chapter"])
for r in out: r["ref"] = ref(r); r["review"] = r["kind"] in "cd"
out.sort(key=lambda r: ({"a": 0, "word": 1, "b": 2, "c": 3, "d": 4}[r["kind"]], -r["greek_words"]))

prop = []
for r in out:
    base = dict(ref=r["ref"], work=r["work"], book=r["book"], chapter=str(r["chapter"]))
    if r["kind"] in ("a", "word"):
        if any(p["work"] == r["work"] and p["book"] == r["book"] and p["chapter"] == base["chapter"] for p in prop if p["change"] == "greek start"): continue
        prop.append(dict(base, kind="a", change="greek start", from_=dict(bekker=r["bekker_now"], word=r["word_now"], text=r["greek_now"]),
                         to=dict(bekker=r["bekker_theirs"], word=r["word_theirs"], text=r["greek_theirs"]), berlin=r["berlin"], note=r["note"]))
    elif r["kind"] == "b":
        prop.append(dict(base, kind="b", change="english break", translation=r["who"], slot=r["slot"],
            move=("end of the chapter before -> start of this chapter" if r["translator_starts"] == "later" else "start of this chapter -> end of the chapter before"),
            words=r["english_piece_words"], begins=r["english_piece"], ends=r["english_piece_ends"]))
for p in prop:
    if "from_" in p: p["from"] = p.pop("from_")
(HERE / "proposed-changes.json").write_text(json.dumps({"note": "Proposals only. Nothing here has been applied. word = 0-based word in the line. "
    "Kinds c and d wait for John and are in findings.json alone.", "changes": prop}, ensure_ascii=False, indent=1) + "\n")
(HERE / "findings.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")

BER = {"theirs": "with the translator", "ours": "with our Greek", "paragraph": "new paragraph with the translator, number not seen",
       "paragraph ours": "new paragraph with our Greek, number not seen", None: "not in it"}
HEAD = {"a": "## (a) Our Greek is the odd one out: move the Greek heading", "word": "## (a) Our Greek opens a few words too early, inside a sentence: move the Greek heading",
        "b": "## (b) One translator is off: move the English break", "c": "## (c) The translators divide differently: John decides", "d": "## (d) The break falls inside an English sentence: John decides"}
import collections
cnt = collections.Counter(r["kind"] for r in out)
places = {k: len({(r["work"], r["book"], r["chapter"]) for r in out if r["kind"] == k}) for k in cnt}
L = [(HERE / "list-intro.md").read_text().rstrip()] if (HERE / "list-intro.md").exists() else ["# Chapter breaks that disagree"]
top = sorted(out, key=lambda r: -r["greek_words"])[:5]
L += ["", "## The five worst", "", "| Chapter | Translator | Greek lines out | Greek words out |", "|---|---|---|---|"]
L += [f"| {r['ref']} | {r['who']} | {r['greek_lines']} | {r['greek_words']} |" for r in top]
for k in ("a", "word", "b", "c", "d"):
    L += ["", HEAD[k], "", f"{cnt[k]} entries, {places[k]} chapters. Worst first.", "",
          "| Chapter | Our Greek starts | The translator starts | Lines (words) out | Berlin 1831 | What moves |", "|---|---|---|---|---|---|"]
    for r in [x for x in out if x["kind"] == k]:
        if k in ("a", "word"): mv = f"Greek heading to {r['bekker_theirs']}"
        elif k == "b": mv = (f"“{r['english_piece']} …” ({r['english_piece_words']} words) from the end of the chapter before to the start of this one" if r["translator_starts"] == "later"
                             else f"“{r['english_piece']} …” ({r['english_piece_words']} words) from the start of this chapter to the end of the one before")
        else: mv = "open"
        note = f" {r['note']}" if r["note"] else ""
        L.append(f"| {r['ref']} | {r['bekker_now']} {r['greek_now']} | {r['who']}: {r['bekker_theirs']} {r['greek_theirs']}; “{r['translator_opens']} …” | "
                 f"{r['greek_lines']} ({r['greek_words']}) | {BER.get(r['berlin'], 'number beside ' + str(r['berlin']))} | {mv}.{note} |")
if (HERE / "list-outro.md").exists(): L += ["", (HERE / "list-outro.md").read_text().rstrip()]
(HERE / "LIST.md").write_text("\n".join(L) + "\n")
print(dict(cnt), places, len(prop), "proposals"); print([(r["ref"], r["who"], r["greek_lines"], r["greek_words"]) for r in top])
