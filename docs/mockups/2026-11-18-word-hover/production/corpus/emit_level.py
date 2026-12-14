"""Level-column anchors for the reader: one file per book, every translation with links (2026-12-05, John 22:19
"Wire it up to the site").

  python3 -I production/corpus/emit_level.py [<out dir>]   # default production/corpus/level/<Work>/book-NN.json

Sources, best first for each translation: Opus with Codex merged (Ethics Ostwald: merged3/; the Organon:
organon/merged/), Opus alone (Ethics Ross and Peters: ethics/; Topics and SE: topse/; Poetics: poetics/), then
the Haiku run (corpus/). An anchor is a unit's first Greek token with its first Literal English word.

File: {"v": 1, "t": {<key>: {"src": "opus+codex"|"opus"|"haiku", "a": [[column, "line", tok, chapter, word, "text"], ...]}}}
  key      the reader's slot: "english", "secondary", "third", or "overlay:<translation id>"
  column, "line", tok   the Greek token: line anchor L<column>-<line>, the tok-th token of that line (book JSON order)
  chapter, word, text   the English word: the word-th word (regex [A-Za-z’'-]+, footnote and section markers
                        removed) of that chapter's English in this translation, and the word itself
Anchors are filtered to the longest run increasing in both Greek and English order, then thinned to one in THIN.
"""
import json, re, sys, glob, difflib, collections
from pathlib import Path

H = Path(__file__).parent; PROD = H.parent; HERE = PROD.parent
SRC = Path.home() / "Developer/word-hover-cuts/corpus/src-2026-12-05"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else H / "level"
THIN = 2
WORD = re.compile(r"[A-Za-z’'-]+"); FN = re.compile(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]")
WORKS_TS = (PROD.parents[3] / "shared/lib/works.ts").read_text()

def trans_ids(work):
    """The work's translations as (id, slot) from shared/lib/works.ts."""
    m = re.search(r"\bid:\s*'" + re.escape(work) + r"'.*?translations:\s*\[(.*?)\]", WORKS_TS, re.S)
    return re.findall(r"\{\s*id:\s*'([^']+)'[^}]*?slot:\s*'([^']+)'", m.group(1)) if m else []

def key_for(work, slot_field, translator):
    """The reader key for a cut: slot field as cut.py names it, or a translator id (organon, topse, poetics, ethics)."""
    ts = trans_ids(work)
    if slot_field in ("english", "third"): return slot_field
    if slot_field == "ross": return "secondary"
    if slot_field == "peters": return "overlay:peters"
    for tid, slot in ts:   # a translator id
        if tid == translator: return "overlay:" + tid if slot == "overlay" else slot
    raise KeyError(f"{work}: no translation {slot_field or translator} in works.ts ({ts})")

books = {}
def book(work, n):
    k = (work, n)
    if k not in books: books[k] = json.loads((SRC / f"{work}-{n:02d}.json").read_text())
    return books[k]

lineidx = {}
def lines_of(work):
    """lid ('1103a14') -> (book, column, 'line', segment index) for every book of the work."""
    if work not in lineidx:
        m = {}
        for f in sorted(SRC.glob(f"{work}-[0-9][0-9].json")):
            n = int(f.stem.rsplit("-", 1)[1]); b = book(work, n)
            for si, s in enumerate(b["segments"]):
                col = s["id"].split(":")[1]
                for l in s["greek"]:
                    ln = f"{l['n']}{l.get('sub', '')}"; m[f"{col}{ln}"] = (n, s.get("column", col), ln, si)
        lineidx[work] = m
    return lineidx[work]

def pieces(s, key):
    if key == "english":
        e = s.get("english") or {}; t = e.get("text", "") if isinstance(e, dict) else ""
        if not t: return []
        cuts = sorted((c.get("engOffset") or 0, str(c["chapter"])) for c in (s.get("chapterStarts") or []) if c.get("engOffset") is not None)
        out, prev, ch = [], 0, None
        for off, c in cuts:
            if off > prev: out.append((ch, t[prev:off]))
            prev, ch = off, c
        out.append((ch, t[prev:])); return out
    field = {"secondary": "ross", "third": "third"}.get(key)
    ps = (s.get(field) or s.get("secondary") or []) if key == "secondary" else (s.get(field) or []) if field else ((s.get("overlays") or {}).get(key.split(":", 1)[1]) or [])
    return [(str(p["chapter"]), p.get("text", "")) for p in ps]

reader_words = {}
def words_of(work, n, key):
    """The reader's English words for one book and translation: [(chapter, index in chapter, word, segment)] in page order."""
    k = (work, n, key)
    if k not in reader_words:
        cur, out, cnt = None, [], collections.Counter()
        for si, s in enumerate(book(work, n)["segments"]):
            for ch, txt in pieces(s, key):
                ch = ch if ch is not None else cur; cur = ch
                for w in WORD.findall(FN.sub("", txt)):
                    out.append((ch, cnt[ch], w, si)); cnt[ch] += 1
        reader_words[k] = out
    return reader_words[k]

def lis(pts):
    """Longest run increasing in both coordinates (pts sorted by the first)."""
    import bisect
    tails, idx, prev = [], [], [-1] * len(pts)
    for i, (_, y) in enumerate(pts):
        j = bisect.bisect_left([pts[t][1] for t in tails], y)
        if j: prev[i] = tails[j - 1]
        if j == len(tails): tails.append(i)
        else: tails[j] = i
    out, i = [], tails[-1] if tails else -1
    while i >= 0: out.append(pts[i]); i = prev[i]
    return out[::-1]

