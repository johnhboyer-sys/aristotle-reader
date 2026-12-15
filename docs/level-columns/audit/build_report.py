import json, collections, sys
sys.path.insert(0,'.')
def L(fn): return json.load(open(fn))
def cnt(rows):
    c=collections.Counter()
    for x in rows:
        k=x.get('class') or ('none:'+x.get('status','?'))
        if k=='differs' and x.get('low_support'): k='differs_low'
        c[k]+=1
    return c
def tr(s,n=8): w=s.split(); return " ".join(w[:n])+("…" if len(w)>n else "")
def esc(s): return s.replace("|","\\|")
out=[]
def p(*a): out.append(" ".join(str(x) for x in a))
def table(rows):
    p("| key | current `at:` | proposed `at:` | Δ words | links in run / all | run Greek-token share | Greek line |")
    p("|---|---|---|---|---|---|---|")
    for x in rows:
        sup=f"{x.get('run_words',0)} / {x['nlinked_words']}" if x['method']=='cluster' else f"edge est. ({x['edge']['edge_tokens']} edge tokens)"
        sh=f"{x['run_weight']/x['ntok']:.2f}" if x['method']=='cluster' else "-"
        flag=" (low)" if x.get('low_support') else ""
        cur=x['current_at']; 
        p(f"| {x['bekker']} | {esc(tr(cur))} | {esc(tr(x['proposed_at']))} | {x['delta']:+d} | {sup} | {sh}{flag} | {esc(x['greek'][:60])} |")
p("# Where each English Bekker tick belongs, from the word links")
p()
p("Read-only audit, 2026-12-07. Scripts and outputs are in this folder; nothing under `sources/`, `build/`, or any other repo path was changed.")
p()
p("## 1. Method, data, mismatches")
p()
p("**Rule applied** (owner, July 2026): the tick for Bekker line L sits on the English holding the bulk of L's content, not L's first word.")
p()
p("**Links.** `production/organon/merged/<col>-<trans>.json` in worktree `word-hover-i3` (commit 80747b242e, 2026-12-06; Opus ∩ Codex, prompt v6). A unit lists Greek tokens (`g`) and English word numbers (`lit`, `loose`, `sup`). Word numbers index the `english.<trans>.words` list of the matching cut, `~/Developer/word-hover-cuts/organon/cuts/<col>.json` (frozen 2026-12-02). Cut id = column id (`Cat-1b`); the cut's word list is the regex `[A-Za-z’'-]+` over its `text`, which I re-derived and checked equal for every column.")
p()
p("**Labels used.** Literal + Loose. Supplied words are not counted (they render no Greek) but count as 'linked' when I decide whether a Greek token has any English. Why Loose: Literal alone leaves 3 Cat/Edghill lines with no link at all and moves 37 lines into the low-support group, because Opus ∩ Codex drops about 5% of Opus Literal words and leaves function words (`for`, `that`, `of`) unlinked. Literal-only counts are given below; the two differ in about 20 lines.")
p()
p("**Per line.** (a) Each unit's English words go to the line holding most of the unit's Greek tokens (a unit may span two lines). (b) A line's linked words form runs: consecutive linked words at most 7 words apart with no `. ; : ? ! —` between them. (c) The dominant run is the one with the most weight, where weight is the line's Greek tokens whose English falls in the run (a unit's tokens are shared out by where its words lie). Counting Greek tokens, not English words, stops a long English phrase from outvoting a short one. (d) Inside that run, take the median linked word; the tick goes at the start of the comma-or-stronger clause holding it, but never before the run's first word. If the run starts at a clause boundary less than 4 words later than that clause's start, I snap back to the boundary only over words linked to no other line. (e) The tick is written as the first 9 words from that point (more if needed to be unique in the work's English).")
p()
p("**Column edges.** The English is cut proportionally at column edges, so a line at the edge can have no links in its own cut: its English sits in the neighbour's cut (Cat 5b line 1 is the example). When most of a line's Greek tokens have no English in their own cut, I take the stretch of English between the last linked word of one cut and the first linked word of the next, and share it out over the unlinked Greek tokens on both sides in order. The line's tick goes where its first unlinked token falls. This is an estimate (marked `edge est.`). It finds the line's start, not its bulk.")
p()
p("**Comparison.** The current phrase is located in the cut's word list (first hit in the tick's column; shortened-prefix fallback as in `stage1_archive._find_phrase`). Classes: **same** = the two positions differ by at most 2 words; **near** = 3 to 6 words apart with no `. ; : ? ! —` between; **differs** = anything else. A 'differs' row is **low support** when the dominant run holds under half the line's Greek tokens; I do not move those in the proposed file.")
p()
p("**Mismatch check, cuts against the current English source** (`sources/<dir>/book-0N.html`, headings and `[^n]` marks removed, same word regex; difflib over the whole book):")
p()
p("| work / translation | source words | cut words | difference |")
p("|---|---|---|---|")
m=L('cut_vs_source.json')
note={"Cat/edghill":"cut lacks the closing `THE END` (2 words); text otherwise identical","Int/edghill":"same: only `THE END`",
"Cat/taylor":"**cut has 322 extra words** after word 12881 (the Archytas note inside the body; fixed on main 2026-12-03, PR #246). Every word before and after matches. Taylor 14a is pre-fix in the cut.",
"APr/jenkinson":"source has the Internet Classics Archive header (27 words) and `BOOK II` (2) that the cut leaves out; `AC` in source against `Ac` in cut (1 word)",
"APr/owen":"1 word: source `incommensurate`, cut `commensurate`","APo/mure":"same header (27) and `BOOK II` (2) in source only"}
for k,v in m.items():
    p(f"| {k} | {v['src_words']} | {v['cut_words']} | {note.get(k,'identical')} |")
