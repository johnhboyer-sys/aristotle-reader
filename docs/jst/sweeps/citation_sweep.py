"""Citations, abbreviations, and sigla of Reiser's tome 1: the normal forms, and the places that depart from them.

    python3 -I docs/jst/sweeps/citation_sweep.py --build     # count over tome 1, write docs/jst/style/citations.json
    python3 -I docs/jst/sweeps/citation_sweep.py             # flag departures -> scan/work/sweeps/citations/flags.jsonl
    python3 -I docs/jst/sweeps/citation_sweep.py --selftest  # planted departures must be found, clean text must pass

Texts: our body text (line-status `ours`), VN's notes (^[...] in the two la-en parts, each
placed on the print's note lines by aligning it to kraken's reading of them), and three
readings of the print: kraken, Opus (llm-read), Calamari. The body lines are joined across
hyphens, so a word broken over two lines is counted once, at the line where it starts.

--build counts every curated abbreviation and citation pattern in each text, the number
format of each slot ("q. 5." arabic, "Pa XX." roman), and the edition volume each cited work
takes, and writes citations.json. The sweep then reads citations.json and flags, in our text
and in the readings:
  abbr-case         an abbreviation in a case it rarely has, inside a citation ("Art. 2.")
  abbr-spelling     a dotted word before a number that is one or two letters off a known form
  missing-period    an abbreviation or a number without its period ("q 5.", "art. 2 ad 3.")
  number-format     a roman numeral where the slot is arabic, or the reverse ("q. V.", "Pa 20.")
  lc-digit          "1. c." where Reiser's notes write "l. c." (loco citato)
  pattern-variant   a citation that starts like a known pattern but breaks its grammar
  volume            an edition volume that is not the one the cited work almost always takes
  bekker-work       a Bekker page outside the cited Aristotle work (ranges from bekker_notes.py)
  sequence          a page, lectio, or article number out of step with its neighbours
A departure in our text is flagged with the readings of its line; one found only in the
readings is flagged when two readers show it on the same line (one alone is OCR noise).
`print_agrees` says whether the readings have our text there: yes = a Reiser misprint
candidate, no = a VN error candidate.
"""
import bisect, collections, difflib, json, re, sys, unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
VN = ROOT / "sources/john-of-st-thomas-vetera-novis"
W = VN / "scan/work"
OUT = W / "sweeps/citations"
GUIDE = ROOT / "docs/jst/style/citations.json"
PARTS = ["prima-pars-artis-logicae", "secunda-pars-artis-logicae"]
READERS = ("kraken", "opus", "cal")
SOURCES = ("ours",) + READERS
sys.path.insert(0, str(HERE))

# ---------------------------------------------------------------- the curated forms
# form -> (expansion, takes a number after it). Expansions are the standard ones of the
# period; the counts in citations.json say how each is used here.
ABBR = {
    "q.": ("quaestio", True), "art.": ("articulus", True), "cap.": ("caput", True),
    "c.": ("caput (Reiser's notes); after 'art. N.' corpus articuli", True),
    "lect.": ("lectio", True), "dist.": ("distinctio", True), "disp.": ("disputatio", True),
    "quaest.": ("quaestio", False), "tract.": ("tractatus", True), "tr.": ("tractatus", True),
    "sect.": ("sectio", True), "n.": ("numerus (paragraph or page note number)", True),
    "dub.": ("dubium", True), "lib.": ("liber", True), "libr.": ("liber / libro", False),
    "p.": ("pars (after a number: '1. p.'); pagina (before one: 'p. 89')", False),
    "opusc.": ("opusculum", True), "quaestiunc.": ("quaestiuncula", True), "prooem.": ("prooemium", False),
    "argum.": ("argumentum", False), "solut.": ("solutio", False), "ult.": ("ultimus", False),
    "praec.": ("praecedens", False), "seq.": ("sequens", False), "seqq.": ("sequentes", False),
    "sq.": ("sequens (Reiser)", False), "cit.": ("citatus", False), "ibid.": ("ibidem", False),
    "l. c.": ("loco citato", False), "cf.": ("confer", False), "Cf.": ("confer", False),
    "v. g.": ("verbi gratia", False), "V. g.": ("verbi gratia", False), "i. e.": ("id est", False),
    "etc.": ("et cetera", False), "D.": ("Divus (D. Thomas)", False), "S.": ("Sanctus (S. Thomas, S. Doctor)", False),
    "P.": ("Pater (P. Suarez)", False), "Mag.": ("Magister (Mag. Soto)", False), "Thom.": ("Thomas", False),
    "Arist.": ("Aristoteles / Aristotelis", False), "Metaph.": ("Metaphysica", False),
    "Periherm.": ("Perihermeneias", False), "Poster.": ("Posteriora (Analytica)", False), "Phys.": ("Physica", False),
    "Ethic.": ("Ethica", False), "Topic.": ("Topica", False), "Categ.": ("Categoriae", False),
    "Rhet.": ("Rhetorica", False), "Anal. pr.": ("Analytica priora", False), "Gent.": ("(Contra) Gentiles", False),
    "Quodlib.": ("Quodlibetum", True), "Sentent.": ("Sententiae", False), "Summul.": ("Summulae", False),
    "Univers.": ("(de) Universalibus", False), "Conimbric.": ("Conimbricenses", False),
    "Carmel.": ("(Cursus) Carmelitanus", False), "Spirit. creat.": ("(de) Spiritualibus creaturis", False),
    "Porphyr.": ("Porphyrius", False), "Log.": ("Logica", False), "Phil. nat.": ("Philosophia naturalis", False),
    "tot.": ("totius (Summa tot. Log. Arist.)", False), "Generat.": ("(de) Generatione", False),
    "Enuntiat.": ("(de) Enuntiatione", False), "tom.": ("tomus", True), "pag.": ("pagina", True),
    "sup.": ("super", False), "ed.": ("editio", False), "Berol.": ("Berolinensis", False),
    "Parm.": ("Parmensis", False), "Leon.": ("Leonina", False), "P. L.": ("Patrologia Latina (Migne)", False),
    "h. l.": ("hoc loco", False), "incl.": ("inclusive", False), "al.": ("alias", False),
    "Col.": ("ed. Coloniensis 1638 (siglum)", False), "Prooem.": ("Prooemium", False), "Hisp.": ("Hispanus", False),
    "concl.": ("conclusio", False), "not.": ("notabile (John's own: 'cap. 9. not. 5.')", True),
    "dubit.": ("dubitatio", True), "sol.": ("solutio", True), "Ps.": ("Psalmus", True), "pp.": ("paginae", False), "vol.": ("volumen", False), "scil.": ("scilicet", False),
}
# sigla written without a period, before a volume (Pa, Le) or a variant (Lu)
SIGLA = {
    "Pa": "ed. Parmensis operum S. Thomae 1852-1873", "Le": "ed. Romana Leonina operum S. Thomae 1882 ssq.",
    "Lu": "ed. Lugdunensis prior 1663", "Col.": "ed. Coloniensis 1638",
    "Migne P. L.": "Migne, Patrologia Latina (not in Reiser's list)", "ed. Berol.": "Bekker's Berlin Aristotle",
}
SIGLA_SRC = {"Pa": "t1-p0042-L-07", "Le": "t1-p0042-L-04", "Lu": "t1-p0042-L-06", "Col.": "t1-p0042-L-03",
             "+": "t1-p0042-L-08", "—": "t1-p0042-L-09", "Aristotle": "t1-p0042-L-01"}

