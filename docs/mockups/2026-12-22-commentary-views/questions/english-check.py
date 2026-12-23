"""python3 -I questions/english-check.py PAGE DA_DATA SCANS [--prove]
The passages on the page against (1) the site's data, word for word, and (2) the 1931 and 1882 printings:
SCANS holds worksofaristotle03arisuoft.txt and aristotelsperip00wallgoog.txt, the archive.org text of each scan.
Prints every word that differs from the scan, for a person to read against the scan. --prove drops a word first."""
import re, sys, json, html, difflib, unicodedata
page, da, scans = sys.argv[1:4]; t = open(page, encoding='utf-8').read(); bad = n = 0
W = lambda s: re.findall(r'\w+', unicodedata.normalize('NFC', s).lower())
text = lambda s: html.unescape(re.sub(r'<[^>]+>', ' ', s))
B = [json.load(open(f'{da}/book-0{b}.json', encoding='utf-8'))['segments'] for b in (1, 2, 3)]
src = {'s': [W(' '.join(s['english']['text'] for s in b)) for b in B], 'w': [W(' '.join(r['text'] for s in b for r in s['ross'])) for b in B], 'g': [W(' '.join(g['text'] for s in b for g in s['greek'])) for b in B]}
scan = {k: W(re.sub(r'-\s+', '', open(f'{scans}/{f}.txt', encoding='utf-8').read())) for k, f in (('s', 'worksofaristotle03arisuoft'), ('w', 'aristotelsperip00wallgoog'))}
inside = lambda a, b: any(b[i:i + len(a)] == a for i in range(len(b) - len(a) + 1) if b[i] == a[0])
arts = re.findall(r'<article data-r="([^"]+)">(.*?)</article>', t, re.S)
for r, a in arts:
    got = {'g': re.search(r'class="gr"[^>]*>(.*?)</div>', a, re.S)[1], 's': re.search(r'data-w="s"><h4>.*?</h4>(.*?)</div>', a, re.S)[1], 'w': re.search(r'data-w="w"><h4>.*?</h4>(.*?)</div>', a, re.S)[1]}
    got['g'] = re.sub(r'<b>.*?</b>', '', got['g'])
    for k, v in got.items():
        w = W(text(v)); n += 1
        if '--prove' in sys.argv: del w[len(w) // 2]
        if len(w) < 8 or not any(inside(w, b) for b in src[k]): bad += 1; print('FAIL', r, k, 'is not in the data word for word')
        if k == 'g': continue
        S = scan[k]; g = set(zip(w, w[1:], w[2:])); hits = [i for i in range(len(S) - 2) if (S[i], S[i + 1], S[i + 2]) in g]
        lo = max(hits, key=lambda i: sum(i <= h < i + len(w) * 1.6 for h in hits)); z = S[lo:lo + int(len(w) * 1.7) + 20]; m = difflib.SequenceMatcher(None, w, z, autojunk=False).get_opcodes()
        d = [(' '.join(w[a0:a1]), ' '.join(z[b0:b1])[:60]) for o, a0, a1, b0, b1 in m if o != 'equal' and a0 < len(w)]
        print(f'{r} {"Smith" if k == "s" else "Wallace"}: {len(w)} words; differs from the scan at', d or 'nothing')
print(len(arts), 'passages,', n, 'texts,', bad, 'failed'); sys.exit(1 if bad or len(arts) != 5 else 0)