p()
p("So the cuts match the current English, apart from the Taylor note and a few header or trailer words that lie outside every column. Edghill, Owen, Taylor (Int), Bouchier: word-for-word. Edghill's sources have not changed since the 2026-11-03 corrections, before the cuts. A cut's column chunk is a proportional slice of the chapter; the live build recuts it, so a phrase that straddles a live chunk edge may not resolve there. I did not run the build, so that is unchecked.")
p()
p("## 2. Categories / Edghill")
p()
r=L('out/Cat-edghill-loose.json'); r2=L('out/Cat-edghill.json')
c=cnt(r); c2=cnt(r2)
p("Ticks in `sources/cat-edghill/anchors.yaml`: 236. Two have no usable links (`1b5`: Edghill leaves out the Greek parenthesis `οὐδὲν γὰρ τῶν τοιούτων…`, so there is no English for the line; `10b25`: no such line in the Greek cut).")
p()
p("| labels | same | near | differs (confident) | differs (low support) | no result |")
p("|---|---|---|---|---|---|")
p(f"| Literal + Loose | {c['same']} | {c['near']} | {c['differs']} | {c['differs_low']} | {236-sum(c[k] for k in ('same','near','differs','differs_low'))} |")
p(f"| Literal only | {c2['same']} | {c2['near']} | {c2['differs']} | {c2['differs_low']} | {236-sum(c2[k] for k in ('same','near','differs','differs_low'))} |")
p()
p(f"Of the {c['differs']+c['differs_low']} 'differs' rows, {sum(1 for x in r if x.get('class')=='differs' and x.get('delta',0)<0)} put the tick earlier than now and {sum(1 for x in r if x.get('class')=='differs' and x.get('delta',0)>0)} later. {sum(1 for x in r if x.get('method')=='edge')} ticks rest on the column-edge estimate (all lines at a column's first or last lines).")
p()
p("### Hand-checks (my reading of the Greek, not John's)")
p()
p("| key | verdict | reason |")
p("|---|---|---|")
H=[("1b20","proposed right","Greek `διαφέρει ἐπιστήμη ἐπιστήμης τῷ δίπους εἶναι` (7 of 9 tokens) is the first sentence; `τῶν δέ γε` opens the next. Tick moves to `One species of knowledge does not differ from another`."),
("5b1","proposed right (an estimate)","`βλέποντες καὶ τἆλλα ποσὰ λέγομεν, οἷον πολὺ τὸ λευκὸν` is `we apply quantitative terms to other things. We speak of what is white as large`; all of it sits at the end of the 5a chunk, 52 words before the current tick, which belongs to 5b5 (`τις πόση τις ἡ πρᾶξίς ἐστι`, `how long an action was`). Proposed phrase starts in the 5a chunk."),
("4b5","right","`δόξαν καὶ τὸν λόγον δεκτικὰ τῶν ἐναντίων εἶναι` = `statements and opinions are capable of admitting contrary`; current covers only `οὐκ ἔστι`."),
("9b1","partly right","edge estimate lands on `πεπονθέναι τι` (`are affected in any way`); the bulk `οὔτε γὰρ τὸ μέλι τῷ πεπονθέναι τι` is `Honey is not called sweet…`, about 5 words later. The current tick, 28 words later, belongs to 9b3."),
("13b30","toss-up","`καὶ τὸ μὴ νοσεῖν Σωκράτη` / `ὄντος τε αὐτοῦ φανερὸν ὅτι` are 4 and 5 tokens and English reverses them; neither tick is better."),
("13b35","right","one token, `ἀντίκειται` = `are opposite in the sense in which…`; current is the next sentence."),
("4a15","right","`οὐδὲ ἡ αὐτὴ πρᾶξις καὶ μία τῷ ἀριθμῷ` (6 of 11 tokens) = `Nor can the same one action`; `λευκὸν καὶ μέλαν` is the short lead."),
("7a10","right (marginal)","`τὸ γὰρ πλοῖον οὐ λέγεται` is the biggest piece (5 of 10 tokens); `διὸ οὐκ ἀντιστρέφει` (current) is 3."),
("12a10","toss-up","`μὴ ἀναγκαῖον θάτερον ὑπάρχειν` and `τούτων ἔστι τι ἀνὰ μέσον` are one English sentence; both ticks sit in it."),
("13b10","right","`ὅλως δὲ τῶν κατὰ μηδεμίαν συμπλοκὴν λεγομένων` (6 of 7 tokens) = `In short, where there is no sort of combination`; current is the single word `τυφλότης` (`blindness`). Proposed starts 2 words late (`where`)."),
("12b25","right","`τυφλότητος ὄψις` = `the sight of blindness`; current is the next sentence."),
("7b1","toss-up","`ἐὰν δέ γε` (current, `On the other hand if`) and `μὴ οἰκείως ἀποδοθῇ` (proposed) are 3 tokens each.")]
for k,v,w in H: p(f"| {k} | {v} | {w} |")
p()
p("Random draw: seed 2026 over the 74 'differs' rows, 10 rows. **Result: 6 right, 1 partly right, 3 toss-up, 0 wrong**; plus 1b20 and 5b1 right. Honest caveat: two earlier draws (seeds 7 and 11) found four cases where the first version of the method was wrong (a run chosen by English word count, or a median that crossed a sentence end: 10b30, 15a20, 3a30, 13a15). I changed the method for them, so those draws do not count; the draw above was made after the method was frozen. One known failure remains and is in the table as low support: `6a30` (`ἴσον τε καὶ ἄνισον`, `equal or unequal`, is unlinked, so the cluster is 38 words away and wrong; the current tick is right).")
p()
p("### All 'differs' rows, Categories / Edghill (Literal + Loose)")
p()
p("'Links in run / all' counts linked English words (Literal + Loose). Low-support rows are marked and stay unchanged in the proposed file.")
p()
table([x for x in r if x.get('class')=='differs'])
p()
p("### 'Near' rows")
p(f"{c['near']} ticks differ by 3 to 6 words inside one sentence. I left them unchanged in the proposed file; the full list is in `out/Cat-edghill-loose.json` (class `near`).")
p()
p("## 3. Int / Edghill, then the other translations")
p()
ri=L('out/Int-edghill-loose.json'); ci=cnt(ri); ri2=L('out/Int-edghill.json'); ci2=cnt(ri2)
p("Int/Edghill has an alignment (54 columns) and 51 hand ticks (`sources/int-edghill/anchors.yaml`, wired as `anchors: int-edghill/anchors.yaml` in `manifests/Int.yaml`). One tick per about 5 Greek lines, so far fewer than Cat.")
p()
p("| labels | same | near | differs (confident) | differs (low support) |")
p("|---|---|---|---|---|")
p(f"| Literal + Loose | {ci['same']} | {ci['near']} | {ci['differs']} | {ci['differs_low']} |")
p(f"| Literal only | {ci2['same']} | {ci2['near']} | {ci2['differs']} | {ci2['differs_low']} |")
p()
p("Hand-check (6 random confident 'differs', seed 2026): **5 right, 1 toss-up, 0 wrong.** Right: `17b30` (`οὐκ ἀεὶ ἡ μὲν ἀληθὴς ἡ δὲ ψευδής` = `it is not always the case that one is true`; current is an earlier sentence), `19b10` (`τὸ οὐχ ὑγιαίνει οὐ ῥῆμα`), `20b25` (`ἡ ἐρώτησις μία` = `the question is not a single one`), `23a15` (`οὐκ ἀληθὲς κατὰ τοῦ ἀναγκαίου`, current 43 words early), `21b5` (`ἀληθὲς εἰπεῖν εἶναι μὴ λευκὸν ἄνθρωπον`). Toss-up: `24a1` (`ὅτι οὐκ ἀγαθὸν` leads, `ἐναντία … ὅτι ἀγαθόν ψευδής` follows). Raw dump: `handcheck_dump_int.txt`.")
p()
p("### All 'differs' rows, Int / Edghill (Literal + Loose)")
p()
table([x for x in ri if x.get('class')=='differs'])
p()
p("### Other translations (counts; Literal + Loose; no hand-check)")
p()
p("| work / translation | ticks now | same | near | differs | differs, low support | no result |")
p("|---|---|---|---|---|---|---|")
for f,name in [('Cat-edghill','Cat / Edghill'),('Int-edghill','Int / Edghill'),('Cat-taylor','Cat / Taylor'),('Int-taylor','Int / Taylor'),('APr-jenkinson','APr / Jenkinson'),('APo-mure','APo / Mure')]:
    rr=L(f'out/{f}-loose.json'); cc=cnt(rr)
    nr=len(rr)-sum(cc[k] for k in ('same','near','differs','differs_low'))
    p(f"| {name} | {len(rr)} | {cc['same']} | {cc['near']} | {cc['differs']} | {cc['differs_low']} | {nr} |")