N, R = r"(\d+)", r"([IVXLC]+)"
PATTERNS = [   # name, layer, anchor (where the pattern starts), full regex
    ("Summa theologiae", "body", r"\b[123]\. [p2]\. q\.", rf"\b[123]\. [p2]\. q\. {N}\.(?:,? (?:cit\. )?art\. (?:{N}|ult)\.)?"),
    ("Sentences", "body", r"\b[1-4]\. dist\.", rf"\b[1-4]\. dist\. {N}\.(?: (?:q|quaest)\. (?:{N}\.|unica)(?: art\. (?:{N}|ult)\.)?)?"),
    ("disputed question / own question", "body", r"\bq\. \d+\. de [A-Z]", rf"\bq\. {N}\. de [A-Z][\w.]*(?: [a-z][\w.]*)?,? art\. (?:{N}|ult)\."),
    ("Contra Gentiles", "body", r"\bContra Gent", rf"\b[1-4]\. Contra Gent\. cap\. {N}\."),
    ("opusculum", "body", r"\bopusc\.", rf"\bopusc\. (?:{N}\.|cit\.)"),
    ("commentary on Aristotle (lectio)", "body", r"\blect\.", rf"\blect\. (?:{N}\.|ult\.)"),
    ("Aristotle book + work", "body", r"\b\d+\. (?:Periherm|Poster|Phys|Metaph|Ethic|Topic)\b",
     rf"\b{N}\. (?:Periherm|Poster|Phys|Metaph|Ethic|Topic)\."),
    ("own cross-reference q./art.", "body", r"\bq\. \d", rf"\bq\. {N}\.(?: art\. (?:{N}|ult)\.)?"),
    ("Suarez-type disp./sect.", "body", r"\bdisp\. \d+\. Metaph", rf"\bdisp\. {N}\. Metaph\. sect\. {N}\.(?: n\. {N}\.)?"),
    ("Vide supra / Ad pag.", "body", r"\b(?:supra|pag\.) (?:p\. )?\d", rf"\b(?:supra p\.|pag\.) {N} [ab] {N}\."),
    ("Parma (Pa)", "note", r"\bPa\b",
     rf"\bPa {R}\. {N}\.?(?: ?[ab](?:,? (?:et )?[ab])?)?(?:(?:[-,]| et) ?{N}\.?(?: ?[ab])?)*(?: sq)?[.)]"),
    ("Leonina (Le)", "note", r"\bLe\b", rf"\bLe {R}\. {N}(?:[-–]{N}|, {N})*(?:\. n\. {N}(?:[-–]{N})?(?:\.? (?:et|sq)\.? ?(?:{N})?)?)?[.)]"),
    ("Lugdunensis variant (Lu)", "note", r"(?:(?<=¶ )|^)Lu\b", r"(?:(?<=¶ )|^)Lu (?:\+|—|:|[a-z])"),
    ("Bekker (Aristotle)", "note", r"\b\d{1,4} [ab] \d", rf"\b{N} [ab] {N}\b"),
    ("Aristotle work + c. + Bekker", "note", r"\bc\. \d+\. \(\d",
     rf"\bc\. {N}(?:[-–]{N})?\. \({N} [ab] {N}(?:[-–]{N})?\)"),
    ("S. Thom. lect. + edition", "note", r"\bS\. Thom\.", rf"\bS\. Thom\. (?:in h\. l\. |{N}\. \w+\. )?lect\. {N}\. \((?:Le|Pa|l\. c\.) "),
    ("loco citato (l. c.)", "note", r"\b[l1I]\. c\.", rf"\bl\. c\.(?: {N}(?:\. n\. {N}| ?[ab])?)?"),
    ("Phil. nat. (own)", "note", r"\bPhil\. nat\.", rf"\bPhil\. nat\. {N}\. p\.(?: q\. {N}\.(?: art\. {N}\.(?: et {N}\.)?)?)?"),
    ("Logica (own)", "note", r"\bLog\. \d", rf"\bLog\. {N}\. p\.(?: q\. {N}\.(?: art\. {N}\.)?)?"),
    ("Summa tot. Log. Arist.", "note", r"\bSumma tot", rf"\bSumma tot\. Log\. Arist\.(?: (?:tr|tract)\. {N}\.)?(?: c\. {N}\.| Prooem\.)?(?= \(| ¶|$)"),
    ("Migne P. L.", "note", r"\bP\. L\.", rf"\bP\. L\. {R}\. {N}"),
]
ORDINALS = ["primo", "secundo", "tertio", "quarto", "quinto", "sexto", "septimo", "octavo", "nono", "decimo", "ultimo"]
SLOTS = ["q.", "art.", "cap.", "c.", "lect.", "dist.", "disp.", "tract.", "tr.", "sect.", "n.", "dub.",
         "lib.", "opusc.", "quaestiunc.", "Quodlib.", "tom.", "Pa", "Le", "Metaph.", "Phys.", "Periherm.",
         "Poster.", "Ethic.", "Topic.", "Categ."]
WORD_NUM = {"ult.", "unica", "unica.", "seq.", "praec.", "cit.", "sq.", "seqq."}

