"""Line-level Greek of the commentaries on Aristotle in our TLG, from the Diogenes XML export.

Usage: python3 -I derive.py <export dir: .../Diogenes-Resources/xml/tlg> [out dir]

The export (perl xml-export.pl -c tlg -n AAAA -y, the verse-mode export stage1_greek.py also uses)
is raw TLG and never enters the repo (owner's rule, 2026-10-03). What this writes is derived,
line-level Greek, which may be committed (rule extended 2026-11-20).

For each work in WORKS it writes <id>.jsonl, one edition line a row:
  c    the citation above the line: the export's div numbers joined by "/" (their types are in
       works.json, "cit"), e.g. "15/21" = CAG vol. 15, page 21
  n    the line's number as the TLG gives it ("1T", "4P", "12" ...)
  t    the line's text: tags dropped, XML escapes undone, the elision mark ' as ’, spaces
       collapsed, NFC. A word broken at the line end keeps its hyphen, as printed.
  h    (if any) text the export marks as a heading on this line: titles, and the lemma heads,
       such as "p. 402a1 ..." in Philoponus; not repeated in t
  i    (if any) indent level: 1 = a new paragraph
  sp   (if any) words the edition spaces out (Aristotle's words quoted, in most editors)
  b    (if any) words set in bold as a lemma (seg type="lemma")
  sk   (if any) speaker label
and works.json, the catalogue: id, author, title, target, edition, citation scheme, counts.
"""
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

# id: (target Aristotle works, kind). kind: commentary | paraphrase | scholia | prolegomena | fragments
WORKS = {
    '0615.001': ('EN', 'commentary'),
    '0732.004': ('Meta', 'commentary'),
    '0732.005': ('APr', 'commentary'),
    '0732.006': ('Top', 'commentary'),
    '0732.007': ('Sens', 'commentary'),
    '0732.008': ('Mete', 'commentary'),
    '0732.015': ('APo', 'fragments'),
    '2001.038': ('APo', 'paraphrase'),
    '2001.039': ('Phys', 'paraphrase'),
    '2001.040': ('DA', 'paraphrase'),
    '2001.041': ('Mem Somn Insomn DivSomn', 'paraphrase'),
    '2001.042': ('APr', 'paraphrase'),
    '2034.007': ('Cat', 'commentary'),
    '2036.001': ('Cat', 'commentary'),
    '4013.001': ('Cael', 'commentary'),
    '4013.002': ('Cael', 'commentary'),
    '4013.003': ('Cat', 'commentary'),
    '4013.004': ('Phys', 'commentary'),
    '4013.005': ('DA', 'commentary'),
    '4015.001': ('Cat', 'commentary'),
    '4015.002': ('APr', 'commentary'),
    '4015.003': ('APo', 'commentary'),
    '4015.004': ('APo', 'commentary'),
    '4015.005': ('Mete', 'commentary'),
    '4015.006': ('GC', 'commentary'),
    '4015.007': ('GA', 'commentary'),
    '4015.008': ('DA', 'commentary'),
    '4015.009': ('Phys', 'commentary'),
    '4016.002': ('Cat', 'commentary'),
    '4016.003': ('Int', 'commentary'),
    '4016.004': ('APr', 'commentary'),
    '4016.005': ('APr', 'commentary'),
    '4017.001': ('Meta', 'commentary'),
    '4018.001': ('Meta', 'commentary'),
    '4019.001': ('Cat', 'prolegomena'),
    '4019.002': ('Cat', 'commentary'),
    '4019.003': ('Mete', 'commentary'),
    '4019.008': ('Int', 'scholia'),
    '4020.002': ('Cat', 'commentary'),
    '4020.003': ('APr', 'commentary'),
    '4026.001': ('Rhet', 'commentary'),
    '4026.002': ('Rhet', 'fragments'),
    '4026.003': ('Rhet', 'paraphrase'),
    '4027.001': ('Cat', 'paraphrase'),
    '4030.001': ('DA', 'paraphrase'),
    '4031.001': ('APo', 'commentary'),
    '4031.002': ('EN', 'commentary'),
    '4031.003': ('EN', 'commentary'),
    '4032.001': ('APo', 'commentary'),
    '4033.001': ('EN', 'commentary'),
    '4033.002': ('EN', 'commentary'),
    '4033.003': ('EN', 'paraphrase'),
    '4034.001': ('EN', 'commentary'),
    '4034.002': ('PN', 'commentary'),
    '4034.003': ('PA', 'commentary'),
    '4034.004': ('MA', 'commentary'),
    '4034.005': ('IA', 'commentary'),
    '4034.006': ('EN', 'commentary'),
    '4034.008': ('SE', 'commentary'),
    '4034.009': ('SE', 'commentary'),
    '4165.001': ('Int', 'commentary'),
    '4187.006': ('SE', 'commentary'),
    '4187.008': ('SE', 'commentary'),
    '4187.009': ('Cat', 'commentary'),
    '4193.002': ('SE', 'scholia'),
    '4193.003': ('SE', 'scholia'),
    '4193.004': ('SE', 'scholia'),
    '4193.010': ('SE', 'commentary'),
    '4193.012': ('SE', 'paraphrase'),
    '4201.001': ('SE', 'commentary'),
    '5015.001': ('SE', 'scholia'),
    '5015.002': ('SE', 'scholia'),
    '5015.003': ('EN', 'scholia'),
    '9004.001': ('APo', 'commentary'),
    '9019.001': ('Int', 'commentary'),
    '9020.001': ('Rhet', 'commentary'),
}

