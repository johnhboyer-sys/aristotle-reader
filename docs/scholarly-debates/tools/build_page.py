#!/usr/bin/env python3
"""Build the guide page, checking every quotation as it is set.

usage: build_page.py REC_ROOT PRIM_DIR OUT.html
REC_ROOT: the readers' folders. PRIM_DIR: the site's Greek/English books (Work_book-NN.json) and
Corpus Thomisticum pages (ct_*.html). Any quotation not found where the record says stops the build.
"""
import html, json, pathlib, re, sys, unicodedata
here = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent/'page')]
from checkquotes import find, norm, parts
import content as C
REC, PRIM, OUT = map(pathlib.Path, sys.argv[1:4])
E = html.escape
done = dict(quotes=0, passages=0)
USED = []   # the excerpts set on the page, written beside it so a later session can check them again
W, BY = {}, {}
rank = {'read': 0, 'part': 1, 'abstract': 2, 'reported': 3}
for f in sorted(REC.glob('*/works/*.json')):
    w = json.loads(f.read_text()); r = f.parts[-3]; BY[r, w['id']] = w
    if w['id'] not in W or rank[w['access']] < rank[W[w['id']]['access']]: W[w['id']] = w
REREAD = {w['id'] for f in (REC.parent/'blind').glob('*/works.json') for w in json.loads(f.read_text())}

def die(*a): sys.exit('STOP ' + ' '.join(map(str, a)))
SURNAME = {'averroes1194': 'Averroes', 'avicenna1037': 'Avicenna', 'scotus1308': 'Scotus', 'owens1989': 'J. Owens', 'frede1987': 'M. Frede', 'gambi2023thesis': 'Gambi', 'pavan1996': 'Paván', 'alexander200': 'Alexander', 'hintikka1959': 'Hintikka', 'artola1964': 'Artola', 'cajetan1498': 'Cajetan', 'delibera1989': 'de Libera', 'muralt1963': 'de Muralt', 'muralt1966': 'de Muralt', 'vanleeuwen1936': 'van Leeuwen', 'simon1960': 'Simon', 'chapa2020': 'Chapa Montes', 'menndraft': 'Menn', 'munoz2023': 'Muñoz', 'owens1951': 'J. Owens', 'guyomarch2022': 'Guyomarc’h', 'mansion1980': 'S. Mansion'}
def surname(i):
    if i in SURNAME: return SURNAME[i]
    a = W[i]['author']; a = a.split(',')[0] if ',' in a else a.split()[-1]
    return a
def label(i):
    y = {'menndraft': 'draft', 'zingano2025book': '2025, book', **YEAR, **SUFFIX}.get(i, str(W[i]['year']))
    if i in ('landry1922b',): y = '1922'
    return f'{surname(i)} {y}'
YEAR = {'alexander200': 'c. 200', 'porphyry300': 'c. 300', 'syrianus430': 'c. 430', 'boethius510': 'c. 510', 'philoponus520': 'c. 520', 'simplicius540': 'c. 540', 'asclepius550': 'c. 550', 'averroes1194': 'c. 1190', 'avicenna1037': 'c. 1025', 'scotus1308': 'c. 1300'}
SUFFIX = {'salas2009a': '2009a', 'salas2009b': '2009b', 'domaradzki2016b': '2016b', 'gambi2023thesis': '2023 (thesis)'}
STATUS = {'read': 'read', 'part': 'read in part', 'abstract': 'abstract', 'reported': 'secondhand'}
used = set(); WHERE = {}; HERE = 0   # which questions cite each work
def link(i, words=None):
    if i not in W: die('no record', i)
    if i not in C.BIB: die('not in the bibliography', i)
    used.add(i); WHERE.setdefault(i, []); HERE and HERE not in WHERE[i] and WHERE[i].append(HERE); return f'<a href="#b-{i}">{E(words or label(i))}</a>'
def rich(s): return re.sub(r'&lt;(/?)(b|gk)&gt;', lambda m: f'<{m[1]}{"i" if m[2] == "gk" else "b"}>', rich0(s))
def rich0(s): return re.sub(r'\[\[([a-z0-9]+)(?:\|([^\]]+))?\]\]', lambda m: link(m[1], html.unescape(m[2]) if m[2] else None), E(s, quote=False))
def chip(i):
    st = W[i]['access']; return f'<li class="{st}">{link(i)}' + (f' <small>{STATUS[st]}</small>' if st in ('reported', 'abstract') else '') + '</li>'
