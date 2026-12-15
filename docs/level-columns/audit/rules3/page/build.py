"""Build the rules page: one card per candidate rule, one example each from round 3, Adopt / Reject saved to db collection `rules`."""
import json, html
HERE = __file__.rsplit("/", 1)[0]
T3 = HERE + "/../../../taylor-page-3/"
h = open(T3 + "index.v4.html").read(); i = h.index("const D = ") + 10
D = {c["id"]: c for c in json.JSONDecoder().raw_decode(h[i:])[0]}

def words(c):
    return [w for s in c["seg"] if "m" not in s for w in s["t"].split()]

def example(cid, marks, note):
    """marks: {word index: [labels]}; 'you' = John's tap."""
    c = D[cid]; W = words(c)
    lo = max(0, min(marks) - 30); hi = min(len(W), max(marks) + 18)
    gl = lambda n, t, cls: f'<p class="gl {cls}"><span class="ln">{n}</span><span>{html.escape(t)}</span></p>'
    g = "".join(gl(x["n"], x["t"], "ctx") for x in c["before"][-1:]) + gl(c["ln"], c["greek"], "gr")
    out = []
    for j in range(lo, hi):
        if j in marks:
            out.append("".join(f'<span class="mk {m}">{m}</span>' for m in marks[j]))
            out.append(f'<span class="w{" you" if "you" in marks[j] else ""}">{html.escape(W[j])}</span>')
        else:
            out.append(html.escape(W[j]))
    return (f'<div class="ex"><div class="exh">{cid} <span class="tr">{c["tr"]}</span></div>{g}'
            f'<p class="en">… {" ".join(out)} …</p><p class="note">{note}</p></div>')

R = [
 ("R1", "Put the tick where the Greek line starts in the English: on the first English word for the line's first Greek words.",
  "Within 2 words of your tap on 44 of 68 cards. The live ticks: 17 of 68.",
  example("Int-17b30", {45: ["live"], 61: ["rule", "you"]}, "οὐκ ἀεὶ opens the line: “it is not always”.")),
 ("R2", "When a line opens by finishing the previous sentence or clause, the tick stays on those opening words. Don't skip ahead to the new sentence.",
  "You kept them on 13 of 14 such cards, even at one word in nine. Skipping matched you once.",
  example("Int-17a40", {45: ["rule", "you"], 51: ["skip"]}, "κατηγορεῖσθαι, finishes the sentence from line 39: you kept the tick on “to be predicated”.")
  + example("Poet-1449b30", {44: ["rule"], 50: ["skip", "you"]}, "The one card where you skipped: εἴδεσι (“kinds”) closes the previous clause.")),
 ("R3", "A column's first line: put the tick as far into the English sentence as the line break falls in the Greek sentence.",
  "Within 2 words of your tap on 11 of 14 column starts; the plain line start, 8 of 14. It missed by 17 and 21 words on two cards (Cat-8b1, Int-18b1) where the plain line start was right.",
  example("APr-25a1", {45: ["rule", "you"], 99: ["plain"]}, "The line opens a sentence (Ἐπεὶ δὲ), so the fraction is 0: “Every”. The plain line start lands 54 words later.")),
 ("R4", "A line whose first English word comes after most of the line's other English (the translator moved its opening words later): use the same fraction.",
  "On the 7 such lines: plain line start within 2 words once, fraction 4 times (5 within 3). Overall, R1 + R3 + R4 match you on 50 of 68 (53 within 3).",
  example("Cat-2a30", {40: ["you"], 41: ["rule"], 55: ["plain"]}, "κατηγορεῖσθαι τοῦ ὑποκειμένου comes late in Edghill (“the name being used”); the line sits 43% into the Greek sentence.")),
]

cards = "".join(f'''<div class="case" data-q="{rid}"><div class="key">{rid}</div><p class="rule">{html.escape(txt)}</p>
<p class="ev">{ev}</p>{ex}
<div class="opts"><button class="opt" type="button" data-k="adopt" aria-pressed="false">Adopt</button><button class="opt" type="button" data-k="reject" aria-pressed="false">Reject</button></div>
<div class="saved" aria-live="polite"></div></div>''' for rid, txt, ev, ex in R)

page = open(HERE + "/template.html").read().replace("<!--CARDS-->", cards).replace("__N__", str(len(R)))
open(HERE + "/index.html", "w").write(page)
print("ok", len(page))
