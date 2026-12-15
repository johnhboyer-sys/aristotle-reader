"""Where does each English Bekker tick belong, by the word links?   python3 -I place_other.py <key> [--loose]
Method copied from ../place.py (the Categories/Int/Analytics agent): same GAP, SNAP, clause classes, run weight,
bulk-clause start, and same/near/differs classes, so numbers are comparable. Differences: one English text per
chapter cut (not per column), Opus-only units, and the tick's page is recovered by cut replay.
Writes out/<key>[-loose].json"""
import sys, json, collections, bisect; sys.path.insert(0, '.')
from common_o import *
GAP = 7; SNAP = 3
PUNCT = re.compile(r"[.;:,?!—–\n(\"“‘]")
STRONG = re.compile(r"[.;:?!—–\n]")
lineof = lambda g: g.rsplit(".", 1)[0]

def phrase(r, i, n):
    j = min(i+n-1, len(r["words"])-1)
    return " ".join(r["english_raw"][r["wstart"][i]:r["wend"][j]].split())

def analyse_cut(key, t, stem, path, use_loose):
    c = json.load(open(path))
    book = analyse_cut.books.setdefault((t["work"], book_no(stem)), json.load(open(DIST/t["work"]/f"book-{book_no(stem):02d}.json")))
    r = rebuild(book, c["chapters"], t["slot"])
    W = r["words"]; raw = r["english_raw"]
    B, S = [], []; prev = 0
    for s_, e_ in zip(r["wstart"], r["wend"]):
        gap = raw[prev:s_]; B.append(bool(PUNCT.search(gap)) or prev == 0); S.append(bool(STRONG.search(gap)) or prev == 0); prev = e_
    units, missing = load_units(t, stem, len(c["parts"]))
    lcount = collections.defaultdict(set); lunits = collections.defaultdict(list); wlines = collections.defaultdict(set)
    ntok = collections.Counter(); nlinked = collections.Counter()
    for u in units:
        lc = collections.Counter(lineof(g) for g in u["g"])
        ln = max(lc, key=lambda k: (lc[k], -min(i for i, g in enumerate(u["g"]) if lineof(g) == k)))
        for g in u["g"]: ntok[lineof(g)] += 1
        ws = set(u["lit"]) | (set(u["loose"]) if use_loose else set())
        allw = set(u["lit"]) | set(u["loose"]) | set(u["sup"])
        for w in allw: wlines[w].add(ln)
        for w in ws: lcount[ln].add(w)
        if ws:
            for L_, n_ in lc.items(): lunits[L_].append((list(ws), n_))
        if allw:
            for g in u["g"]: nlinked[lineof(g)] += 1
    # tick -> word index (first word starting at or after the offset)
    ws_ = r["wstart"]; rows = []; lastpos = -1
    ticklines = []
    for (label, off, real, pg, n) in r["ticks"]:
        lid = f"{pg}{n}"
        if lid not in r["lines"]:
            alt = [l for l in r["lines"] if l.startswith(lid) and not l[len(lid):len(lid)+1].isdigit()]
            lid = alt[0] if alt else lid
        ticklines.append((label, off, real, pg, n, lid))
    for (label, off, real, pg, n, ln) in ticklines:
        cur = bisect.bisect_left(ws_, off)
        if cur >= len(W): cur = len(W)-1
        row = dict(key=key, stem=stem, bekker=ln, page=pg, n=n, real=bool(real), first_line=(n == 1),
                   greek=r["lines"].get(ln, ""), ntok=ntok[ln], fulltok=r["fulltok"].get(ln, 0), nlinked_tok=nlinked[ln],
                   cur_pos=cur, current_at=phrase(r, cur, 9), missing_units=missing)
        if ln not in r["lines"] or ntok[ln] == 0: row["status"] = "no Greek line in cut"; rows.append(row); continue
        row["partial_line"] = ntok[ln]*2 < r["fulltok"].get(ln, ntok[ln])
        row["weak"] = nlinked[ln]*2 < ntok[ln]
        pos = sorted(lcount.get(ln, ()))
        row["nlinked_words"] = len(pos)
        if not pos: row["status"] = "no links"; rows.append(row); continue
        runs = []
        for p in pos:
            if runs and p-runs[-1][-1] <= GAP and not any(S[i] for i in range(runs[-1][-1]+1, p+1)): runs[-1].append(p)
            else: runs.append([p])
        def wt(run):
            rs = set(run); tt = 0.0
            for ps, n_ in lunits[ln]: tt += n_*len(rs.intersection(ps))/len(ps)
            return tt
        best = max(runs, key=lambda x: (round(wt(x), 6), -x[0]))
        row["run_words"] = len(best); row["run_span"] = [best[0], best[-1]]; row["run_weight"] = round(wt(best), 2)
        row["nruns"] = len(runs)
        start = best[0]
        med = best[len(best)//2]; c0 = med
        while c0 > 0 and not B[c0]: c0 -= 1
        if c0 > best[0]: start = c0; row["bulk_clause_start"] = True
        p = start; st = 0
        while st < SNAP and not B[p] and p-1 >= 0 and (not wlines.get(p-1) or wlines[p-1] == {ln}):
            p -= 1; st += 1
        if not B[p]: p = start
        row["pos"] = p; row["proposed_at"] = phrase(r, p, 9)
        d = p-cur; row["delta"] = d
        a, b = sorted((p, cur))
        if abs(d) <= 2: k = "same"
        elif abs(d) <= 6 and not any(S[i] for i in range(a+1, b+1)): k = "near"
        else: k = "differs"
        row["class"] = k
        row["same_clause"] = not any(B[i] for i in range(a+1, b+1))
        row["same_sentence"] = not any(S[i] for i in range(a+1, b+1))
        row["w_between"] = " ".join(W[a:b][:20]) if k != "same" else ""
        row["order_ok"] = p > lastpos
        if row["order_ok"]: lastpos = p
        rows.append(row)
    return rows
analyse_cut.books = {}

if __name__ == "__main__":
    key = sys.argv[1]; loose = "--loose" in sys.argv; t = TARGETS[key]; rows = []
    for stem, p in cut_files(t): rows += analyse_cut(key, t, stem, p, loose)
    Path("out").mkdir(exist_ok=True)
    json.dump(rows, open(f"out/{key}{'-loose' if loose else ''}.json", "w"), ensure_ascii=False, indent=1)
    cc = collections.Counter(r.get("class", r.get("status")) for r in rows)
    print(key, "loose" if loose else "lit", len(rows), dict(cc))