LANG = {'grc': 'Greek', 'it': 'Italian', 'fr': 'French', 'de': 'German', 'pt': 'Portuguese', 'es': 'Spanish'}
def quote(q):
    w = BY[q['r'], q['w']]; x = w[q['kind']][q['i']]; text = q['text'] or x['quote']
    t = REC/q['r']/'txt'/(x.get('txt') or w['txt'])
    if not find(text, t.read_text(errors='replace').split('\f'), int(x['fp'])): die('quotation not found', q['w'], text[:80])
    done['quotes'] += 1; USED.append(dict(work=q['w'], excerpt=text, file_page=x['fp'], page=x['page'], text_file=t.name, opened_url=w.get('opened_url'), through=w.get('reported_by')))
    lang = x.get('lang') or 'en'
    q = {**q, 'tr': q['tr'] or (x.get('translation') if lang != 'en' and not q['text'] else None)}
    if q['tr']: q['tr'] = re.sub(r' \(from \w+\'s Italian\)$', '', q['tr'])
    if (lang != 'en') != bool(q['tr']): die('translation missing or not needed', q['w'], lang)
    page = str(x['page']); to = {'grenet1970': 'salis2019'}.get(q['w'], q['w']); link(to)   # the text that was read
    cite = q['cite'] or f"{label(q['w'])}{', trans. 1953' if q['w'] == 'cajetan1498' else ''}, {'p. ' if page[0].isdigit() else ''}{page}"
    if '(page not shown)' in cite: cite = f"{label(q['w'])} (page not shown in the copy read)"
    if w['access'] == 'reported' and not q['cite']: die('secondhand quotation needs its own citation', q['w'])
    o = f'<p lang="{lang}">“{E(q["pre"] + text, quote=False)}”</p>'
    if q['tr']: o = f'<p>“{E(q["tr"], quote=False)}”</p><p class="orig" lang="{lang}">{E(text, quote=False)}</p>'
    return f'<blockquote>{o}<cite><a href="#b-{to}">{E(cite)}</a>{" · AI translation (Claude)" if q["tr"] else ""}</cite></blockquote>'

