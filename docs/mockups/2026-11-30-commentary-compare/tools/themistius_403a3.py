"""Themistius on De anima 403a3–403b19 (CAG V.3 5,31–8,37), the rest of his paraphrase of I.1. Usage: AQ_SITE=<folder with the site data> python3 -I themistius_403a3.py
Writes ../data/themistius-403a3-403b19.json, in the form of note them-1 in ../data/commentary.json. The Greek comes from sources/greek-commentaries/2001.040.jsonl,
never typed here; the English below is a draft that nobody has read against the Greek. The script stops if a word of the Greek is lost, repeated, or changed,
if a quotation is not where it is said to be, or if a range runs outside the chapter."""
import json, os, re, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(HERE + '/../../../..')
def need(ok, msg):
    if not ok: sys.exit('STOP: ' + msg)
rows = []
for s in open(ROOT + '/sources/greek-commentaries/2001.040.jsonl', encoding='utf-8'):
    x = json.loads(s); m = re.match(r'5,3/(\d+)$', x['c'])
    if m and str(x['n']).isdigit() and (5, 31) <= (int(m[1]), int(x['n'])) <= (8, 37): rows.append((int(m[1]), int(x['n']), x['t'].strip(), bool(x.get('i'))))
need(rows[0][2].startswith('Οὐδενὸς οὖν ἧττον') and rows[-1][2] == 'σώματος.', 'the passage does not begin or end where it should')
TEXT, AT = '', []   # his words joined over the line ends; AT: where each line of Heinze begins in them
for p, n, t, i in rows:
    AT.append((len(TEXT), p, n, i)); TEXT += t[:-1] if t.endswith('-') else t + ' '
TEXT = unicodedata.normalize('NFC', TEXT).strip()
def line(o): q = [a for a in AT if a[0] <= o][-1]; return q[1], q[2]

