#!/usr/bin/env python3
"""Check every quotation in the work records against the text that was opened.

usage: checkquotes.py REC_DIR [REC_DIR ...]      (each holds works/*.json and txt/*.txt)

A text file has one form feed between pages, as pdftotext writes it. A quotation
names the file page (`fp`, counted from 1); it must be found on that page, or
running on from it to the next. Only letters and digits are compared, so line
breaks, hyphenation, ligatures and quotation marks don't matter, but every word
does. " ... " or "[...]" in a quotation marks a cut; the parts must come in order.
Exits 1 on any miss, on a missing field, or when nothing was checked.
"""
import json, re, sys, unicodedata, pathlib

def norm(s):
    s = unicodedata.normalize('NFKD', s).lower().replace('ß', 'ss').replace('ς', 'σ')
    return ''.join(c for c in s if c.isalnum())

def parts(q):
    return [p for p in (norm(x) for x in re.split(r'\[?\s*(?:\.\s?\.\s?\.|…)\s*\]?', q)) if p]

def find(q, pages, fp):
    """True if the quotation starts on file page fp (it may run on one page)."""
    if not 1 <= fp <= len(pages): return False
    text = norm(pages[fp-1]) + (norm(pages[fp]) if fp < len(pages) else '')
    ps, at = parts(q), 0
    if not ps or sum(map(len, ps)) < 12: return False
    for i, p in enumerate(ps):
        at = text.find(p, at)
        if at < 0 or (i == 0 and at >= len(norm(pages[fp-1]))): return False
        at += len(p)
    return True

def quotes(w):
    for kind in ('positions', 'links'):
        for i, x in enumerate(w.get(kind, [])):
            if x.get('quote'): yield f'{kind}[{i}]', x

def main(dirs):
    n = bad = missing = 0
    for d in map(pathlib.Path, dirs):
        for f in sorted((d/'works').glob('*.json')):
            w = json.loads(f.read_text())
            for where, x in quotes(w):
                n += 1
                t = d/'txt'/(x.get('txt') or w.get('txt') or 'none')
                if not t.is_file(): print('NO TEXT', f.name, where, t.name); bad += 1; continue
                pages = t.read_text(errors='replace').split('\f')
                if not x.get('fp') or not x.get('page'): print('NO PAGE', f.name, where); bad += 1; continue
                if not find(x['quote'], pages, int(x['fp'])):
                    other = [i+1 for i in range(len(pages)) if find(x['quote'], pages, i+1)]
                    print('MISS', f.name, where, 'fp', x['fp'], 'found on', other or 'no page', '|', x['quote'][:90]); bad += 1
            for i, x in enumerate(w.get('positions', [])):
                if not x.get('quote'): print('UNSUPPORTED', f.name, f'positions[{i}]'); missing += 1
    print(f'{n} quotations examined, {bad} failed, {missing} positions without a quotation')
    return 1 if bad or missing or not n else 0

if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
