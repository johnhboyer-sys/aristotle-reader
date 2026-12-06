"""Aquinas, Sentencia libri De anima, whole, by Pirotta (Marietti) paragraph n. 1–874: Latin and Foster–Humphries English.
Run from this folder: python3 -I build.py   -> aquinas-de-anima.json
Latin: ct/can1–3.html (Corpus Thomisticum). English: en/DeAnima.htm (isidore.co, Kenny's HTML), parsed by fh_parse.py."""
import html, json, re, subprocess, sys
subprocess.run([sys.executable, '-I', 'fh_parse.py', 'en/DeAnima.htm', 'fh.json'], check=True)
fh = json.load(open('fh.json'))
def house(s):
    """House style for Latin (owner, 2026-12-05): "etc." spelled out, "idest" as two words.
    "etc." keeps its stop only where the sentence ends there (end of text, or a capital follows)."""
    s = re.sub(r'\b([Ee])tc\.(?=\s*$|\s+[A-Z])', lambda m: m.group(1) + 't cetera.', s)
    s = re.sub(r'\b([Ee])tc\.', lambda m: m.group(1) + 't cetera', s)
    return re.sub(r'\b([Ii])dest\b', lambda m: m.group(1) + 'd est', s)


PAR = re.compile(r'\[(\d+)\]\s*Sentencia De anima, lib\. (\d) l\. (\d+) n\. (\d+)\s*(.*?)(?=\[\d+\]\s*Sentencia De anima|\Z)', re.S)
out = []
for b in (1, 2, 3):
    s = open(f'ct/can{b}.html', encoding='utf-8', errors='replace').read()
    s = re.sub(r'<script.*?</script>', '', s, flags=re.S | re.I)
    t = html.unescape(re.sub(r'<[^>]+>', '\n', s))
    for m in PAR.finditer(t):
        la = re.sub(r'\s+', ' ', m.group(5)).strip()
        la = re.sub(r'\s*© \d{4} Fundación Tomás de Aquino.*$', '', la)
        la = re.sub(r'\s*(Liber \d+\s*)?(Lectio \d+\s*)*$', '', la).strip()
        la = re.sub(r'\s+([,.;:?!])', r'\1', la)   # CT leaves a space where a lemma's markup ends ("notitiam , idest"); the reader drops it
        la = house(la)   # house style (owner, 2026-12-05): "etc." -> "et cetera", "idest" -> "id est"
        p = {'ct_id': int(m.group(1)), 'book': int(m.group(2)), 'lectio': int(m.group(3)), 'ct_n': int(m.group(4)), 'la': la}
        if (b, p['lectio'], p['ct_n']) == (1, 13, 2):   # CT runs Pirotta's n. 193 and 194 together; 194 is "Alia dubitatio est" (FH "Again, one might ask")
            i = la.index('Alia dubitatio est')
            out += [dict(p, la=la[:i].strip()), dict(p, la=la[i:].strip())]
        else:
            out.append(p)
assert len(out) == 874, len(out)
for k, p in enumerate(out, 1):
    p['n'] = k; p['en'] = fh[str(k)]
json.dump([{k: p[k] for k in ('n', 'book', 'lectio', 'ct_id', 'ct_n', 'la', 'en')} for p in out],
          open('aquinas-de-anima.json', 'w'), ensure_ascii=False, indent=1)
print(len(out), 'paragraphs')
