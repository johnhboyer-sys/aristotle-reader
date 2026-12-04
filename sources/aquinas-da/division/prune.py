"""Owner, 2026-12-03: "This isn't a divisio" (of Aquinas's ten arguments against Empedocles, n. 180-191).
A divisio splits Aristotle's text into parts ("dividitur in", "primo ... secundo ... ibi"); counting arguments inside a part
("primam rationem ponit", "decem rationibus: quarum prima") is not one. Drops every part announced that way, with the steps inside it.
Reads whole-with-arguments.json (stitch.py's output), writes whole.json."""
import json, re, collections
W = json.load(open('whole-with-arguments.json'))
kids = collections.defaultdict(list)
for n in W: kids[n['parent']].append(n)
ORD = 'primam|secundam|tertiam|quartam|quintam|sextam|septimam|octavam|nonam|decimam|undecimam|duodecimam|ultimam|aliam'
ARG = re.compile(rf'\b({ORD})\s+rationem\b|\bquarum prima\b|\bprima ratio\b|\bcirca primam rationem\b|\brationibus\b.*\bprim', re.I)
gone = set()
for n in W:
    if ARG.search(n['la']):
        st = [n]
        while st: x = st.pop(); gone.add(x['id']); st += kids[x['id']]
out = [n for n in W if n['id'] not in gone]
json.dump(out, open('whole.json', 'w'), ensure_ascii=False, indent=1)
print(len(W), '->', len(out), 'parts;', len(gone), 'dropped as arguments, not parts of the text')
