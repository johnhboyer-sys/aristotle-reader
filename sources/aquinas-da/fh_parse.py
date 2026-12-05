"""Foster-Humphries (isidore.co, Kenny's HTML) by Pirotta paragraph: python3 -I aq_fh_parse.py <DeAnima.htm> <out.json>"""
import re, html, json, sys
s = open(sys.argv[1], encoding='utf-8', errors='replace').read()
blocks = [re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', '<' + b))).strip() for b in re.split(r'<p\b', s)]
mode, fh, cur = None, {}, None
ARI_END = re.compile(r'§§?\s*\d+(?:\s*-\s*\d+)?[a-z]?\s*$')          # a section of Aristotle's text ends "§ 14" or "§§ 178-80"
for b in blocks:
    if not b: continue
    U = b.upper()
    if re.match(r'^ST\.? THOMAS(.S)? COMMENTARY', U): mode = 'c'; cur = None; continue
    if re.match(r'^(LECTIO|BOOK)\b', U): continue
    if U == 'TEXT': mode = 'a'; cur = None; continue   # the head of the next section of Aristotle ("TEXT", its lines, its title): not the paragraph before
    if not b.startswith('§') and ARI_END.search(b): mode = 'a'; cur = None; continue
    m = re.match(r'^§\.?\s*(\d+)\s*[.,]\s*(.*)', b)
    if not m and mode == 'c' and cur is not None:   # the next number without the § sign or its stop ("61. Thirdly", "§ 691 With")
        m = re.match(r'^(?:§\.?\s*)?(%d)\s*[.,]?\s+(.*)' % (cur + 1), b) or re.match(r'^\d(%d)\.\s+(.*)' % (cur + 1), b)   # "135." for 35
    if m and mode == 'c':
        k = int(m.group(1))
        if cur is not None and k != cur + 1 and (k in fh or k < cur):   # a slip in Kenny's numbering: it repeats or goes back
            print(f'number {k} after {cur}: taken as {cur + 1}: {m.group(2)[:60]!r}', file=sys.stderr); k = cur + 1
        elif cur is not None and k != cur + 1:
            print(f'number {k} after {cur} (gap)', file=sys.stderr)
        cur = k; fh[cur] = m.group(2)
    elif mode == 'c' and cur is not None:
        fh[cur] += '\n\n' + b
end = fh[874].find('Let this suffice for the present concerning the soul.')   # after it, FINIS and Ivo Thomas's note on III, 744-5
assert end > 0; fh[874] = fh[874][:end + len('Let this suffice for the present concerning the soul.')]
json.dump({str(k): fh[k] for k in sorted(fh)}, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1)
print(len(fh), 'missing', [n for n in range(1, 875) if n not in fh])
