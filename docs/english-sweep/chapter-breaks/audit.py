"""Find chapters that a translator starts at another place than our Greek does.

  python3 -I docs/english-sweep/chapter-breaks/audit.py <dir of live book files> <out.json> [--min 5]

<dir> holds the live book files as <Work>-<book, 2 digits>.json (see README). For every chapter of every
translation it reads the word links (docs/mockups/2026-11-18-word-hover/production/*/out), and at each chapter break
counts, on both sides, the Greek tokens with no English and the English words with no Greek.
The Organon's four first works were linked by Bekker column, not by chapter; there a break is
measured by links that cross it. The Ethics is left out (audited on its own).

It says what it could not examine: a chapter with no links, tokens the links do not know, or links
that point past the end of today's English.
"""
import collections, glob, json, re, sys
from pathlib import Path

PROD = Path(__file__).resolve().parents[2] / "mockups/2026-11-18-word-hover/production"
FN = re.compile(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]")
WORD = re.compile(r"[A-Za-z’'-]+")


def load(src):
    books = {}
    for f in sorted(Path(src).glob("*-[0-9][0-9].json")):
        w, b = f.stem.rsplit("-", 1)
        books[w, int(b)] = json.loads(f.read_text())["segments"]
    return books


def slots(segs):
    out = [k for k in ("english", "ross", "third") if any(s.get(k) for s in segs)]
    return out + sorted({"overlays." + o for s in segs for o in (s.get("overlays") or {})})


def starts_of(segs):
    return [(si, c["beforeLine"], c["wordIndex"], c.get("engOffset"), c["chapter"])
            for si, s in enumerate(segs) for c in s.get("chapterStarts") or []]


def greek_by_chapter(segs):
    """chapter -> [(token id, form)], in reading order; None holds what stands before the first start."""
    st = starts_of(segs); out = collections.OrderedDict(); text = {}
    for si, s in enumerate(segs):
        page = s["id"].split(":")[1]
        for l in s["greek"]:
            lid = f"{page}{l['n']}{l.get('sub', '')}"; text[lid] = l["text"]
            for i, t in enumerate(l["tokens"]):
                cur = None
                for x in st:
                    if x[:3] <= (si, l["n"], i): cur = x[4]
                out.setdefault(cur, []).append((f"{lid}.{i}", t["t"]))
    return out, text


def english_pieces(segs, slot):
    """[(chapter, column, raw text)] in reading order."""
    out = []
    if slot == "english":
        cur = None
        for s in segs:
            e = s.get("english")
            if not e: continue
            col = s["id"].split(":")[1]; at = 0
            for c in s.get("chapterStarts") or []:
                off = c.get("engOffset") or 0
                if off > at: out.append((cur, col, e["text"][at:off]))
                cur, at = c["chapter"], off
            out.append((cur, col, e["text"][at:]))
    else:
        for s in segs:
            v = (s.get("overlays") or {}).get(slot[9:]) if slot.startswith("overlays.") else s.get(slot)
            for p in v or []: out.append((p["chapter"], s["id"].split(":")[1], p["text"]))
    return out


def words(t): return WORD.findall(FN.sub("", t))


def edge(flags, share=0.15):
    """Longest run from the start in which at most `share` of the items are linked."""
    best = n = 0
    for i, f in enumerate(flags, 1):
        n += f
        if n <= share * i: best = i
    return best


def read_links(files):
    """Merge a chapter's part files (the last by name where a part was linked twice).
    -> {token: [english numbers]}, set of English numbers used."""
    by = collections.defaultdict(list)
    for f in files:
        stem, model = f.stem.rsplit("-", 1); by[stem].append((model, f))
    g, used = {}, set()
    for stem in by:
        for u in json.loads(max(by[stem])[1].read_text())["units"]:
            en = u["lit"] + u["loose"]
            for t in u["g"]: g.setdefault(t, []).extend(en)
            used.update(en); used.update(u["sup"])
    return g, used


def link_files(work, book, ch, slot):
    if work in ("Top", "SE"):
        n = "pickard" if slot == "english" else "owen"
        return list((PROD / "topse/out").glob(f"{work}{book}-{int(ch):02d}-{n}-p*.json"))
    if work == "Poet":
        return list((PROD / "poetics/out").glob(f"Poet-{int(ch):02d}-{'fyfe' if slot == 'english' else 'butcher'}-p*.json"))
    return list((PROD / "fable/out").glob(f"{work}-{book:02d}-{int(ch):02d}-{slot}-p*.json"))


ORG = {("Cat", "english"): "edghill", ("Cat", "ross"): "taylor", ("Cat", "overlays.owen"): "owen",
       ("Int", "english"): "edghill", ("Int", "ross"): "taylor", ("Int", "overlays.owen"): "owen",
       ("APr", "english"): "jenkinson", ("APr", "ross"): "owen",
       ("APo", "english"): "mure", ("APo", "ross"): "bouchier", ("APo", "third"): "owen"}