# work keys for the edition-volume check: the last one named before the siglum wins
WORKS = [
    (r"Summa tot", "Summa tot. Log. Arist."), (r"\bopusc\. (\d+)", "opusc. {}"), (r"Annibald", "Sent. ad Annibaldum"),
    (r"\b([1-4])\. dist\.", "Sent. {}"), (r"\b([1-4])\. Sentent", "Sent. {}"), (r"de Veritate", "De veritate"),
    (r"de Potentia", "De potentia"), (r"de Malo", "De malo"), (r"de Spirit", "De spirit. creat."),
    (r"\bq\. \d+\. de Anima", "Q. de anima"), (r"Quodlib", "Quodlibet"), (r"Contra Gent", "Contra Gentiles"),
    (r"\b1\. p\. q\.", "Summa I"), (r"\b1\. 2\. q\.", "Summa I-II"), (r"\b2\. 2\. q\.", "Summa II-II"),
    (r"\b3\. p\. q\.", "Summa III"), (r"Periherm", "In Periherm."), (r"Poster", "In Poster."),
    (r"\bPhys", "In Phys."), (r"Metaph", "In Metaph."), (r"Ethic", "In Ethic."), (r"Polit", "In Polit."),
    (r"de C[ao]elo", "In de Caelo"), (r"\d\. de Anima|libr?\w*\.? de Anima", "In de Anima"),
    (r"Boet", "In Boeth. de Trin."), (r"Ente et Essentia", "De ente et essentia"),
]
# Reiser's names of Aristotle's works -> our corpus codes (build/dist)
ARIST = [(r"Categ", "Cat"), (r"Periherm", "Int"), (r"Anal\. pr|Prior", "APr"), (r"Poster", "APo"), (r"Topic", "Top"),
         (r"Elench", "SE"), (r"Phys", "Phys"), (r"C[ao]elo", "Cael"), (r"Generat|Gen\. et corr", "GC"),
         (r"Meteor", "Mete"), (r"de Anima|De an", "DA"), (r"Metaph", "Meta"), (r"Ethic", "EN"),
         (r"Polit", "Pol"), (r"Rhet", "Rhet"), (r"Poet", "Poet")]


# ---------------------------------------------------------------- texts
def fold(t):
    """A reading in VN's spelling, for comparison: ae for æ, no note marks or superscripts."""
    t = (t or "").replace("æ", "ae").replace("Æ", "AE").replace("œ", "oe").replace("Œ", "OE")
    t = re.sub(r"[¹²³⁴⁵⁶⁷⁸⁹⁰†]", "", t)
    return re.sub(r"\s+", " ", t).strip()


def tnorm(w):
    w = unicodedata.normalize("NFD", w.lower().replace("æ", "ae").replace("œ", "oe"))
    w = "".join(c for c in w if not unicodedata.combining(c)).replace("j", "i").replace("v", "u")
    return re.sub(r"[^a-z0-9+—]", "", w) or w


class Stream:
    """One text joined from (id, text) pieces; id_at(offset) names the piece an offset falls in.
    A piece None marks a break (a new note) that no pattern may cross."""
    def __init__(self, items, hyphen=False):
        self.starts, self.ids, text = [], [], ""
        for i, t in items:
            if i is None:
                text += " ¶"
                continue
            t = fold(t)
            if not t:
                continue
            if hyphen and re.fullmatch(r"[a-z]-", text[-2:]) and t[:1].islower():
                text = text[:-1]
            elif text:
                text += " "
            self.starts.append(len(text)); self.ids.append(i)
            text += t
        self.text = text

    def id_at(self, off):
        k = bisect.bisect_right(self.starts, off) - 1
        return self.ids[max(k, 0)] if self.ids else None


def walk_notes():
    """VN's notes in order: {sid, text, ctx} (ctx = the body text just before the note mark)."""
    out = []
    def walk(xs):
        for s in xs:
            t = (s.get("texts") or {}).get("la") or ""
            i = 0
            while (i := t.find("^[", i)) >= 0:
                depth, k = 0, i + 1
                while k < len(t):
                    depth += {"[": 1, "]": -1}.get(t[k], 0)
                    if depth == 0:
                        break
                    k += 1
                note = t[i + 2:k].strip()
                ctx = re.sub(r"\^\[[^\]]*\]", "", t[max(0, i - 400):i])
                ctx = re.sub(r"\*+", "", ctx.replace("\n", " "))[-160:]
                if not note.startswith("Editor's note"):
                    out.append({"sid": s["id"], "text": re.sub(r"\*+", "", note), "ctx": ctx})
                i = k + 1
            walk(s.get("children") or [])
    for part in PARTS:
        walk(json.load(open(VN / f"cursus-philosophicus-thomisticus-{part}.la-en.json"))["sections"])
    return out


def load():
    """Body lines, note lines (with VN's notes placed on them), and the VN notes."""
    lines = {}
    body = []
    for l in open(W / "line-status-t1.jsonl"):
        r = json.loads(l)
        lines[r["id"]] = {"layer": "body", "ours": r["ours"], "kraken": r["print"]}
        body.append(r["id"])
    notel = []
    for l in open(W / "read-ft2/t1.jsonl"):
        r = json.loads(l)
        if r.get("kind") == "note":
            lines[r["id"]] = {"layer": "note", "ours": "", "kraken": r["text"]}
            notel.append(r["id"])
    bad = {frozenset(r["ids"]) for r in json.load(open(W / "llm-read/t1/audit/miskeyed.json"))["rows"]}
    rec = {}
    for n, l in enumerate(open(W / "llm-read/t1/read.jsonl")):
        r = json.loads(l)
        ids = r.get("ids") or [r["id"]]
        if frozenset(ids) in bad:
            continue
        for i in ids:
            if i in lines and "opus" not in lines[i]:
                lines[i]["opus"] = r["text"]; rec[i] = n
    for f in sorted(W.glob("opus-read/notes*/chunk-*.jsonl")):     # Opus's earlier note reads fill gaps
        for l in open(f):
            try:
                r = json.loads(l)
            except ValueError:
                continue
            if r.get("id") in lines and "opus" not in lines[r["id"]]:
                lines[r["id"]]["opus"] = r["text"]; rec[r["id"]] = r["id"]
    for f in ("t1.jsonl", "t1-252.jsonl"):
        for l in open(W / "read-cal" / f):
            r = json.loads(l)
            if r["id"] in lines:
                lines[r["id"]]["cal"] = r["text"]
    notes = walk_notes()
    place_notes(notes, notel, lines)
    return lines, body, notel, notes, rec


