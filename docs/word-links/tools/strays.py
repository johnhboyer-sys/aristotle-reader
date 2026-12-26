"""Links to read again: English lit away from the English of the Greek words around it, which is where a word borrowed from
another clause shows. Many are right (Ostwald reorders); this only says where to look.
  python3 -I docs/word-links/tools/strays.py <build/dist> <book> [distance, 6]
A line: the unit = its lit words, then the English its neighbours' links cover with the stray in *stars*."""
import json, re, sys
from pathlib import Path
dist, B, FAR = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 6
WORD = re.compile(r"[A-Za-z’'-]+"); MARK = re.compile(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]")
book, links = (json.loads((dist / p).read_text()) for p in (f"EN/book-{B:02d}.json", f"EN/word-links/ostwald-{B:02d}.json"))
total = 0
for g in links["groups"]:
    text = " ".join(" ".join(MARK.sub("", p["text"]).strip() for sg in book["segments"] for p in sg.get("third") or [] if p["chapter"] == c) for c in g["chapters"])
    sp = [m.span() for m in WORD.finditer(text)]; U = g["units"]
    main = [[w for k in (1, 2) for w, _ in u[k]] for u in U]
    for i, u in enumerate(U):
        if not main[i]: continue
        near = [w for j in range(max(0, i - 3), min(len(U), i + 4)) if j != i for w in main[j]]
        far = [w for w in main[i] if near and min(abs(w - x) for x in near) >= FAR]
        if not far: continue
        total += 1; lo, hi = min(near + far), max(near + far); lo, hi = max(lo, min(far) - 14), min(hi, max(far) + 14)
        show = " ".join(("*%s*" if w in far else "%s") % text[slice(*sp[w])] for w in range(lo, hi + 1))
        print(f"{'-'.join(g['chapters'])} {u[0][0][0]}.{u[0][0][1]} {' '.join(t for *_, t in u[0])} = {' '.join(t for k in (1, 2) for _, t in u[k])} [{' '.join(' '.join(t for *_, t in U[j][0]) for j in range(max(0, i - 2), min(len(U), i + 3)))}] :: {show}")
print(total, "to look at")
