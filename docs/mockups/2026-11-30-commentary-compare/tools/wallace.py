# Wallace's English (the site's second De anima translation; R2 key "ross", label in manifests/DA.yaml:
# "Edwin Wallace (Cambridge, 1882)") for the lines the mockup holds, 402a1-403a2.
# The site marks Wallace only every 5 Bekker lines, and an estimate between marks put four sentences on the
# wrong line (one into lectio 2). So each Wallace sentence is placed by hand at the Greek words it renders
# (PLACE below, checked against the Greek line by line). The script fails if a sentence in the range is not placed.
import json, re, sys
seg = json.load(open(sys.argv[1]))['segments']
data = json.load(open(sys.argv[2]))
held = [l['loc'] for l in data['aristotle']['lines']]
greek = {s['column'] + str(g['n']): g['text'] for s in seg for g in s['greek']}
PLACE = [  # Wallace's opening words -> Bekker line, Greek words where the sentence's Greek begins
    ('The acquisition of knowledge', '402a1', 'Τῶν καλῶν'),
    ('And, besides,', '402a4', 'δοκεῖ δὲ'),
    ('The object of our enquiry', '402a7', 'ἐπιζητοῦμεν'),
    ('By far in every way', '402a10', 'πάντῃ δὲ'),
    ('The object of investigation is', '402a11', 'καὶ γάρ'),
    ('It might therefore be supposed', '402a13', 'τάχ'),
    ('But if there be no one common method', '402a16', 'εἰ δὲ μὴ'),
    ('And even if it were clear', '402a19', 'ἐὰν δὲ'),
    ('The first point however', '402a23', 'πρῶτον'),
    ('We must further ask', '402a25', 'ἔτι δὲ'),
    ('Another question, we shall have to ask', '402b1', 'σκεπτέον'),
    ('Special care must be taken', '402b5', 'εὐλαβητέον'),
    ('Should it however be ascertained', '402b9', 'ἔτι δέ'),
    ('And here again it is difficult', '402b10', 'χαλεπὸν'),
    ('And supposing we determine', '402b14', 'εἰ δὲ τὰ ἔργα'),
    ('The truth however seems', '402b16', 'ἔοικε'),
    ("When, in fact, we are able", '402b22', 'ἐπειδὰν'),
    ('And thus all definitions', '402b26', 'ὥστε'),
    ('It is a further question', '403a3', 'ἀπορίαν'),
]
# per column (402a, 402b, 403a); a column's text ends without a space, so a space is added between columns
sents = [t for s in seg[:3] for r in s['ross'] for t in re.findall(r'.+?(?:[.?!](?=\s)|$)\s*', r['text'].rstrip() + ' ', re.S)]
res, i = {l: [] for l in held}, 0
for t in sents:
    if i < len(PLACE) and t.startswith(PLACE[i][0]):
        w, loc, g = PLACE[i]; i += 1
        assert g in greek[loc], (loc, g)
        cur = (loc, round(greek[loc].index(g) / len(greek[loc]), 3))
    elif i == 0: sys.exit('Wallace does not open with the first placed sentence')
    if cur[0] in res: res[cur[0]].append({'f': cur[1], 't': t})
    elif i == len(PLACE): break
    else: sys.exit('sentence outside the held lines before the last placement: ' + t[:60])
if i != len(PLACE): sys.exit('placed only %d of %d; next: %s' % (i, len(PLACE), PLACE[i][0]))
for loc, v in res.items():
    for x in v: print(f'{loc:7} f={x["f"]:.2f} | {x["t"][:90]!r}', file=sys.stderr)
print(json.dumps(res, ensure_ascii=False, indent=0))