def place_notes(notes, notel, lines):
    """Align VN's note tokens to kraken's note lines; each VN token gets a line id (None if
    it sits in a long stretch the print lines lack)."""
    vt = [(tnorm(w), k, j) for k, n in enumerate(notes) for j, w in enumerate(n["text"].split())]
    kt = []
    for i in notel:
        ws = lines[i]["kraken"].split()
        if ws and re.fullmatch(r"[\dIl]{1,2}\)", ws[0]):
            ws = ws[1:]
        kt += [(tnorm(w), i) for w in ws]
    for n in notes:
        n["ids"] = [None] * len(n["text"].split())
    sm = difflib.SequenceMatcher(None, [x[0] for x in vt], [x[0] for x in kt], autojunk=False)
    last = None
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        for d in range(i2 - i1):
            if tag in ("equal", "replace"):
                last = kt[min(j1 + d * max(j2 - j1, 1) // (i2 - i1), j2 - 1)][1] if j2 > j1 else last
                lid = last
            else:   # VN tokens the print lines lack: a short gap stays on the line before
                lid = last if i2 - i1 <= 8 else None
            _, k, j = vt[i1 + d]
            notes[k]["ids"][j] = lid
    for n in notes:
        for w, i in zip(n["text"].split(), n["ids"]):
            if i:
                lines[i]["ours"] = (lines[i]["ours"] + " " + w).strip()


def streams(lines, body, notel, notes, rec):
    """{(layer, source): Stream}. Opus records that cover several lines are counted once."""
    st = {}
    for src in SOURCES:
        seen, items = set(), []
        for i in body:
            if src == "opus":
                if i in rec and rec[i] in seen:
                    continue
                seen.add(rec.get(i))
            items.append((i, lines[i].get(src, "")))
        st[("body", src)] = Stream(items, hyphen=True)
    items = []
    for n in notes:
        items.append((None, ""))
        items += [(i or "unplaced", w) for w, i in zip(n["text"].split(), n["ids"])]
    st[("note", "ours")] = Stream(items)
    for src in READERS:
        seen, items = set(), []
        for i in notel:
            t = lines[i].get(src, "")
            if src == "opus":
                if i in rec and rec[i] in seen:
                    continue
                seen.add(rec.get(i))
            if re.match(r"\s*[\dIl]{1,2}\)", t):
                items.append((None, ""))
                t = re.sub(r"^\s*[\dIl]{1,2}\)\s*", "", t)
            items.append((i, t))
        st[("note", src)] = Stream(items)
    return st


# ---------------------------------------------------------------- detectors
def form_re(form):
    """A curated form as a regex: its own case, its period, a word edge before it."""
    parts = [re.escape(p) for p in form.split(" ")]
    return r"(?<![\w.])" + r" ".join(parts) + r"(?=[\s,;:)\]»]|$)"


_LEX = []


def lex():
    """Whitaker's Words, to tell a Latin word ("absolutas.") from a misspelt abbreviation."""
    if not _LEX:
        sys.path.insert(0, str(W / "ww"))
        import wwlex
        _LEX.append(wwlex.Lex())
    return _LEX[0]


def roman(s):
    return bool(re.fullmatch(r"[IVXLC]+", s))


def classify_num(tok):
    t = tok.rstrip(".,;:)")
    if re.fullmatch(r"\d+(?:[-–]\d+)?", t):
        return "arabic"
    if roman(t):
        return "roman"
    if t in {"ult", "unica", "seq", "praec", "cit", "sq", "seqq"}:
        return "word"
    if t == "l" or (re.fullmatch(r"[\dlIOo]+", t) and re.search(r"\d", t) and re.search(r"[lIOo]", t)):
        return "letter-for-digit"
    return "other"


def slot_hits(text):
    """(slot, next token, offset of next token) for every slot abbreviation followed by a token."""
    for slot in SLOTS:
        for m in re.finditer(r"(?<![\w.])" + re.escape(slot) + r"\s(\S+)", text):
            yield slot, m[1], m.start(1)


def work_of(before):
    """The cited work: the last one named in the text before the siglum; else a title of
    Reiser's own ("De natura generis (Pa ...")."""
    best, key = -1, None
    for rx, fmt in WORKS:
        for m in re.finditer(rx, before):
            if m.end() > best:
                best, key = m.end(), fmt.format(*m.groups()) if m.groups() else fmt
    if key is None:
        m = re.search(r"^\s*((?:De|In|Contra|Responsio|Expositio|Compendium)\b[^()]*?)\s*\($", before)
        if m:
            key = " ".join(m[1].split()[:5])
    return key


def arist_of(before):
    best, key = -1, None
    for rx, code in ARIST:
        for m in re.finditer(rx, before):
            if m.end() > best:
                best, key = m.end(), code
    return key


def sigla_cites(text):
    """(siglum, volume, page, offset, raw) for each Pa/Le citation and each l. c. page
    (siglum 'l. c.'), in text order."""
    ms = [(m.start(), m[1], m[2], int(m[3]), m[0]) for m in re.finditer(r"\b(Pa|Le) ([IVXLC]+)\.? (\d+)", text)]
    ms += [(m.start(), "l. c.", None, int(m[1]), m[0]) for m in re.finditer(r"\bl\. c\. (\d+)", text)]
    for off, sig, vol, page, raw in sorted(ms):
        yield sig, vol, page, off, raw


def detect(text, guide, layer, work_at=None, arist_at=None):
    """Departures in one text: [(kind, offset, found, normal, detail)]."""
    out = []
    abbr = guide["abbreviations"]
    known = set(abbr)
    sent_end = lambda prev: bool(re.search(r"[.?!:]$", prev)) and not re.fullmatch(r"\d+\.|[IVXLC]+\.", prev) \
        and prev not in known and not prev.endswith("¶")
    toks = [(m.group(), m.start()) for m in re.finditer(r"\S+", text)]
    starts = [s for _, s in toks]
    for form, a in abbr.items():
        if " " in form or not form.endswith(".") or not form[0].islower():
            continue
        base = form[:-1]
        # case: same letters, other case, before a number, not at a sentence start
        for m in re.finditer(r"(?<![\w.])(" + re.escape(base) + r")\.(?=\s+\d)", text, re.I):
            if m[1] == base or (m[1].isupper() and len(m[1]) > 1):
                continue
            k = bisect.bisect_left(starts, m.start())
            if k and not sent_end(toks[k - 1][0]) and m[1] + "." not in known:
                out.append(("abbr-case", m.start(), m[1] + ".", form, ""))
        # no period before a number
        if a.get("numeric"):
            for m in re.finditer(r"(?<![\w.])" + re.escape(base) + r"(?=,?\s+\d+\.)", text):
                if not (form == "c." and layer == "body"):
                    out.append(("missing-period", m.start(), m[0], form, "abbreviation without its period"))
            for m in re.finditer(r"(?<![\w.])" + re.escape(form) + r"\d", text):
                out.append(("missing-period", m.start(), m[0], form + " N", "no space after the abbreviation"))
    # a number in a citation chain that lacks its period before the next abbreviation
    for m in re.finditer(r"(?<![\w.])(?:q|art|lect|cap|dist|disp|opusc|tract|sect|dub|n)\. (\d+)(?= (?:q|art|lect|cap|dist|disp|ad|n|sect|tract|dub)\. ?\d)", text):
        out.append(("missing-period", m.start(1), m[1], m[1] + ".", "number without its period inside a citation"))
    # number format by slot
    for slot, tok, off in slot_hits(text):
        norm = guide["slots"].get(layer, {}).get(slot)
        if not norm or norm["share"] < 0.95 or norm["n"] < 20:
            continue
        got = classify_num(tok)
        if got in ("arabic", "roman") and got != norm["format"]:
            out.append(("number-format", off, f"{slot} {tok}", f"{slot} <{norm['format']}>", f"slot is {norm['format']} in {norm['share']:.0%} of {norm['n']}"))
        elif got == "letter-for-digit":
            out.append(("number-format", off, f"{slot} {tok}", f"{slot} <{norm['format']}>", "a letter where a digit belongs"))
    # unknown dotted word before a number, close to a known form
    if layer == "body":
        rare = guide.get("rare_dotted", {})
        for m in re.finditer(r"(?<![\w.])([A-Za-z]{2,12})\.(?=\s+\d)", text):
            w = m[1] + "."
            if w in known or w.lower() in known or w.capitalize() in known:
                continue
            near = difflib.get_close_matches(w, [f for f in known if len(f) > 3], n=1, cutoff=0.75)
            common = guide.get("_common", set())
            if near and (w not in rare or rare[w] <= 2) and (near[0][:-1].startswith(m[1]) or
                                                             (not lex().ok(m[1]) and m[1].lower() not in common)):
                out.append(("abbr-spelling", m.start(), w, near[0], "unknown dotted word before a number"))
    if layer == "note":
        for m in re.finditer(r"(?:(?<=¶ )|(?<=; )|(?<=\()|(?<=cf\. )|(?<=Cf\. )|(?<=Thom\. ))1\. c\.(?= ¶|$|\s*\)| \d+(?: ?[ab]\b|\. n\.|[-,]|\. sq|\. Cf))", text):
            out.append(("lc-digit", m.start(), "1. c.", "l. c.", "Reiser's notes write l. c. (loco citato)"))
    # pattern grammar
    for p in guide["patterns"]:
        if p["layer"] != layer or not p.get("flag_variants"):
            continue
        full = [(m.start(), m.end()) for m in re.finditer(p["regex"], text, re.M)]
        fs = [s for s, _ in full]
        for m in re.finditer(p["anchor"], text, re.M):
            k = bisect.bisect_right(fs, m.start()) - 1
            if k >= 0 and full[k][0] <= m.start() < full[k][1]:
                continue
            out.append(("pattern-variant", m.start(), text[m.start():m.start() + 40].split(" ¶")[0], p["name"], p["regex"]))
    # edition volumes and sequences (notes)
    if layer == "note":
        vols = guide["volumes"]
        prev = []          # recent (siglum, volume, page, offset)
        last = None
        for sig, vol, page, off, raw in sigla_cites(text):
            if sig == "l. c.":
                if last is None:
                    continue
                sig, vol = last
            else:
                last = (sig, vol)
                clause = re.split(r";", text[:off])[-1]
                work = None if re.search(r"\bcf\.", clause, re.I) else (work_at(off) if work_at else None)
                usual = vols.get(sig, {}).get(work) if work else None
                if usual and usual["usual"] and vol != usual["usual"] and usual["share"] >= 0.8 and usual["n"] >= 3:
                    out.append(("volume", off, f"{sig} {vol}.", f"{sig} {usual['usual']}.", f"{work}: {sig} {usual['usual']} in {usual['n_usual']} of {usual['n']}"))
            if raw.startswith("Pa") or raw.startswith("Le"):   # "l. c." often points at another volume
                prev.append((sig, vol, page, off, raw))
        for i in range(1, len(prev) - 1):
            a, b, c = prev[i - 1], prev[i], prev[i + 1]
            # neighbours close together, the middle one far from both: a digit misread or misprinted
            if a[:2] == b[:2] == c[:2] and a[2] <= c[2] and c[2] - a[2] <= 15 and min(abs(b[2] - a[2]), abs(b[2] - c[2])) >= 30:
                out.append(("sequence", b[3], b[4], f"between {a[2]} and {c[2]}",
                            f"neighbours {a[2]}, {c[2]} in {b[0]} {b[1] or ''}".strip()))
        # Bekker page against the cited Aristotle work
        ranges = guide.get("bekker_ranges", {})
        for m in re.finditer(r"(?<!p\. )\b(\d{1,4}) ([ab]) (\d{1,2})\b", text):
            code = arist_at(m.start()) if arist_at else None
            if code in ranges:
                lo, hi = ranges[code]
                pg = int(m[1])
                if not lo <= pg <= hi:
                    out.append(("bekker-work", m.start(), m[0], f"{code} {lo}-{hi}", f"Bekker page outside {code}"))
    # enumerations that run backwards inside one citation: "art. 3. et 2."
    for m in re.finditer(r"(?<![\w.])(q|art|lect|cap|c|dist|sect)\. (\d+)\.,? (?:et )?(\d+)\.(?! (?:p|2)\.)", text):
        # a new citation starting there ("art. 9. et 1. Contra Gent.", "q. 11. 1. partis") is not a list
        if int(m[3]) <= int(m[2]) and not re.match(r"\s*(?:[A-Z]|\d|(?:q|art|lect|cap|c|dist|p|n|de|partis|libri|in)\b)", text[m.end():m.end() + 8]):
            out.append(("sequence", m.start(), m[0], f"{m[1]}. {m[2]}. et {int(m[2]) + 1}.", "a listed number not above the one before it"))
    return out


# ---------------------------------------------------------------- build
def count_streams(st):
    """Counts and examples for citations.json."""
    abbr = {}
    for form, (exp, numeric) in ABBR.items():
        rx = form_re(form)
        e = {"expansion": exp, "numeric": numeric, "vn_count": {}, "print_count": {}, "variants": {}}
        for (layer, src), s in st.items():
            n = len(re.findall(rx, s.text))
            if src == "ours":
                e["vn_count"][layer] = n
            else:
                e["print_count"].setdefault(src, 0)
                e["print_count"][src] += n
        e["vn_total"] = sum(e["vn_count"].values())
        abbr[form] = e
    # drop forms that never occur in VN
    abbr = {f: e for f, e in abbr.items() if e["vn_total"]}
    pats = []
    for name, layer, anchor, rx in PATTERNS:
        s = st[(layer, "ours")]
        ms = list(re.finditer(rx, s.text, re.M))
        an = list(re.finditer(anchor, s.text, re.M))
        ex = [{"id": s.id_at(m.start()), "text": m[0]} for m in ms[:: max(1, len(ms) // 4)][:4]]
        pats.append({"name": name, "layer": layer, "anchor": anchor, "regex": rx, "count": len(ms), "anchors": len(an),
                     "print_count": {r: len(re.findall(rx, st[(layer, r)].text, re.M)) for r in READERS},
                     "examples": ex})
    slots = {}
    for layer in ("body", "note"):
        c = collections.defaultdict(collections.Counter)
        for slot, tok, _ in slot_hits(st[(layer, "ours")].text):
            c[slot][classify_num(tok)] += 1
        slots[layer] = {}
        for slot, cc in c.items():
            fmt, n = max(((k, v) for k, v in cc.items() if k in ("arabic", "roman")), key=lambda x: x[1], default=(None, 0))
            num = cc["arabic"] + cc["roman"]
            slots[layer][slot] = {"format": fmt, "share": round(n / num, 3) if num else 0, "n": num, "all": dict(cc)}
    return abbr, pats, slots


def volumes_of(notes):
    """siglum -> work -> volume counts, from VN's notes (work named in the note or the text before it)."""
    v = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    ex = collections.defaultdict(list)
    for n in notes:
        t = n["text"]
        for sig, vol, page, off, _ in sigla_cites(t):
            if sig == "l. c.":
                continue
            before = re.split(r"[;]", t[:off])[-1]
            work = work_of(before) or work_of(n["ctx"] + " " + before)
            if work:
                v[sig][work][vol] += 1
                ex[(sig, work, vol)].append(n["ids"][len(t[:off].split())] if len(n["ids"]) > len(t[:off].split()) else None)
    out = {}
    for sig, works in v.items():
        out[sig] = {}
        for work, c in sorted(works.items()):
            vol, k = c.most_common(1)[0]
            n = sum(c.values())
            out[sig][work] = {"usual": vol, "n_usual": k, "n": n, "share": round(k / n, 3), "all": dict(c),
                              "varies": k / n < 0.8,
                              "minority_ids": {vv: [i for i in ex[(sig, work, vv)] if i][:8] for vv in c if vv != vol}}
    return out


def bekker_ranges():
    import bekker_notes
    chap, _ = bekker_notes.bekker_index()
    r = {}
    for (page, col), xs in chap.items():
        for work, *_ in xs:
            lo, hi = r.get(work, (page, page))
            r[work] = (min(lo, page), max(hi, page))
    return r


def note_contexts(notes, text_stream):
    """Offset -> (work, Aristotle work) lookups for the ours note stream."""
    spans = []
    pos = 0
    t = text_stream.text
    for n in notes:
        k = t.find(fold(n["text"])[:30], pos) if n["text"] else -1
        if k < 0:
            continue
        spans.append((k, n)); pos = k + 1
    ks = [k for k, _ in spans]

    def find(off):
        j = bisect.bisect_right(ks, off) - 1
        return spans[j] if j >= 0 else (0, None)

    def work_at(off):
        k, n = find(off)
        if n is None:
            return None
        before = re.split(r";", t[k:off])[-1]
        return work_of(before) or work_of(n["ctx"] + " " + before)

    def arist_at(off):
        k, n = find(off)
        if n is None:
            return None
        return arist_of(t[k:off]) or arist_of(n["ctx"])
    return work_at, arist_at


def rare_dotted(st):
    c = collections.Counter(m[1] + "." for m in re.finditer(r"(?<![\w.])([A-Za-z]{2,12})\.(?=\s+\d)", st[("body", "ours")].text))
    return dict(c)


def build():
    lines, body, notel, notes, rec = load()
    st = streams(lines, body, notel, notes, rec)
    abbr, pats, slots = count_streams(st)
    guide = {"abbreviations": abbr, "patterns": pats, "slots": slots, "volumes": volumes_of(notes),
             "sigla": {k: {"stands_for": v, "source_line": SIGLA_SRC.get(k)} for k, v in SIGLA.items()},
             "bekker_ranges": {k: list(v) for k, v in sorted(bekker_ranges().items())},
             "rare_dotted": rare_dotted(st)}
    for p in guide["patterns"]:
        p["flag_variants"] = p["name"] in FLAG_VARIANTS
    # variants of each abbreviation, found by the detectors on our text
    for (layer, src), s in st.items():
        if src != "ours":
            continue
        for kind, off, found, normal, _ in detect(s.text, guide, layer):
            if kind in ("abbr-case", "missing-period", "abbr-spelling") and normal.split(" ")[0] in guide["abbreviations"]:
                guide["abbreviations"][normal.split(" ")[0]]["variants"].setdefault(found, []).append(s.id_at(off))
    for e in guide["abbreviations"].values():
        e["variants"] = {k: v[:10] + ([f"... {len(v)} in all"] if len(v) > 10 else []) for k, v in e["variants"].items()}
    # number formats and marks
    guide["numbers"] = {
        "ordinals_body": {w: len(re.findall(rf"\b{w}\b", st[("body", "ours")].text, re.I)) for w in ORDINALS},
        "vn_daggers_body": sum(lines[i]["ours"].count("†") for i in body),
        "opus_superscripts_body": sum(len(re.findall(r"[¹²³⁴⁵⁶⁷⁸⁹⁰]+", lines[i].get("opus", ""))) for i in body),
        "kraken_superscripts_body": sum(len(re.findall(r"[¹²³⁴⁵⁶⁷⁸⁹⁰]+", lines[i].get("kraken", ""))) for i in body),
        "vn_notes": len(notes), "print_note_lines": len(notel),
        "note_lines_with_ours": sum(1 for i in notel if lines[i]["ours"]),
        "vn_note_tokens_unplaced": sum(1 for n in notes for i in n["ids"] if i is None),
    }
    GUIDE.parent.mkdir(parents=True, exist_ok=True)
    GUIDE.write_text(json.dumps(guide, ensure_ascii=False, indent=1))
    print(f"examined {len(body)} body lines, {len(notel)} note lines, {len(notes)} VN notes")
    print(f"{len(abbr)} abbreviation forms, {len(pats)} patterns -> {GUIDE}")
    return guide


FLAG_VARIANTS = {"Parma (Pa)", "Leonina (Le)", "Phil. nat. (own)", "Logica (own)", "Summa theologiae",
                 "Summa tot. Log. Arist.", "Aristotle work + c. + Bekker", "S. Thom. lect. + edition"}


# ---------------------------------------------------------------- sweep
def agrees(found, normal, line, kind=""):
    """Do the readings of the line have our text there? yes / no / unclear, and per reader.
    kraken and Calamari cannot tell l from 1 in this type: for lc-digit only Opus votes."""
    f = re.sub(r"\s+", "", fold(found))
    nm = re.sub(r"\s+", "", re.sub(r"<[^>]*>", "", fold(normal)))
    per = {}
    for r in (("opus",) if kind == "lc-digit" else READERS):
        t = re.sub(r"\s+", "", fold(line.get(r, "")))
        if not t:
            continue
        per[r] = True if f and f in t else (False if nm and nm in t else None)
    votes = [v for v in per.values() if v is not None]
    if not votes:
        return "unclear", per
    yes = sum(votes)
    return ("yes" if yes * 2 > len(votes) else "no" if yes * 2 < len(votes) else "unclear"), per


def sweep(guide):
    lines, body, notel, notes, rec = load()
    st = streams(lines, body, notel, notes, rec)
    work_at, arist_at = note_contexts(notes, st[("note", "ours")])
    ranges = guide["bekker_ranges"]
    flags, tally, seen = [], collections.Counter(), {}
    words = collections.Counter(w.lower() for w in re.findall(r"[A-Za-z]+(?![\w.])", st[("body", "ours")].text))
    guide["_common"] = {w for w, n in words.items() if n >= 20}
    examined = collections.Counter()
    for (layer, src), s in st.items():
        examined[f"{layer} {src} characters"] = len(s.text)
        if src == "ours":
            hits = detect(s.text, guide, layer, work_at, arist_at)
        else:
            # a reader's note stream: the work at an offset is the work our notes cite on that line
            def w_at(off, s=s):
                i = s.id_at(off)
                return line_work.get(i)
            def a_at(off, s=s):
                return line_arist.get(s.id_at(off))
            hits = detect(s.text, guide, layer, w_at, a_at) if layer == "body" or line_work else []
        for kind, off, found, normal, detail in hits:
            i = s.id_at(off)
            seen.setdefault((src, i, kind, re.sub(r"\s+", "", found)), (found, normal, detail, layer))
        if (layer, src) == ("note", "ours"):
            line_work, line_arist = {}, {}
            for sig, vol, page, off, _ in sigla_cites(s.text):
                i = s.id_at(off)
                if sig != "l. c.":
                    line_work.setdefault(i, work_at(off))
            for m in re.finditer(r"\b\d{1,4} [ab] \d", s.text):
                line_arist.setdefault(s.id_at(m.start()), arist_at(m.start()))
    unplaced = sum(1 for (src, i, k, f) in seen if src == "ours" and i == "unplaced")
    ours = {(i, k, f): v for (src, i, k, f), v in seen.items() if src == "ours" and i != "unplaced"}
    for (i, kind, f), (found, normal, detail, layer) in ours.items():
        line = lines.get(i, {})
        verdict, per = agrees(found, normal, line, kind)
        flags.append({"id": i, "kind": kind, "side": "ours", "found": found, "normal": normal, "detail": detail,
                      "ours": line.get("ours", ""), "kraken": line.get("kraken", ""), "opus": line.get("opus", ""),
                      "cal": line.get("cal", ""), "print_agrees": verdict, "readers": per})
    # departures only the readings show: two readers on one line. Only kinds a single line can
    # show: the print's full-width note lines are cut into L and R halves, so a citation that
    # crosses the cut breaks apart in the readings (pattern, volume, and sequence checks there
    # would flag the cut, not the print).
    by = collections.defaultdict(list)
    line_kinds = {"abbr-case", "abbr-spelling", "missing-period", "number-format", "lc-digit"}
    for (src, i, kind, f), v in seen.items():
        if src != "ours" and (i, kind, f) not in ours and kind in line_kinds:
            by[(i, kind, f)].append((src, v))
    for (i, kind, f), xs in by.items():
        srcs = {s for s, _ in xs}
        if len(srcs) < 2 or (kind in ("lc-digit", "abbr-spelling") and "opus" not in srcs):
            continue
        found, normal, detail, layer = xs[0][1]
        line = lines.get(i, {})
        flags.append({"id": i, "kind": kind, "side": "print", "found": found, "normal": normal, "detail": detail,
                      "readers_with_it": sorted(s for s, _ in xs), "ours": line.get("ours", ""),
                      "kraken": line.get("kraken", ""), "opus": line.get("opus", ""), "cal": line.get("cal", ""),
                      "print_agrees": "no"})
    flags.sort(key=lambda x: (x["id"] or "", x["kind"]))
    for x in flags:
        tally[f"{x['kind']} ({x['side']})"] += 1
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "flags.jsonl", "w") as f:
        for x in flags:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    print(f"examined {len(body)} body lines, {len(notel)} note lines, {len(notes)} VN notes;",
          ", ".join(f"{k} {v}" for k, v in sorted(examined.items())))
    for k, v in sorted(tally.items()):
        print(f"{v:>6}  {k}")
    pa = collections.Counter((x["side"], x["print_agrees"]) for x in flags)
    print("print agrees with ours:", dict(pa))
    print(f"{unplaced} departures in VN notes the alignment could not place on a print line (not flagged)")
    print(len(flags), "flags ->", OUT / "flags.jsonl")


# ---------------------------------------------------------------- selftest
def selftest():
    guide = {
        "abbreviations": {f: {"numeric": n} for f, (_, n) in ABBR.items()},
        "slots": {"body": {"q.": {"format": "arabic", "share": 1.0, "n": 500}, "art.": {"format": "arabic", "share": 1.0, "n": 500}},
                  "note": {"Pa": {"format": "roman", "share": 1.0, "n": 500}, "n.": {"format": "arabic", "share": 1.0, "n": 200}}},
        "patterns": [{"name": n, "layer": l, "anchor": a, "regex": r, "flag_variants": n in FLAG_VARIANTS} for n, l, a, r in PATTERNS],
        "volumes": {"Pa": {"In Metaph.": {"usual": "XX", "n_usual": 50, "n": 50, "share": 1.0}}},
        "bekker_ranges": {"Meta": [980, 1093], "Int": [16, 24]},
        "rare_dotted": {},
    }
    kinds = lambda t, layer, **kw: sorted({k for k, *_ in detect(t, guide, layer, **kw)})
    # failing cases first
    assert kinds("ut D. Thomas 1. p. Q. 14. art. 4. docet", "body") == ["abbr-case"], kinds("ut D. Thomas 1. p. Q. 14. art. 4. docet", "body")
    assert "missing-period" in kinds("ut dicit 1. p. q. 14 art. 4. docet", "body")
    assert "missing-period" in kinds("ut dicit 1. p. q. 14. art 4. docet", "body")
    assert "number-format" in kinds("ut dicit 1. p. q. XIV. art. 4. docet", "body")
    assert "number-format" in kinds("Pa 20. 450 b.", "note")
    assert "abbr-spelling" in kinds("ut D. Thomas 1. Periherm. lcct. 5. docet", "body")
    assert "lc-digit" in kinds("¶ 1. c. 34. n. 4.", "note")
    assert "lc-digit" in kinds("¶ Le I. 9. n. 6. ¶ 1. c. ¶", "note")
    assert "lc-digit" not in kinds("¶ Summul. lib. 1. c. 10. ¶ Rhet. I. c. 4. (1359 b 10).", "note")
    assert "pattern-variant" in kinds("¶ Le I. 37 n. 8.", "note")
    assert "abbr-spelling" in kinds("et in opus. 48. tract. 1.", "body")
    assert "abbr-spelling" not in kinds("res absolutas. 2. Ergo", "body")
    assert "pattern-variant" in kinds("¶ Phil. nat. p. 4. q. 12. art. 1.", "note")
    assert "volume" in kinds("¶ Pa XXI. 449 b.", "note", work_at=lambda o: "In Metaph.")
    assert "bekker-work" in kinds("¶ Metaph. c. 4. (127 b 25).", "note", arist_at=lambda o: "Meta")
    assert "sequence" in kinds("¶ Le I. 20. n. 1. ¶ Le I. 88. n. 2. ¶ Le I. 22. n. 3.", "note")
    assert "sequence" not in kinds("¶ Le I. 23. n. 1. ¶ Le I. 28. n. 2. ¶ Le I. 25. n. 3.", "note")
    assert "sequence" not in kinds("art. 9. et 1. Contra Gent. cap. 3. et lect. 1. et 1. Poster.", "body")
    assert "volume" not in kinds("¶ Pa XX. 59 b; cf. Pa XXI. 168 b.", "note", work_at=lambda o: "In Metaph.")
    assert "bekker-work" not in kinds("¶ Le I. 28. n. 22. Vide p. 122 a 5.", "note", arist_at=lambda o: "Int")
    assert arist_of("Et in lib. 2. de Coelo") == "Cael"
    assert "sequence" in kinds("ut dicit q. 14. art. 4. et 3. docet", "body")
    # clean text passes
    clean_body = "ut D. Thomas 1. p. q. 14. art. 4. et 5. docet, et 1. Periherm. lect. 5. Sed contra"
    assert kinds(clean_body, "body") == [], detect(clean_body, guide, "body")
    clean_note = "¶ Pa XX. 449 b. ¶ Le I. 20. n. 1. ¶ Le I. 21. n. 2. ¶ Le I. 22. n. 3. ¶ l. c. 34. n. 4. ¶ Phil. nat. 1. p. q. 4. art. 2."
    assert kinds(clean_note, "note", work_at=lambda o: "In Metaph.", arist_at=lambda o: "Meta") == [], \
        detect(clean_note, guide, "note", work_at=lambda o: "In Metaph.", arist_at=lambda o: "Meta")
    assert work_of("ut docet D. Thomas 1. p. q. 14. art. 2. et q. 3. de Veritate art. 1.") == "De veritate"
    assert work_of("D. Thomas 7. Metaph. lect. 4.") == "In Metaph."
    assert work_of("in 3. dist. 6. q. 1. art. 3.") == "Sent. 3"
    s = Stream([("a", "Me-"), ("b", "taph. lect. 4.")], hyphen=True)
    assert s.text == "Metaph. lect. 4." and s.id_at(0) == "a" and s.id_at(9) == "b", (s.text, s.id_at(9))
    assert agrees("1. c.", "l. c.", {"kraken": "4) 1. c. 34.", "opus": "4) l. c. 34.", "cal": "4) l. c. 34."})[0] == "no"
    assert agrees("1. c.", "l. c.", {"kraken": "4) 1. c. 34.", "opus": "4) l. c. 34.", "cal": "4) 1. c. 34."}, "lc-digit")[0] == "no"
    assert agrees("Pa XXI.", "Pa XX.", {"kraken": "Pa XXI. 449", "opus": "Pa XXI. 449 b"})[0] == "yes"
    print("selftest passed")


def main():
    selftest()
    if "--selftest" in sys.argv:
        return
    if "--build" in sys.argv:
        build()
        return
    if not GUIDE.exists():
        raise SystemExit(f"no {GUIDE}: run --build first")
    sweep(json.loads(GUIDE.read_text()))


if __name__ == "__main__":
    main()