# from, to, the part's first words, the draft; `own`: a part, or most of it, that answers to no words of Aristotle's
PARTS = [
 ('403a3', '403a5', 'Οὐδενὸς οὖν ἧττον', "No less necessary than anything mentioned, for finding the soul’s substance, is to distinguish all its works and all its affections, so that we may know whether all of them are common to it and the body, and all belong to the animal, which is put together from soul and body, or whether some are common and others belong to the soul alone by itself."),
 ('403a5', '403a8', 'τοῦτο γὰρ προλαβεῖν', "For it is necessary to grasp this beforehand, but it is not easy. Many say that being angry, being confident, desiring, and perceiving in general belong to the soul, but most of the affections of the animal appear to be common to the soul and the body; thinking most of all seems proper to the soul."),
 ('403a8', '403a10', 'εἰ δ’ ἔστι καὶ τοῦτο φαντασία', "But if this too is a kind of imagination, or does not come about without imagination, it would not be possible for this either to be without a body; for imagination comes from perception and through perception."),
 ('403a10', '403a12', 'ὅθεν εὐθὺς ἐν ἀρχῇ', "So we must settle right at the start that if any of the soul’s works and affections is proper to the soul, it would be possible for the soul even to be separated from the body. But if nothing is proper to it, or belongs to the soul alone, and it performs all its activities with a body, whether this visible one or some other that is less apparent, but in any case with a body, then it could not be preserved apart from a body either, since nature has brought forth nothing wholly idle, but to everything that is, some work too has been assigned."),
 ('403a10', '403a12', 'Ὁ δὲ ἐνιστάμενος', "The man who objects to this argument, on the ground that its reasoning is not sound, has badly misheard its force. One ought, he says, to add the opposite of the consequent and so do away with the antecedent, whereas Aristotle adds the opposite of the antecedent and tries to do away with the consequent. But this man, who charges Aristotle with ignorance of things so ready to hand in dialectic, seems himself not to know that “it would be possible for it even to be separated” did not state a necessary consequence, where doing away with the consequent does away with the antecedent as well, but a possible one, where the result is the other way round: doing away with the antecedent does away with the consequent as well. For if Dion is going to sail, it is possible that he will also have a good voyage; and if Dion is not going to sail, it is not possible that he will have a good voyage either. But it does not hold that, if it is not possible for him to have a good voyage, it is not possible for him to sail either. It is the same with walking, with acting, and with everything where the consequence was possible and not necessary. So too, if what is coming towards us from far off is an animal, it is possible that it is a horse, and if it is not an animal, it is not a horse either; but it does not hold that, if it is not a horse, it is not an animal either. For, put simply, what follows as a possibility becomes like a part of the antecedent, since it sometimes belongs to it and sometimes does not; and in these cases doing away with the whole does away with the part as well.", 'own'),
 ('403a10', '403a12', 'οὐκ ἀδιάβλητον οὖν', "This conditional too, then, is not beyond attack: “if there is some work proper to the soul, it would be possible for it to be separated”; for it does not hold of necessity. What if the soul has a work of its own and yet is not separated, like an eye or a hand? But where the antecedent is done away with and does away with the consequent as well, the consequence is necessary: “but if there is none, it would not be separable”; for this consequence is confirmed by an evident axiom, that nothing has been made idle by nature.", 'own'),
 ('403a12', '403a16', 'Πῶς οὖν λέγομεν', "How, then, do we say that the soul loves and hates and is angry? And how do we say that the straight line touches the sphere at a point? Not because the straight line does so by itself (for by itself it is nothing), but because the straight ruler does; and not because it touches the sphere by itself, but because it touches the bronze one. For the straightness and the shape are both inseparable from the wooden ruler and the bronze sphere, and the contact at a point, or rather contact at all, is of the compound with the compound."),
 ('403a16', '403a19', 'οὕτω δὲ καὶ τὰ τῆς ψυχῆς', "In the same way all the affections of the soul too seem to be shared with the body: being in a rage, growing gentle, being afraid, being confident, and rejoicing, and likewise loving and hating. For the soul can do none of these without drawing the body along with it, and in the body it visibly lodges its own activities: people blush, turn pale, and tremble, and this is not hidden from the poets either: “his eyes were like blazing fire”, and “paleness seized his cheeks”, and “a chattering of teeth came through his mouth”."),
 ('403a19', '403a24', 'μηνύει δὲ μάλιστα', "The clearest sign that these affections are common to the soul and the body is this: sometimes, when a strong cause, enough to call forth anger or produce fear, falls upon animals, they are not provoked or afraid at all, while at times, when the causes are small and faint, they are moved greatly, whenever the animal is in want of food or is troubled by certain humours. This becomes most evident in the melancholic, who often, when nothing fearful happens, come to be in the affections of those who are afraid, because of the blend of their body, and fear what is not to be feared."),
 ('403a21', '403a24', 'καὶ ἔοικεν ἅπαντα', "And all such affections seem to follow the blends of the body, and to be heightened and relaxed as the blend is of this sort or that. The body does not serve these affections as an instrument, as the sense organs serve the power of perception; the body is more closely akin to the affections than the organs of perception are to perception. For these, when they are put into an unnatural condition, only get in the way of the activities of perception; but a bad blend of the body does not hinder the affections, but rouses and heightens them instead, since they are more closely attached to its nature.", 'own'),
 ('403a24', '403a27', 'εἰ δὲ ταῦτα τοῦτον', "If this is how things stand, it is clear that these affections of the soul, and all others of the kind, are accounts in matter, that is, accounts that have their being in matter. So those who define each of them will not leave out the underlying matter, like the man who gives anger as a boiling of the blood around the heart through a desire to give pain in return."),
 ('403a27', '403a28', 'καὶ διὰ ταῦτα οὖν', "And for these reasons, then, it belongs to the student of nature to study this sort of soul, as much of it as draws matter along with it into its works or its affections."),
 ('403a29', '403b3', 'διαφερόντως δ’ ἂν', "The student of nature and the dialectician would define each of them differently: the one as a desire to give pain in return, the other as a boiling of the blood around the heart, the dialectician giving the form, the student of nature the matter. For the account of anger is a desire to give pain in return, but this form must come to be in matter of a certain kind."),
 ('403b3', '403b6', 'ὥσπερ οἰκίας', "So with a house: one man gives the form and the account of the form, that it is a covering that prevents destruction by winds, rain, and heat; another gives the matter, that it is stones, bricks, and timbers; and another takes both together, that it is a covering of such a kind made from matter of such a kind."),
 ('403b7', '403b9', 'τίς οὖν ὁ φυσικὸς', "Which of these, then, is the student of nature? Is it the one concerned with the account alone, who does not know the matter, or the one who has thought about the matter alone and forgets the account? Or is it rather the one who draws on both?"),
 ('403b9', '403b12', 'ἐκείνων δὴ τίς', "And who is each of those two? The one who defines by itself the form that is not of a nature to be by itself is a dialectician, and so he often finds himself talking emptily. The one who is occupied rather with the matter, and with the affections that are inseparable from matter, is none other than the student of nature; for the student of nature is concerned with everything that is a work or an affection of matter. He will take in the form too, then, but he will never remove it from the matter, nor will he allow this even if the account should be able to do it. For he always needs the matter, and will not, as the mathematician does, give leave to the account that defines the straight line without its matter; for the straight line has no need of the underlying matter as well."),
 ('403b11', '403b14', 'καθόλου γὰρ ἄνωθεν', "For we must recall, in general and from further back, that some of what belongs to a natural body is natural affections and works, while some is added to it from outside. Natural are warmth and cold, dryness and moisture, nourishment, growth, and decay. Added from outside is all that the arts contribute to it, either by putting the matter in order or by correcting what is wanting and deficient in it: the arts of the smith and the carpenter put the matter in order, while medicine and farming help its deficiencies."),
 ('403b14', '403b15', 'ἔστι μέντοι γε', "There is, however, another form too, inseparable from the natural body but not belonging to it as a natural body, whether one wants to call it an affection or an accident: for example the straight, the bent, the triangle, the concave, the convex, and everything else that mathematics studies. Mathematics takes away all the natural affections, examines only the body’s limits and extensions, and nowhere takes the matter or the natural qualities into its accounts."),
 ('403b9', '403b16', 'Πάλιν οὖν ἄνωθεν', "We must take it up again from the start, then: there are many ways of studying form, and form is either natural, mathematical, or a form of art. The natural is studied both by the student of nature and by the dialectician, but by the dialectician without the matter, and by the student of nature always with the matter. The rest are studied by the men of science and the craftsmen, the first only studying them, the others also producing them in matter; hence the first study them without the matter, the others with matter. Higher than all of these is the one concerned with the forms that truly are, those altogether separate from matter both in account and in real existence, as the first philosopher is."),
 ('403b16', '403b16', 'ταῦτα μὲν οὖν ἔξωθεν', "Let these distinctions be made, then, from outside, though they are not very foreign to the present treatise; but we must go back to where the argument was."),
 ('403b17', '403b19', 'ἐλέγομεν δὲ ὅτι', "We were saying that the affections of the soul are inseparable from the natural matter of animals, and that one cannot remove rage and fear from the underlying matter in the account, as one can a line and a plane; these definitions must be interwoven with the affections of the body."),
]
# part, reference, his words, the draft's words, where the words stand, and where he differs
QUOTES = [
 (5, 'De an. 403a11', '‘ἐνδέχοιτ’ ἂν αὐτὴν καὶ χωρίζεσθαι’', '“it would be possible for it even to be separated”', [('403a11', 'ἐνδέχοιτ’ ἂν αὐτὴν χωρίζεσθαι')], [('αὐτὴν καὶ χωρίζεσθαι', 'αὐτὴν χωρίζεσθαι')]),
 (6, 'De an. 403a10', '‘εἰ μὲν ἔστι τι ἴδιον ἔργον τῆς ψυχῆς, ἐνδέχοιτο ἂν αὐτὴν χωρίζεσθαι’', '“if there is some work proper to the soul, it would be possible for it to be separated”', [('403a10', 'εἰ μὲν οὖν ἔστι τι τῶν τῆς ψυχῆς ἔργων ἢ'), ('403a11', 'παθημάτων ἴδιον, ἐνδέχοιτ’ ἂν αὐτὴν χωρίζεσθαι')], [('ἔστι τι ἴδιον ἔργον τῆς ψυχῆς', 'οὖν ἔστι τι τῶν τῆς ψυχῆς ἔργων ἢ παθημάτων ἴδιον')]),
 (6, 'De an. 403a11', '‘εἰ δὲ μηδέν, οὐκ ἂν εἴη χωριστή’', '“but if there is none, it would not be separable”', [('403a11', 'εἰ δὲ μηθέν'), ('403a12', 'οὐκ ἂν εἴη χωριστή')], [('μηδέν', 'μηθέν ἐστιν ἴδιον αὐτῆς')]),
 (8, 'Homer, Il. 1.104', '‘ὄσσε δέ οἱ πυρὶ λαμπετόωντι ἐΐκτην’', '“his eyes were like blazing fire”', None, []),
 (8, 'Homer, Il. 3.35', '‘ὦχρος τέ μιν εἷλε παρειάς’', '“paleness seized his cheeks”', None, []),
 (8, 'Homer, Il. 10.375', '‘ἄραβος δὲ διὰ στόμα γένετ’ ὀδόντων’', '“a chattering of teeth came through his mouth”', None, [('γένετ’', 'γίγνετ’')]),
]
# the lines of Homer, from Perseus's Iliad (canonical-greekLit, tlg0012.tlg001.perseus-grc2), read 2026-12-22
HOMER = {'Homer, Il. 1.104': 'πίμπλαντ’, ὄσσε δέ οἱ πυρὶ λαμπετόωντι ἐΐκτην·', 'Homer, Il. 3.35': 'ἂψ δ’ ἀνεχώρησεν, ὦχρός τέ μιν εἷλε παρειάς,', 'Homer, Il. 10.375': 'βαμβαίνων· ἄραβος δὲ διὰ στόμα γίγνετ’ ὀδόντων·'}
DOUBTS = [
 "6,11 ἀγωγήν: “its reasoning”, that is, the form of the inference; the word is a term of logic here.",
 "6,16–20 ἦν … ἀκολουθίας: turned as “did not state a necessary consequence”. “Consequence” is the relation (ἀκολουθία), “consequent” the second member (τὸ ἑπόμενον, τοῦ λήγοντος).",
 "6,22 πρᾶξαι: “acting”; it could also be “faring”, well or ill, which would suit “having a good voyage”.",
 "6,28 οὐκ ἀδιάβλητον: “not beyond attack”. He seems to grant that the first conditional fails as a necessary one, while the second holds; the turn of thought wants a reader’s eye.",
 "7,4–5 εἰς ὃ … ἀποστηρίζεται: “in the body it visibly lodges its own activities”. The verb is used by doctors of a disease that settles in a part.",
 "7,15, 7,16, 7,21 κρᾶσις: “blend” throughout; “temperament” is the usual term in histories of medicine.",
 "7,22–23 ἅτε τῆς τούτου φύσεως προσεχέστερον ἐξημμένα: “more closely attached to its nature”; “its” is the body’s.",
 "7,29–31: “the one … the other” are the dialectician and then the student of nature, against the order in which he names them, as in Aristotle; he says so himself in the next words.",
 "8,8 οὐδ’ εἴπερ ὁ λόγος δύναιτο συγχωρήσει: “nor will he allow this even if the account should be able to do it”; it could also be “nor, even if the account could, will he give way”.",
 "8,8 δεῖται: “he always needs”, the student of nature; the form could be the subject.",
 "8,11 ἄνωθεν and 8,24 ἄνωθεν: “from further back” and “from the start”.",
 "8,26 ὁ μὲν … ὁ δὲ: named in the draft (the dialectician without the matter, the student of nature with it), since the sense settles it and “the one … the other” would mislead.",
 "8,28 ἐν τῇ ὕλη: so in our file, without the iota that the dative wants (ὕλῃ); left as it stands. To be looked up in Heinze.",
 "8,31 ὑποστάσει: “real existence”, to match “without real existence” in the part on 402b7–8.",
]
SITE = os.environ.get('AQ_SITE'); need(SITE, 'set AQ_SITE'); DA = {}
for s in json.load(open(SITE + '/DA-book-01.json', encoding='utf-8'))['segments']:
    for g in s['greek']: DA.setdefault(f"{s['column']}{g['n']}", unicodedata.normalize('NFC', g['text']).replace("'", '’'))