def run(src):
    books = load(src); rows, gaps, counts = [], [], []
    for (work, book), segs in books.items():
        if work == "EN": continue
        gr, text = greek_by_chapter(segs)
        chs = [c for c in gr if c is not None]
        for slot in slots(segs):
            pcs = english_pieces(segs, slot)
            en = collections.OrderedDict()
            for c, col, t in pcs: en.setdefault(c, []).extend(words(t))
            have = [c for c in en if c is not None and en[c]]
            counts.append({"work": work, "book": book, "slot": slot, "greek": len(chs), "english": len(have),
                           "missing": [c for c in chs if c not in have], "extra": [c for c in have if c not in chs]})
            if (work, slot) in ORG:
                organon(work, book, slot, segs, gr, pcs, rows, gaps); continue
            info = {}
            for c in chs:
                fs = link_files(work, book, c, slot)
                if not fs or c not in en: gaps.append([work, book, c, slot, "no links" if not fs else "no English"]); continue
                g, used = read_links(fs)
                ids = [i for i, _ in gr[c]]; w = en[c]
                unknown = [i for i in ids if i not in g]; gone = [i for i in g if i not in dict(gr[c])]
                past = max(used, default=0) - len(w) + 1
                if unknown or gone or past > 0:
                    gaps.append([work, book, c, slot, f"tokens unknown to the links {len(unknown)}, links to tokens not here {len(gone)}, past the end {max(past, 0)}"])
                gf = [bool(g.get(i)) or i in unknown for i in ids]; ef = [k in used for k in range(len(w))]
                info[c] = {"gs": edge(gf), "ge": edge(gf[::-1]), "es": edge(ef), "ee": edge(ef[::-1]),
                           "unk_s": sum(i in unknown for i in ids[:40]), "unk_e": sum(i in unknown for i in ids[-40:])}
            for a, b in zip([None] + chs, chs + [None]):
                A, B = info.get(a), info.get(b)
                rows.append({"work": work, "book": book, "slot": slot, "prev": a, "chapter": b,
                             "at": gr[b][0][0].rsplit(".", 1)[0] if b else None,
                             "greek_end": A["ge"] if A else None, "greek_start": B["gs"] if B else None,
                             "eng_end": A["ee"] if A else None, "eng_start": B["es"] if B else None})
    return rows, gaps, counts, books


def organon(work, book, slot, segs, gr, pcs, rows, gaps):
    name = ORG[work, slot]; pre = f"{work}{book}" if work in ("APr", "APo") else work
    order = [c for c in gr if c is not None]; rank = {c: i for i, c in enumerate(order)}
    chap = {t: rank.get(c, -1) for c in gr for t, _ in gr[c]}
    cross = collections.Counter(); seen = collections.Counter()
    for s in segs:
        col = s["id"].split(":")[1]
        fs = list((PROD / "organon/out").glob(f"{pre}-{col}-{name}-p*.json"))
        lab = [rank.get(c, -1) for c, k, t in pcs if k == col for _ in words(t)]
        if not fs: gaps.append([work, book, col, slot, "no links for this column"]); continue
        g, used = read_links(fs)
        ids = [f"{col}{l['n']}{l.get('sub', '')}.{i}" for l in s["greek"] for i in range(len(l["tokens"]))]
        unk = [i for i in ids if i not in g]; past = max(used, default=0) - len(lab) + 1
        if unk or past > 0: gaps.append([work, book, col, slot, f"tokens unknown to the links {len(unk)}, past the end {max(past, 0)}"])
        for i in ids:
            if i in chap: seen[chap[i]] += 1
            for e in g.get(i, []):
                if e >= len(lab) or i not in chap: continue
                a, b = chap[i], lab[e]
                if a > b: cross[a, "english_early"] += 1      # Greek after the break, English before it
                elif b > a: cross[b, "english_late"] += 1
    for c in order:
        r = rank[c]
        rows.append({"work": work, "book": book, "slot": slot, "prev": order[r - 1] if r else None, "chapter": c,
                     "at": gr[c][0][0].rsplit(".", 1)[0], "greek_after_english_before": cross[r, "english_early"],
                     "greek_before_english_after": cross[r, "english_late"], "tokens_seen": seen[r]})


if __name__ == "__main__":
    lo = int(sys.argv[sys.argv.index("--min") + 1]) if "--min" in sys.argv else 5
    rows, gaps, counts, books = run(sys.argv[1])
    def hit(r):
        if "greek_after_english_before" in r: return max(r["greek_after_english_before"], r["greek_before_english_after"]) >= 3
        # English end + Greek start = he starts the chapter later; Greek end + English start = earlier
        z = lambda k: r[k] or 0
        return (max(z("greek_start"), z("eng_end")) >= lo and min(z("greek_start"), z("eng_end")) >= 3
                or max(z("greek_end"), z("eng_start")) >= lo and min(z("greek_end"), z("eng_start")) >= 3
                or max(z("greek_start"), z("greek_end")) >= 9)
    cand = [r for r in rows if hit(r)]
    json.dump({"breaks": rows, "candidates": cand, "not_examined": gaps, "counts": counts}, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
    n = [r for r in rows if r.get("chapter")]
    print(len(n), "chapter openings examined;", len(cand), "candidates;", len(gaps), "chapters or columns with gaps")
    if not n: sys.exit("examined nothing")