def passage(k):
    p = C.P[k]; ref, url, orig, lang, eng, note = p[:6]
    if lang == 'grc':
        m = re.match(re.escape(C.R)+r'/(\w+)/book/(\d+)\?loc=(\w+):(\d+)', url)
        segs = json.loads((PRIM/f'{m[1]}_book-{int(m[2]):02d}.json').read_text())['segments']
        at = next(i for i, s in enumerate(segs) if s['column'] == m[3]); s = segs[at]
        gk = re.sub(r'-\n', '', '\n'.join(l['text'] for l in s['greek'] if l['n'] >= int(m[4])))
        ens = [segs[k]['english']['text'] if v == 'english' else ' '.join(x['text'] for x in segs[k].get(v) or []) for v in ('english', 'ross') for k in range(max(0, at-1), min(len(segs), at+2))]
        ens = [' '.join(ens[:len(ens)//2]), ' '.join(ens[len(ens)//2:])]   # the column with its neighbours, in each translation
    else:
        t = (PRIM/f'ct_{p[6]}.html').read_text(encoding='latin-1')
        gk = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?is)<script.*?</script>', ' ', t))); ens = None
    if not find(orig, [gk], 1): die('passage not found', k)
    if ens and not any(find(eng, [t], 1) for t in ens): die('English not found', k)
    done['passages'] += 1
    ho, he = E(orig), E(eng, quote=False)
    for a, z in zip(C.MARK[k][::2], C.MARK[k][1::2]):
        if a not in orig or z not in eng: die('nothing to mark', k, a, z)
        ho, he = ho.replace(E(a), f'<mark>{E(a)}</mark>'), he.replace(E(z, quote=False), f'<mark>{E(z, quote=False)}</mark>')
    return f'<li><h4><a href="{E(url)}">{E(ref)}</a></h4><p class="{lang}" lang="{lang}">{ho}</p><p>{he}</p><p class="note">{rich(note)}</p></li>'

def question(n, q):
    global HERE; HERE = n
    start = ''.join(f'<li><b>{link(i)}</b> <span>{rich(why)}</span></li>' for i, why in q['start'])
    pos = ''.join(f'<article><h4>{E(h, quote=False)}</h4><ul class="who">{"".join(map(chip, ids))}</ul><p>{rich(t)}</p>{"".join(map(quote, qs))}</article>' for h, ids, t, qs in q['positions'])
    ex = ''.join(f'<li><b>{E(a)}</b><span>{rich(b)}</span></li>' for a, b in q['exchange'])
    fold = lambda t, body, c='': f'<details class="fold {c}" open><summary><h3>{t}</h3></summary>{body}</details>'
    obj = fold('The strongest objections', '<dl class="obj">' + ''.join(f'<div><dt>{E(a)}</dt><dd>{rich(b)}</dd></div>' for a, b in q['objections']) + '</dl>') if q.get('objections') else ''
    return f'''<section class="q" id="q-{q['id']}"><header><span class="num">{n}</span><h2>{E(q['q'], quote=False)}</h2></header>
<p class="brief">{rich(q['brief'])}</p><div class="start"><h3>Start with</h3><ul>{start}</ul></div>{C.FRAME.replace('{{CAT}}', '<ul class="lead">'+passage('CAT')+'</ul>') if q.get('frame') else ''}
{fold(f"The passages it turns on ({len(q['passages'])})", f"""<ul class="pass">{''.join(map(passage, q['passages']))}</ul>""")}
<h3>The positions</h3><div class="pos">{pos}</div><p class="note sorting"><b>Whose sorting?</b> {rich(q['sorting'])}</p>{obj}
<div class="two">{fold('How the exchange went', f'<ol class="ex">{ex}</ol><p><b>Talking past each other.</b> {rich(q["past"])}</p>')}
<div><h3>Still open</h3><ul class="open">{''.join(f'<li>{rich(o)}</li>' for o in q['open'])}</ul></div></div></section>'''

def bib(i):
    w = W[i]; st = w['access']; year = {'menndraft': 'draft', 'cajetan1498': '1498', **YEAR}.get(i, w['year'])
    a = w['author']; a = ' '.join(reversed(a.split(', ', 1))) if re.fullmatch(r"[^,]+, [^,]+", a) and i != 'cajetan1498' else a
    if i == 'klubertanz1960': pass
    url = 'https://doi.org/'+w['doi'] if w.get('doi') else (w.get('opened_url') or w.get('catalogue') or '')
    if i == 'menndraft' or st in ('read', 'part') and not w.get('doi'): url = w.get('opened_url') or url
    where = (w.get('container') or '') + (f" {w['volume']}" if w.get('volume') else '') + (f", {w['pages'].replace('-', '–')}" if w.get('pages') else '')
    where = BIBWHERE.get(i, where)
    title = E(re.sub(r'"([^"]*)"', r'“\1”', BIBTITLE.get(i, w['title'])).replace("'", '’'), quote=False)
    ext = f' <span class="ext">Read: {E(re.sub(r'"([^"]*)"', r'“\1”', w["read_extent"]), quote=False)}.</span>' if st == 'part' and len(w.get('read_extent') or '') < 90 else ''
    via = f' <span class="ext">Through: {E(VIA[i], quote=False)}.</span>' if st == 'reported' and i in VIA else ''
    if st == 'reported' and i not in VIA: die('say through whom', i, w.get('reported_by'))
    return f'<li id="b-{i}"><p><b>{E(a, quote=False)}</b>, {f"""<a href="{E(url)}">{title}</a>""" if url.startswith("http") else title} ({year}). {E(where, quote=False)}.</p><p>{E(C.BIB[i], quote=False)}</p><p class="tags"><span class="{st}">{STATUS[st]}</span>{"<span>second reader</span>" if i in REREAD else ""}{ext}{via}{'<span class="ext">Free online.</span> ' if i in FREE else ''}{'<span class="ext">Question'+('s ' if len(WHERE[i]) > 1 else ' ')+', '.join(map(str, sorted(WHERE[i])))+'.</span>' if WHERE.get(i) else ''}</p></li>'
from bibfix import BIBWHERE, BIBTITLE, VIA
from figures import FIGS

for i in C.BIB:
    if i not in W: die('bibliography without a record', i)