key = lambda k: (k[:4], int(k[4:]))
parts, cut = [], []
for frm, to, first, en, *own in PARTS:
    need(TEXT.count(first) == 1, f'«{first}» stands {TEXT.count(first)} times'); cut.append(TEXT.index(first))
    need(key('403a3') <= key(frm) <= key(to) <= key('403b19') and frm in DA and to in DA, f'{frm}–{to} is not in the chapter')
need(cut[0] == 0 and cut == sorted(set(cut)), 'the parts are out of order')
for i, (frm, to, first, en, *own) in enumerate(PARTS):
    end = cut[i + 1] if i + 1 < len(cut) else len(TEXT); gr = TEXT[cut[i]:end].strip(); need(gr[-1] in '.·;' or gr.endswith('’.'), f'part {i + 1} ends inside a sentence')
    (p, n), (q, m) = line(cut[i]), line(cut[i] + len(gr) - 1)
    parts.append({'from': frm, 'to': to, 'cite': f'In De an. {p},{n}–{m}' if p == q else f'In De an. {p},{n}–{q},{m}', 'orig': gr, 'en': en, **({'own': True} if own else {})})
need(' '.join(p['orig'] for p in parts) == TEXT, 'the parts do not make up his text')
need({o for o, *_, i in AT if i} <= set(cut), 'a paragraph of Heinze’s begins inside a part')
for k, ref, gr, en, where, variants in QUOTES:
    p = parts[k - 1]; need(p['orig'].count(gr) == 1 and p['en'].count(en) == 1, f'{ref}: «{gr}» or its English is not in part {k}')
    q = {'ref': ref, 'orig': gr, 'en': en}
    for loc, words in where or []: need(words in DA[loc], f'{ref}: «{words}» is not in {loc}')
    if where: q['aristotle'] = [{'loc': a, 'gr': b} for a, b in where]
    if variants: q['variants'] = [{'his': a, 'text': b} for a, b in variants]
    p.setdefault('quotes', []).append(q)