acc = collections.defaultdict(lambda: collections.defaultdict(list))   # (work, book) -> key -> anchors
src_of = {}; stats = collections.Counter(); miss = collections.Counter()
def take(work, cut_path, units, key, src):
    cut = json.loads(Path(cut_path).read_text()); L = lines_of(work)
    gpos = {}
    for g, _ in cut["greek"]:
        lid, i = g.rsplit(".", 1)
        if lid in L: gpos[g] = (L[lid], int(i))
    if not gpos: miss["no greek"] += 1; return
    bn = collections.Counter(v[0][0] for v in gpos.values()).most_common(1)[0][0]
    rw = words_of(work, bn, key)
    if not rw: miss[f"no reader English {work} {key}"] += 1; return
    # cut words -> reader words, by difflib over the reader words of the segments the cut's Greek spans, one either side
    sis = [v[0][3] for v in gpos.values() if v[0][0] == bn]; lo_s, hi_s = min(sis) - 1, max(sis) + 1
    win = [j for j, r in enumerate(rw) if lo_s <= r[3] <= hi_s]
    cw = cut["words"]
    sm = difflib.SequenceMatcher(a=[w.lower() for w in cw], b=[rw[j][2].lower() for j in win], autojunk=False)
    m = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size): m[blk.a + k] = win[blk.b + k]
    stats["cut words"] += len(cw); stats["mapped words"] += len(m)
    for u in units:
        gs = [gpos[g] for g in u["g"] if g in gpos]; lit = [x for x in u.get("lit", []) if x in m]
        if not gs or not lit: continue
        (b_, col, ln, si), tok = min(gs, key=lambda v: (v[0][3], v[0][2], v[1]))
        j = m[min(lit)]; ch, wi, w, _ = rw[j]
        acc[(work, bn)][key].append((si, ln, tok, j, [col, ln, tok, ch, wi, w]))
    src_of[(work, bn, key)] = src

def parts(pattern):
    return [u for f in sorted(glob.glob(pattern), key=lambda f: int(re.search(r"-p(\d+)-", f).group(1)))
            for u in (json.load(open(f)).get("units") or [])]

# Haiku corpus: <Work>-BB-CC-<slot>
for c in sorted(glob.glob(str(H / "cuts/*.json"))):
    st = Path(c).stem; work, _, _, slot = st.split("-", 3)
    take(work, c, parts(str(H / f"out/{st}-p*-claude-haiku-5-5.json")), key_for(work, slot, None), "haiku")
# Ethics Ostwald I.3-5, Opus v6 alone (the hand-checked chapters: test-i3..5, cut before the production cuts, whose
# Greek ids add the Bekker page and whose words are the same). Before the merged chapters, so the book keeps their label.
for n in (3, 4, 5):
    old = json.load(open(HERE / f"test-i{n}/i{n}.json")); new = PROD / "cuts" / f"en-1-{n}.json"
    full = {a[0]: b[0] for a, b in zip(old["greek"], json.load(open(new))["greek"])}
    units = [{**u, "g": [full[g] for g in u["g"] if g in full]} for u in json.load(open(HERE / f"test-i{n}/out6-i{n}-claude-opus-5-5.json"))["units"]]
    take("EN", new, units, "third", "opus")
# Ethics Ostwald, Opus with Codex
for c in sorted(glob.glob(str(PROD / "merged3/en-*.json"))):
    st = Path(c).stem
    if (PROD / "cuts" / f"{st}.json").exists(): take("EN", PROD / "cuts" / f"{st}.json", json.load(open(c))["units"], "third", "opus+codex")
# the Organon, Opus with Codex: <Work><B>-<col>-<trans>
for c in sorted(glob.glob(str(PROD / "organon/merged/*.json"))):
    st = Path(c).stem; work = re.match(r"[A-Za-z]+", st).group(); tr = st.rsplit("-", 1)[1]
    take(work, PROD / "organon/cuts" / f"{st}.json", json.load(open(c))["units"], key_for(work, None, tr), "opus+codex")
# Opus alone: Ethics Ross and Peters, Topics and SE, Poetics
for d, rx in (("ethics", r"(EN)\d+-\d+-(\w+)"), ("topse", r"([A-Za-z]+?)\d+-\d+-(\w+)"), ("poetics", r"(Poet)-\d+-(\w+)")):
    for c in sorted(glob.glob(str(PROD / d / "cuts/*.json"))):
        st = Path(c).stem; work = re.match(rx, st).group(1); tr = st.rsplit("-", 1)[1]   # EN6-01-02-ross: VI.1-2 joined
        key = {"ross": "secondary", "peters": "overlay:peters"}.get(tr) if work == "EN" else key_for(work, None, tr)
        take(work, c, parts(str(PROD / d / f"out/{st}-p*-opus.json")), key, "opus")

OUT.mkdir(parents=True, exist_ok=True); total = files = 0
for (work, bn), per in sorted(acc.items()):
    doc = {"v": 1, "t": {}}
    for key, rows in per.items():
        rows.sort(key=lambda r: (r[0], r[1].zfill(6), r[2]))
        run = lis([(i, r[3]) for i, r in enumerate(rows)])
        keep = [rows[i][4] for i, _ in run][::THIN]
        doc["t"][key] = {"src": src_of[(work, bn, key)], "a": keep}; total += len(keep)
    (OUT / work).mkdir(exist_ok=True)
    (OUT / work / f"book-{bn:02d}.json").write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":"))); files += 1
size = sum(f.stat().st_size for f in OUT.rglob("*.json"))
print(f"{files} book files, {total:,} anchors, {size / 2**20:.1f} MB; cut words mapped {stats['mapped words']:,}/{stats['cut words']:,}; misses {dict(miss)}")
