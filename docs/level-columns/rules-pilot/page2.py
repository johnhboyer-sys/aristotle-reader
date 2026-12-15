"""Rules page 2: R6 and R5, examples from the pilot, Adopt/Reject saved to db collection `rules2`."""
import sys, json, html
HERE = "/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/rules-pilot/"
sys.path.insert(0, HERE)
import test5b as B, test5 as T
h = open(HERE + "index.full.html").read(); a = h.index("const D = ") + 10
D = {d["id"]: d for d in json.JSONDecoder().raw_decode(h[a:])[0]}
K = json.load(open(HERE + "key.json"))
def example(cid, marks_abs, note):
    d = D[cid]; m0 = len(d["seg"][0]["t"].split()); W = [w for s in d["seg"] if "m" not in s for w in s["t"].split()]
    to_card = lambda p: m0 + p - K[cid]["pos"]
    marks = {}
    for lab, p in marks_abs: marks.setdefault(to_card(p), []).append(lab)
    lo = max(0, min(marks) - 30); hi = min(len(W), max(marks) + 18)
    out = []
    for j in range(lo, hi):
        if j in marks:
            out.append("".join(f'<span class="mk {m}">{m}</span>' for m in marks[j]) + f'<span class="w{" you" if "you" in marks[j] else ""}">{html.escape(W[j])}</span>')
        else: out.append(html.escape(W[j]))
    gl = lambda n, t, cls: f'<p class="gl {cls}"><span class="ln">{n}</span><span>{html.escape(t)}</span></p>'
    g = "".join(gl(x["n"], x["t"], "ctx") for x in d["before"][-1:]) + gl(d["ln"], d["greek"], "gr")
    return f'<div class="ex"><div class="exh">{cid} <span class="tr">{d["tr"]}</span></div>{g}<p class="en">… {" ".join(out)} …</p><p class="note">{note}</p></div>'
def P(cid, fn): return fn(T.cases[cid])
J = lambda cid: T.J[cid][1]
c = lambda cid: T.cases[cid]
ex6 = example("SE-181b5", [("you", J("SE-181b5")), ("rule", P("SE-181b5", lambda c: T.r6(c, c["old"]))), ("now", c("SE-181b5")["old"])],
              "οὐδὲν ὑπεναντίωμα, the end of line 5, opens Owen's clause: the tick moves back to “nothing”.")
import test5d as D5
r5 = lambda cc: D5.place(cc, "trail", 8, 4)
ex5 = example("ENostwald-1099b20", [("you", J("ENostwald-1099b20")), ("rule", P("ENostwald-1099b20", r5)), ("now", c("ENostwald-1099b20")["old"])],
              "Two words (καὶ ἐπιμελείας.) close the sentence, and Ostwald pulls them back into line 19's English: the tick moves to the next clause.") \
    + example("Cat-14a35", [("you", J("Cat-14a35")), ("rule", P("Cat-14a35", r5)), ("now", c("Cat-14a35")["old"])],
              "Four words (ἡ τοῦ εἶναι ἀκολούθησις.) close the sentence: the fraction, three words before your “is”.")
R = [("R6", "If the English clause that holds the tick opens with words from the same Greek line, and most of the clause before the tick is that line's, move the tick back to the clause start.",
      "Round 3 and the pilot together, 132 ticks: within 2 words of your tap on 103 with R6, 100 without. It moves no tick you had right.", ex6),
     ("R5", "If a line opens with up to four words that close the previous sentence, and at least 8 words of the previous line's English still follow the tick, move the tick: past the sentence to the next clause when those words are one or two, to the sentence fraction when three or four.",
      "With R6 in place, 132 ticks: within 2 words 103 → 106; off by more than 5, 15 → 11. It moves only 4 ticks (APr-49b30, Cat-14a35, Cat-14b10, Ostwald 1099b20) and breaks none. The 8-word and four-word limits were fitted to these same ticks.", ex5)]
cards = "".join(f'''<div class="case" data-q="{rid}"><div class="key">{rid}</div><p class="rule">{html.escape(t)}</p>
<p class="ev">{ev}</p>{ex}
<div class="opts"><button class="opt" type="button" data-k="adopt" aria-pressed="false">Adopt</button><button class="opt" type="button" data-k="reject" aria-pressed="false">Reject</button></div>
<div class="saved" aria-live="polite"></div></div>''' for rid, t, ev, ex in R)
t = open(HERE + "../audit/rules3/page/template.html").read().replace("<!--CARDS-->", cards).replace("__N__", "2")
t = t.replace("Bekker ticks — the rules", "Bekker ticks — rules 5 and 6").replace("'rules/'", "'rules2/'")
t = t.replace(".mk.live,.mk.skip,.mk.plain{", ".mk.now,.mk.live,.mk.skip,.mk.plain{")
assert t.count("'rules2/'") == 2
open(HERE + "rules2.html", "w").write(t); print("ok")