note = {'id': 'them-2', 'by': 'themistius', 'from': '403a3', 'to': '403b19', 'lemma': None, 'cite': 'In De an. 5,31–8,37', 'status': 'full', 'orig': parts[0]['orig'], 'en': parts[0]['en'],
        'parts': [{k: v for k, v in p.items() if i or k not in ('orig', 'en')} for i, p in enumerate(parts)]}
out = {'_about': 'Themistius on De anima 403a3–403b19, the rest of his paraphrase of I.1, in the form of note them-1 in commentary.json (part 1 reads the note’s own orig and en). Greek: Heinze, CAG V.3 (1899), from sources/greek-commentaries/2001.040.jsonl. Made by tools/themistius_403a3.py. `own`: a part that is mostly his own and answers to no words of Aristotle’s; it is given the lines it is about.',
       'draft': 'DRAFT, CHECKED BY NOBODY. AI translation from the Greek, 2026-12-22, made without a published translation. John’s rule: a model of another family must read every draft against the Greek before it is shown. That has not been done.',
       'checked': False, 'note': note,
       'others': {r: {'work': 'Iliad', 'ed': 'Monro and Allen (Oxford 1908–1920), from Perseus', 'cited': [r.split()[-1]], 'lines': [{'loc': r.split()[-1], 'gr': t}]} for r, t in HOMER.items()}, 'doubts': DOUBTS}
path = os.path.normpath(HERE + '/../data/themistius-403a3-403b19.json')
with open(path, 'w', encoding='utf-8') as f: f.write(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
print(f'{len(parts)} parts, {len(TEXT.split())} words of Greek, {sum(len(p["en"].split()) for p in parts)} of English, {len(QUOTES)} quotations')
for p in parts: print(p['from'], p['to'], p['cite'], '|', p['orig'][:28], '…', p['orig'][-26:])
