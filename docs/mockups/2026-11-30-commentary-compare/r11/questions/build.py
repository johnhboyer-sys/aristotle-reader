"""One page per question, each published as its own private artifact.  python3 build.py
Edit the questions here and the page in template.html; the pictures were taken from D on 2026-12-23.
6 and 7 show whole screens and use screens.html (John: "I need to see in full context and on desktop")."""
import os, html
here = os.path.dirname(os.path.abspath(__file__)); T = open(here + '/template.html', encoding='utf-8').read()
Q = {
 3: dict(title='3. The contents list', question='In the contents, should the open lecture show all its parts, or only the way down to the part you are reading?',
    o=['All the parts', 'Only the way down'], pic=300, width=720,
    rec='I recommend A: you can see the whole lecture and go straight to any part of it.',
    search='One design question about the contents list of a commentary reader: show every part of the open lecture, or only the path to the part being read. Two pictures, A and B, each with a button that saves the choice. A plain decision page or two-way poll.'),
 8: dict(title='8. The unused draft English', question='Should we delete or keep our own draft English of Aquinas, lect. I.1, which no page shows?',
    extra='<p>It opens n. 3 like this:</p>\n<blockquote>About the first, one should know that every science is good, and not only good but honourable; yet one science surpasses another in this.</blockquote>\n',
    o=[('Delete it', 'It stays in the project’s history, so it can be brought back.'), ('Keep it', 'It stays in the data, unseen by readers.')], width=720,
    rec='I recommend A: you chose Foster–Humphries, and the draft covers only one lecture of 56.',
    search='One short question about an unused draft translation: delete it or keep it. A sample sentence and two options, A and B, each with a button that saves the choice. A plain decision page or two-way poll.'),
 9: dict(title='9. The headings of lect.&nbsp;I.1', question='Which headings should lect. I.1 have: those of 1 December, or those in the division of Book I you read later?',
    o=['1 December', 'The later division'], pic=300, width=720,
    rec='I recommend B: the contents and the whole division would then say the same thing.',
    search='One wording question about the headings of a lecture in a commentary reader: an earlier set or a later one. Two pictures of the contents list, A and B, each with a button that saves the choice. A plain decision page or two-way poll.'),
 10: dict(title='10. What comes out first', question='Should Aquinas’s commentary on De anima come out by itself, or wait for the Greek commentators?',
    o=[('Aquinas alone', 'All 56 lectures, in Latin and English.'), ('Aquinas with the Greeks', 'Themistius, Philoponus, Simplicius and Sophonias too. We have all four only as far as 403a2, so this comes out later.')], width=720,
    rec='I recommend A: the Greek commentators can be added as they are finished.',
    search='One short question about what to publish first in a commentary reader: one commentator alone, or several together. Two options, A and B, each with a button that saves the choice. A plain decision page or two-way poll.'),
}
for n, q in Q.items():
    out = []
    for i, o in enumerate(q['o']):
        k = 'ABC'[i]; l, t = o if isinstance(o, tuple) else (o, None)
        body = f'<p>{t}</p>' if t else f'<img src="{k.lower()}.jpg" alt="{html.escape(f"{k}: {l}")}">'
        out.append(f'<section class="o"><div class="h"><h2>{k}. {l}</h2><button type="button" id="c{k}" data-k="{k}" data-l="{html.escape(l)}" aria-pressed="false">Choose {k}</button></div>{body}</section>')
    page = T
    page = page.replace('<title>{{title}}', '<title>' + q['title'].replace('&nbsp;', ' '))
    for a, b in dict(title=q['title'], search=q['search'], question=q['question'], extra=q.get('extra', ''), options='\n'.join(out), rec=q['rec'], num=str(n), n=str(len(out)), pic=str(q.get('pic', 390)), width=str(q['width'])).items(): page = page.replace('{{' + a + '}}', b)
    assert '{{' not in page
    open(f'{here}/{n}/index.html', 'w', encoding='utf-8').write(page)

# ---------- 6 and 7: whole screens ----------
import json
T2 = open(here + '/screens.html', encoding='utf-8').read()
FULL = {
 6: dict(title='6. Red or black', question='Should Aquinas’s headings and the Greek lemmata be red or black?', names=dict(A='Both red', B='Both black', C='Only the lemmata red'),
    screens=[('Desktop: Aquinas', 'aq', 'd'), ('Desktop: Philoponus', 'ph', 'd'), ('Phone: Aquinas', 'aq', 'p'), ('Phone: Philoponus', 'ph', 'p')], note='',
    rec='I recommend B: red would then mark only line numbers and your place in the contents.',
    search='One design question about colour in a commentary reader: headings and Greek lemmata red, black, or only the lemmata red. Whole screens for A, B and C, on a desktop and a phone, light and dark, which enlarge at a tap; buttons save the choice. A plain decision page or poll.'),
 7: dict(title='7. The lecture heading', question='Should the lecture’s heading stay as it is, or look like “BOOK I” on the site?', names=dict(A='As it is now', B='Like “BOOK I”'),
    screens=[('Desktop', '', 'd'), ('Phone', '', 'p')], note='<p>This is the simplest opening, with no headings above the text. Openings with several headings are being drawn separately.</p>\n',
    rec='I recommend B: the commentary would then open the way a book of Aristotle does.',
    search='One design question about the heading of a lecture in a commentary reader: small and red, or large black capitals. Whole screens for A and B, on a desktop and a phone, light and dark, which enlarge at a tap; buttons save the choice. A plain decision page or two-way poll.'),
}
for n, q in FULL.items():
    sc = ''
    for head, who, dev in q['screens']:
        sc += f'<h2>{head}</h2><div class="g {dev}">' + ''.join(f'<figure><figcaption>{k}. {l}</figcaption><button type="button" class="z" data-w="{who}" data-v="{dev}" data-l="{k}" aria-label="Enlarge {k}, {head}"><img src="{who}{k.lower()}-{dev}l.webp" width="{1440 if dev == "d" else 390}" height="{900 if dev == "d" else 844}" alt="{html.escape(f"{head}, {k}: {l}")}"></button></figure>' for k, l in q['names'].items()) + '</div>'
    ch = ''.join(f'<button type="button" id="c{k}" data-k="{k}" aria-pressed="false">Choose {k}</button>' for k in q['names'])
    page = T2
    for a, b in dict(title=q['title'], search=q['search'], question=q['question'], note=q['note'], screens=sc, rec=q['rec'], choices=ch, names=json.dumps(q['names'], ensure_ascii=False), num=str(n), n=str(len(q['names'])), pw=str(430 * len(q['names']))).items(): page = page.replace('{{' + a + '}}', b)
    assert '{{' not in page
    open(f'{here}/{n}/index.html', 'w', encoding='utf-8').write(page)