p()
p("Owen (Cat, Int, APr, APo) and Bouchier (APo) have no hand-keyed ticks (`sources/*-owen`, `apo-bouchier` carry no `anchors.yaml`), so there is nothing to compare. For them `out/*-owen-loose.json` and `out/APo-bouchier-loose.json` hold a proposed position for every Greek line (Cat 1,100, Int 622, APr 3,715, APo Owen 2,289 and Bouchier 2,279 lines with a position). Those would be new ticks, not corrections. Some are out of order (34 in Bouchier, 12 in APo Owen, 16 in APr Owen, 8 in Cat Owen, 9 in Int Owen), which a dense gutter would need to resolve first.")
p()
p("Taylor Cat: ticks after the Archytas note (14a on) were found in a cut that still holds the note; positions are right relative to that cut, and the count of words shifts by 322 after word 12881 against the current text.")
p()
p("Jenkinson and Mure: 12 and 7 current phrases resolve outside their own column chunk in the cut (phrases that straddle a chunk edge), which the table counts normally.")
p()
p("## 4. Proposed anchors file")
p()
p("`proposed-anchors-Cat-edghill.yaml` (same `bekker:`/`at:` format, 236 entries, one header comment line) and `proposed-anchors-Cat-edghill.tsv` (every changed row and every 'differs' row left alone, with the reason). Also `proposed-anchors-Int-edghill.yaml` / `.tsv`. Made by `make_anchors.py`.")
p()
import re
t=open('proposed-anchors-Cat-edghill.tsv').read().splitlines()[1:]
moved=[l for l in t if '\tmoved' in l]; kept=[l for l in t if '\tmoved' not in l]
p(f"Rule: a tick moves only if it is 'differs', not low support, still in order after the move, and the new 9-or-more-word phrase is unique in the work's English and re-locates at the intended word. **Cat/Edghill: {len(moved)} ticks move, {len(kept)} 'differs' rows stay (low support or an order clash), {236-len(moved)-len(kept)} unchanged.** The first tick (`1a1`) is kept at the opening words. Everything else is the current text, byte for byte.")
p()
ee=[l for l in moved if 'chunk' in l]
p(f"**Caution, column ticks.** {len(ee)} moved ticks start in a neighbouring column's chunk (rows marked in the tsv: " + ", ".join(l.split('\t')[0] for l in ee) + "). The build looks for a phrase only in the chunks of its own Bekker column and then falls back to `_pin_across_cut`, so these will not resolve as written. The existing remedy is `anchor_cuts: true` (used for Lin; `_column_starts` in `stage1_archive.py` cuts the column at each `{column}1` entry). I did not test it for Cat. The edge ticks are estimates; I would have John look at those before any apply.")
p()
p("## 5. Unsure / not done")
p()
for s in ["No build, no pipeline run, no test run. The proposed phrases re-locate uniquely in the cut word lists (checked in `make_anchors.py`) but not in a built chunk.",
"Hand-checks are my reading of the Greek against the printed links, not independent of the links: where both Opus and Codex mislinked a phrase, I could be misled by a link that looks plausible. 12 Cat rows and 6 Int rows checked; no hand-check for Taylor, Jenkinson, or Mure.",
"'Bulk' is my definition: the dominant sentence-level run by Greek-token share, then the clause of its median word. Lines split about evenly between two clauses (3 of 10 in the Cat sample) are coin tosses; the current tick can be as good.",
"Run-start can be a few words early or late; ticks are phrase starts, so I allow a 2-word band as 'same'.",
"Column-edge ticks (13 in Cat) use a proportional share-out of unlinked tokens, so the exact word is a guess within about 5 words. 9b1 shows it.",
"Literal-only and Literal + Loose agree on direction but not on every row; Opus ∩ Codex leaves 3 Cat/Edghill lines with no Literal link.",
"Near rows (38 in Cat, 1 in Int) were not touched.",
"The `1a1` tick, and any chapter's first tick, may want to stay at the chapter's opening whatever the links say; I kept only `1a1`.",
"Owen and Bouchier: no hand ticks, so no comparison; positions for every line exist but are unreviewed."]:
    p("- "+s)
p()
p("## Files")
p()
p("All under `/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/audit/`: `common.py`, `yaml_lite.py`, `check_cuts.py`, `place.py`, `handcheck.py`, `make_anchors.py`, `build_report.py`, `run_all.sh` (stdlib python3 only); `out/<work>-<trans>[-loose].json` (one row per tick or Greek line); `cut_vs_source.json`; `handcheck_dump.txt`, `handcheck_dump_int.txt`; `proposed-anchors-*.yaml|tsv`; this report.")
open('placement-from-links.md','w').write("\n".join(out)+"\n")
print(len(out),"lines")