qs = ''.join(question(n, q) for n, q in enumerate(C.QUESTIONS, 1)); HERE = 0
card = lambda n, d, ids, first: f'<article><h4>{E(n, quote=False)}</h4><p>{rich(d)}</p><ul class="who">{"".join(map(chip, ids))}</ul><p class="note">Reads first: {E(first, quote=False)}</p></article>'
ap = ''
for g, line, cards in C.APPROACHES:
    ap += f'<div class="grp"><h3>{E(g)}</h3><p>{E(line, quote=False)}</p></div>'
    for kind in dict.fromkeys(c[0] for c in cards):
        ap += (f'<h4 class="kind">{E(kind)}</h4>' if kind else '') + '<div class="ap">' + ''.join(card(*c[1:]) for c in cards if c[0] == kind) + '</div>'
story = ''.join(f'<div><h3>{E(a)}</h3><p>{rich(b)}</p></div>' for a, b in C.STORY)
agreed, gaps = (''.join(f'<li>{rich(x)}</li>' for x in l) for l in (C.AGREED, C.GAPS))
terms = ''.join(f'<div><dt>{E(a)}</dt><dd>{rich(b)}</dd></div>' for a, b in C.TERMS)
first = ''.join(f'<li><div><b>{rich(a)}</b><p>{rich(b)}</p></div></li>' for a, b in C.FIRST)
now = ''.join(f'<div><h3>{E(a)}</h3><p>{rich(b)}</p></div>' for a, b in C.NOW)
FREE = {w['id'] for w in BY.values() if w['access'] in ('read', 'part') and str(w.get('opened_url') or '').startswith('http')}
note, reads = rich(C.APPROACH_NOTE), rich(C.READS)
key = lambda i: unicodedata.normalize('NFKD', re.sub(r'^(J\. |S\. |de |van )', '', surname(i))).encode('ascii', 'ignore').decode().lower() + str(W[i]['year'])
T = (here.parent/'page'/'template.html').read_text()
n = {k: sum(W[i]['access'] == k for i in C.BIB) for k in rank}
rep = dict(TITLE=E(C.TITLE), STAND=E(C.STAND), APPROACHES=ap, APPROACHNOTE=note, QUESTIONS=qs, READS=reads,
  NAV=''.join(f'<a href="#q-{q["id"]}">{E(q["short"])}</a>' for q in C.QUESTIONS), INDEX=''.join(f'<li><a href="#q-{q["id"]}">{E(q["q"], quote=False)}</a></li>' for q in C.QUESTIONS),
  BIB=''.join(bib(i) for i in sorted(C.BIB, key=key)), MISSING=''.join(f'<li><p><b>{E(a, quote=False)}</b></p><p>{E(b, quote=False)}. {E(c, quote=False)}</p></li>' for a, b, c in C.MISSING),
  STORY=story, AGREED=agreed, TERMS=terms, FIRST=first, NOW=now, GAPS=gaps,
  CHECK=''.join(f'<li>{rich(c)}</li>' for c in C.CHECK).replace('@OPENED@', str(sum(rank[w['access']] < 2 for w in W.values())-1)).replace('@OTHER@', str(sum(rank[w['access']] >= 2 for w in W.values()))), COUNTS=f'{len(C.BIB)} works: {n["read"]} read whole, {n["part"]} in part, {n["abstract"]} from an abstract, {n["reported"]} secondhand')
for k, v in (rep | FIGS).items():
    if '{{'+k+'}}' not in T: die('template lacks', k)
    T = T.replace('{{'+k+'}}', v)
if '{{' in T: die('unfilled', re.search(r'\{\{.*?\}\}', T)[0])
def italics(t):
    """Transliterated Greek in italics, everywhere the reader sees text."""
    head, body = t.split('<body>', 1)
    return head + '<body>' + ''.join(x if x.startswith('<') else re.sub(r'\b(pros hen|analogia entis|analogia|tertium quid|ad unum|kleis)\b', r'<i>\1</i>', x, flags=re.I) for x in re.split(r'(<script.*?</script>|<i>.*?</i>|<[^>]*>)', body, flags=re.S))
T = italics(T)
for i in set(C.BIB) - used: print('in the bibliography but not cited:', i)
if not done['quotes'] or not done['passages']: die('nothing was checked')
OUT.write_text(T); OUT.with_name('excerpts.json').write_text(json.dumps(USED, ensure_ascii=False, indent=1)+'\n'); print(done, len(C.BIB), 'works', rep['COUNTS'], len(T)//1000, 'KB')
