"""Critique page for John's spot-check rulings: one card per ruling I would change. Mark A = his ruling, B = my
suggestion; he taps Decline (keep his), Accept, Both fine, or Neither (then taps the word).

    python3 -I critique.py <cards80.json>     (cards80.json: the 80 spot-check cards with wide windows)

Writes critique/index.html (db collection `critique/`) and critique/key.json.
"""
import json, os, sys, subprocess

HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
D80 = {d["id"]: d for d in json.load(open(sys.argv[1]))}
KEY = json.load(open(HERE + "spotcheck/key.json"))
TAPS = json.load(open(HERE + "spotcheck/taps.json"))

# (card id, phrase my tick goes before, which occurrence side: nearest to the tick, reason)
SUG = [
    ("Cat-Edghill-3b5", "will be predicated also",
     "“is predicated” (λέγεται) opens line 5, but “of the predicate” is line 4. As in your Owen rulings: after line 4’s English."),
    ("Top-Owen-104a25", "so also if",
     "“injure” (ποιεῖν) opens line 25; “is contradictory” (κατ’ ἀντίφασιν) is line 24. After line 24’s English: “so also” (ὁμοίως δέ)."),
    ("NE-Ross-1172b5", "but with a view to life",
     "Ross put “most useful” (line 5) ahead of “with a view to knowledge” (line 4). After line 4’s English: “but with a view to life” (ἀλλὰ καὶ πρὸς τὸν βίον)."),
    ("Cat-Edghill-9b20", "if caused by",
     "“conditions” (συμπτωμάτων, line 20) sits inside line 19’s “All … therefore, of this kind”. After line 19’s English: “if caused by” (ἀπό τινων παθῶν)."),
    ("APr-Jenkinson-60a1", "Suppose that A",
     "The tick splits “at | all” (οὐδ’ ὅλως, line 41). Line 1 opens with ἀναιρεῖν (“refutation”), then a new sentence, δεδείχθω: “Suppose that”."),
    ("APo-Mure-96a1", "This-the",
     "The tick splits “This-the | convertibility”. τοῦτο (“This”) is line 1’s first word; only δέδεικται (“has been proved”) is line 40."),
    ("Cat-Edghill-8a35", "the fact that a thing",
     "The tick splits “with reference | to something else”. Line 35’s own clause, τὸ αὐτὰ ἅπερ ἐστὶν ἑτέρων λέγεσθαι, is “the fact that a thing is explained with reference to something else”."),
    ("APo-Mure-75b1", "whose",
     "οὗ (“whose”) is line 1’s first word; the tick sits one word late, after it."),
    ("NE-Ross-1135b1", "both",
     "καὶ πράττομεν: the first καὶ (“both”) is line 1’s first word; the tick sits one word late, after it."),
    ("NE-Ross-1155a35", "and so on;",
     "The tick splits the proverb “birds of a | feather”. κολοιόν closes it; line 35’s next words, καὶ τὰ τοιαῦτα, are “and so on”."),
]


def john_off(k):
    r = TAPS[k]
    if r.get("choice") == "A":
        return 0
    if "word" in r:
        return r["word"] - min(40, KEY[k]["pos"])
    if "words_after_tick" in r:
        return r["words_after_tick"]
    return r["accept"][0]["words_after_tick"]


def nearest(words, tick, phrase):
    p = phrase.split(); hits = [i for i in range(len(words) - len(p) + 1) if words[i:i + len(p)] == p]
    assert hits, phrase
    return min(hits, key=lambda i: abs(i - tick))


D, K = [], {}
for cid, phrase, why in SUG:
    c = D80[cid]; pre = c["seg"][0]["t"].split(); post = c["seg"][2]["t"].split()
    W = pre + post; t = len(pre)                      # the rule's tick sits before W[t]
    j = t + john_off(cid); m = nearest(W, t, phrase)
    assert 0 <= j <= len(W) and j != m, (cid, j, m)
    lo, hi = max(0, min(j, m) - 40), min(len(W), max(j, m) + 40)
    marks = sorted([(j, "A"), (m, "B")])
    seg, at = [], lo
    for pos, mk in marks:
        seg.append({"t": " ".join(W[at:pos]) + " "}); seg.append({"m": mk}); at = pos
    seg.append({"t": " ".join(W[at:hi]) + " "})
    lab = KEY[cid]["label"]; ch = c["tr"].split("·")[1].strip()
    D.append(dict(id=cid, tr=f"{lab} · {ch} — {why}", ln=c["ln"], greek=c["greek"], prev="", next="",
                  before=c["before"][-3:], after=c["after"][:3], one=False, seg=seg))
    K[cid] = dict(label=lab, bekker=KEY[cid]["bekker"], john=W[j] if j < len(W) else None, suggested=phrase,
                  john_off=j - t, sugg_off=m - t, why=why)
print(len(D), "cards")

t = open(HERE + "../taylor-page-3/index.html").read()
a = t.index("const D = ") + len("const D = "); _, n = json.JSONDecoder().raw_decode(t[a:])
t = t[:a] + json.dumps(D, ensure_ascii=False) + t[a + n:]
t = t.replace("round3/", "critique/").replace("Bekker ticks — round 3", "Bekker ticks — critique of rulings")
t = t.replace('data-k="A" aria-pressed="false">A</button>', 'data-k="A" aria-pressed="false">Keep yours</button>')
t = t.replace('data-k="B" aria-pressed="false">B</button>', 'data-k="B" aria-pressed="false">Accept</button>')
t = t.replace('<span class="mk ${s.m}">${s.m}</span>', '<span class="mk ${s.m}">${s.m === "A" ? "yours" : "suggested"}</span>')
for must in ["critique/", ">Keep yours</button>", ">Accept</button>", '"yours" : "suggested"', ">Both fine</button>"]:
    assert must in t, must
assert "round3" not in t
t = t.replace("<title>Bekker ticks — critique of rulings</title>", "<title>Bekker ticks — critique of rulings</title>\n"
              "<meta name=\"claude:search\" content=\"A ruling page of cards, each a Greek line with its English translation "
              "and two marked spots where the line might begin: the reader's earlier ruling and a suggested change. The "
              "reader keeps theirs, accepts the suggestion, calls both fine, or taps a third word. Bekker line placements in "
              "English translations of Aristotle.\">", 1)
assert 'name="claude:search"' in t
os.makedirs(HERE + "critique", exist_ok=True)
open(HERE + "critique/index.html", "w").write(t)
json.dump(K, open(HERE + "critique/key.json", "w"), indent=1, ensure_ascii=False)

src = open(HERE + "../rules-pilot/lookup.py", encoding="utf-8").read()            # tap-to-define data
src = src.replace('HERE=os.path.dirname(os.path.abspath(__file__))+"/"', f'HERE={HERE + "critique/"!r}', 1)
src = src.replace('WORK={"ENross":"EN","ENostwald":"EN"}', 'WORK={"ENross":"EN","ENostwald":"EN","NE":"EN"}', 1)
assert "critique/" in src and '"NE":"EN"' in src
exec(compile(src, "lookup.py", "exec"), {"__name__": "__main__", "__file__": HERE + "../rules-pilot/lookup.py"})