TOKEN = re.compile(r'<div type="([^"]+)" n="([^"]*)">|</div>|<l n="([^"]*)"([^>]*)>(.*?)</l>', re.S)
HEAD = re.compile(r'<label type="head"[^>]*>(.*?)</label>', re.S)
SPEAKER = re.compile(r'<label type="speaker"[^>]*>(.*?)</label>', re.S)
SPACED = re.compile(r'<hi rend="letter-spacing">(.*?)</hi>', re.S)
BOLD = re.compile(r'<seg type="lemma"[^>]*>(.*?)</seg>', re.S)
INDENT = re.compile(r'rend="indent\((\d+)\)"')


def clean(t):
    t = re.sub(r'<space[^>]*/>', ' ', t)
    t = re.sub(r'<[^>]+>', '', t)
    t = html.unescape(t).replace("'", '’')
    return unicodedata.normalize('NFC', re.sub(r'\s+', ' ', t)).strip()


def meta(s):
    def first(tag):
        m = re.search(rf'<{tag}>\s*(.*?)\s*</{tag}>', s, re.S)
        return clean(m.group(1)) if m else ''
    src = re.search(r'<sourceDesc>\s*<p>\s*(.*?)\s*</p>', s, re.S)
    return first('title'), first('author'), clean(src.group(1)) if src else ''


def derive(path):
    s = Path(path).read_text(encoding='utf-8')
    title, author, source = meta(s)
    body = s[s.index('<body>'):s.rindex('</body>')]
    stack, rows, types = [], [], []
    for m in TOKEN.finditer(body):
        if m.group(1):
            stack.append((m.group(1), m.group(2)))
            path_types = [t for t, _ in stack]
            if path_types not in types:
                types.append(path_types)
            continue
        if m.group(0) == '</div>':
            stack.pop()
            continue
        n, attrs, raw = m.group(3), m.group(4), m.group(5)
        heads = [clean(h) for h in HEAD.findall(raw)]
        rest = HEAD.sub('', raw)
        sk = [clean(x) for x in SPEAKER.findall(rest)]
        rest = SPEAKER.sub('', rest)
        row = {'c': '/'.join(v for _, v in stack), 'n': n, 't': clean(rest)}
        h = ' '.join(x for x in heads if x)
        if h:
            row['h'] = h
        ind = INDENT.search(attrs) or INDENT.search(raw)
        if ind:
            row['i'] = int(ind.group(1))
        sp = [clean(x) for x in SPACED.findall(rest) if clean(x)]
        if sp:
            row['sp'] = sp
        b = [clean(x) for x in BOLD.findall(rest) if clean(x)]
        if b:
            row['b'] = b
        if any(sk):
            row['sk'] = ' '.join(x for x in sk if x)
        rows.append(row)
    # Anything in the body outside a line or div tag is text this reader would drop: count it.
    outside = clean(TOKEN.sub('', body).replace('<body>', ''))
    return {'title': title, 'author': author, 'source': source, 'cit': types}, rows, outside


def main():
    src = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent
    cat = []
    for wid, (target, kind) in WORKS.items():
        f = src / f"tlg{wid.replace('.', '')}.xml"
        info, rows, outside = derive(f)
        if not rows:
            sys.exit(f'{wid}: no lines read from {f}')
        if outside:
            sys.exit(f'{wid}: text outside any line: {outside[:200]!r}')
        with open(out / f'{wid}.jsonl', 'w', encoding='utf-8') as fh:
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False, separators=(',', ':')) + '\n')
        words = sum(len(r['t'].split()) for r in rows)
        cat.append({'id': wid, 'author': info['author'], 'title': info['title'], 'target': target.split(),
                    'kind': kind, 'source': info['source'], 'cit': info['cit'], 'lines': len(rows),
                    'words': words, 'file': f'{wid}.jsonl'})
        print(f"{wid}  {len(rows):7d} lines {words:8d} words  {info['author'][:28]:28s} {info['title'][:60]}")
    (out / 'works.json').write_text(json.dumps(cat, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(len(cat), 'works,', sum(c['lines'] for c in cat), 'lines,', sum(c['words'] for c in cat), 'words')


if __name__ == '__main__':
    main()
