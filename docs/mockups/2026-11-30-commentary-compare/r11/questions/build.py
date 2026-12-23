"""One page per question, each published as its own private artifact.  python3 build.py
Edit the questions here and the page in template.html; the pictures (a, b, c.jpg) were taken from D on 2026-12-23."""
import os, html
here = os.path.dirname(os.path.abspath(__file__)); T = open(here + '/template.html', encoding='utf-8').read()
Q = {
 3: dict(title='3. The contents list', question='In the contents, should the open lecture show all its parts, or only the way down to the part you are reading?',
    o=['All the parts', 'Only the way down'], pic=300, width=720,
    rec='I recommend A: you can see the whole lecture and go straight to any part of it.',
    search='One design question about the contents list of a commentary reader: show every part of the open lecture, or only the path to the part being read. Two pictures, A and B, each with a button that saves the choice. A plain decision page or two-way poll.'),
 6: dict(title='6. Red or black', question='Should Aquinas’s headings and the Greek lemmata be red or black?',
    o=['Both red', 'Both black', 'Only the lemmata red'], pic=390, width=1180,
    rec='I recommend B: in the reader you kept red for the chapter numerals and the column label.',
    search='One design question about colour in a commentary reader: headings and Greek lemmata red, black, or only the lemmata red. Three pictures, A, B and C, each with a button that saves the choice. A plain decision page or poll.'),
 7: dict(title='7. The lecture heading', question='Should the lecture’s heading stay as it is, or look like “BOOK I” on the site?',
    o=['As it is now', 'Like “BOOK I”'], pic=390, width=860,
    rec='I recommend B: the commentary would then open the way a book of Aristotle does.',
    search='One design question about the heading of a lecture in a commentary reader: small and red, or large black capitals. Two pictures, A and B, each with a button that saves the choice. A plain decision page or two-way poll.'),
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
