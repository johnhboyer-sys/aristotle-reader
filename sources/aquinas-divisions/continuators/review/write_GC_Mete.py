"""Serialises the second reader's verdicts on GC and Mete (every part was read against the Latin; those not listed here were judged ok)."""
import json
R = {'GC': {}, 'Mete': {}}
def c(w, id, new, k, key, why, v='change'):
    d = {'id': id, 'verdict': v}
    if new: d['new'] = new
    if key: d['key_la'] = key; d['k'] = k
    d['why'] = why
    assert id not in R[w]; R[w][id] = d
def d(w, id, why, new=None, k=None, key=None): c(w, id, new, k, key, why, 'doubtful')

c('GC','A:1.1','The matter to be treated before the elements, and the need to treat it','1.18.1','oportet prius determinare de quibusdam antecedentibus ad illa',
  'The heading says only what its first child says again ("What comes before the treatment of matter and the elements"); the part holds the intention and its necessity.')
c('GC','A:1.2.2.1.1.3','The true opinion on whether agent and patient are like or unlike','1.19.5','necesse est quod agens et patiens in genere sint idem et similia, et diversa specie et contraria',
  'Its first child repeats it word for word; the part also holds the return to the ancients. The new heading is parallel to its sibling "Others’ opinions on whether agent and patient are like or unlike".')
d('GC','A:1.2.2.1.1.3.1.1','He counts the proofs ("dupliciter probat. Primo ... Secundo"), so by rule 4 they could be listed as "First proof", "Second proof"; kept as parts because the first is named by its means. The same choice is open at Mete A:5.1.a3.1-2.')
c('GC','A:1.2.2.1.1.3.1.2','Proof from contraries being in one genus that agent and patient agree in genus','1.19.6','contraria autem sunt in eodem genere, ut probatur in X Metaphys.; ergo activa et passiva sunt in eodem genere',
  '"Proof of the same" does not stand alone. If the pair is listed, this is "Second proof".')
c('GC','A:1.2.2.2.1.1','Others’ opinions and their comparison with one another','1.21.1','primo ponit opiniones aliorum; secundo comparat eas adinvicem',
  'Repeats its parent ("The modes of acting and being acted on, in others’ opinion"); the new heading names the two terms its children take up.')
c('GC','A:1.2.2.2.1.1.1.2.2','Leucippus’s and Democritus’s opinion: a principle according to nature, agreeing with what sense shows','1.21.3','Ambo enim posuerunt principium quod est secundum naturam',
  '"One principle" is not in the Latin and is the opinion of Parmenides and Melissus (1.21.4, "tantum unum principium"). What is one here is their account ("uno et simili sermone"); they posit many bodies (1.21.6).')
c('GC','A:1.2.2.2.1.2.1','Refutation of the opinion positing indivisible bodies','1.22.1','primo reprobat opiniones eorum quantum ad positionem atomorum',
  'As it stands it says the same as its first child ("Proof that indivisible bodies are not principles") and leaves out the second, that they are not moved in the void.')
c('GC','A:1.2.2.2.2.2.1','The conditions: a patient passible in every part, and divided from the agent','1.23.3','agens et patiens debent esse divisa et non continua',
  'Repeats its parent, "Conditions of action and passion", without naming either condition; the first is in 1.23.2 ("oportet quod sit omnino passibile, id est in omni parte").')
d('GC','A:1.2.2.2.2.2.3','Not one of the two members announced at 1.23.2: by the rule on unannounced "Deinde cum dicit" it would be a pointer. In its favor, he himself divides it in two with a lemma. Heading and place are right if it stays.')
c('GC','A:1.2.3.1','The matter to be treated: what mixture is, what is mixable, how and whether it occurs','1.24.1','videndum quomodo fiat, et si sit mixtio',
  'Leaves out "how it comes about", one of the only two questions he goes on to pursue (1.24.2).')
c('GC','A:1.2.3.2.2.2.2.3','What can in no way be mixed: things of which only one is passive','1.25.11','quando solum alterum est passivum ita quod non agat in alterum, talia nullo modo miscentur',
  '"Return to" reports the order of treatment instead of naming the matter.')
d('GC','A:2.2.2.1.1.2.2.3','Not announced: 2.7.1 gives two members, the opinion and its refutation. It would be a pointer but for the three counted arguments. Its matter (the movers) also falls outside the parent’s heading, that the elements are never transmuted.')
d('GC','A:2.2.2.1.1.2.2.4','As its sibling before it: not announced at 2.7.1, kept only for its two counted arguments, and its matter (the soul) falls outside the parent’s heading.')
c('GC','A:2.2.2.1.2.1.1.5','Objection to the true opinion: no compound, whether both elements perish or one remains','2.8.4','Si autem remaneat alterum, et alterum corrumpatur, tunc est corruptio unius et generatio alterius',
  '"Elements neither surviving nor corrupted make a compound" can be read as saying that such elements do make one. The Latin gives two cases: neither is kept, or one is and the other corrupted.')
c('GC','A:2.2.2.2.2.3.2.1.2.2','Solution: mutual necessity only where each is the whole matter of the other','2.11.5','quando termini generationis ita se habent, quod uterque sit tota materia alterius et e converso',
  '"Convertible" has no subject and cannot be understood in the list.')
c('GC','A:2.2.2.2.2.3.2.2.1.1.2','Argument: generation neither finite nor infinite in a straight line, therefore circular','2.12.6','Cum autem generatio nec habeat principium nec sit finita, necesse est quod sit sempiterna, et per consequens sit in circuitu',
  '"The whole argument gathered in order" reports what is done; name the argument.')

c('Mete','A:3.1','The matter to be treated: the halo, rainbow, rods, and mock suns, and their one cause','3.3.1','unumquodque eorum fit propter eandem causam',
  'He announces two things, what each is and by what cause; the heading had only the first.')
d('Mete','A:3.2.1.2.1','He says himself that the passage is out of place and belongs with the accidents of the rainbow (3.3.3-5), so by his division it would hang under A:3.2.1.1.2.1. It stands here only by the order of the text. Not announced; it carries the three numbered causes.')
c('Mete','A:3.2.2.2.1.1.1.2','The vapor from which sight is refracted in the halo: a thin cloud thickened by cold','3.4.2','refractio visus in apparitionibus halo fit a vapore vel aere',
  'It is sight that is refracted, not the halo.')
c('Mete','A:3.2.2.2.2.2.1.1.2.3.a1.1.a1','First reason','3.5.6','Assignat autem duas rationes, quare lumen lucernae non facit colorem puniceum in sua iride',
  'Reasons why a thing is so, not arguments; the same words at 3.2.3 ("propter duas rationes") are headed "First reason".')
c('Mete','A:3.2.2.2.2.2.1.1.2.3.a1.1.a2','Second reason','3.5.6','Secunda autem est, quia speculum in quo lumen videtur','As the first.')
d('Mete','A:4','"Fossils" for "fossibilia" will be read in the modern sense; he means whatever is dug up, unmeltable stones, sulphur, and the like. The word recurs in A:4.1, A:4.2, and A:4.2.1, so it is one choice for all four.',
  'Things generated deep in the earth by alteration: minerals dug up (fossibilia) and metals','3.9.1','quaedam dicuntur fossibilia, eo quod fodiuntur in terra')
c('Mete','A:5.1','Three points from earlier books: four primary qualities, four elements, two qualities active and two passive','4.1.3','istarum qualitatum duae sunt activae, scilicet calidum et frigidum, et duae passivae',
  '"Three things already determined" does not say what they are.')
c('Mete','A:5.2.2.1.1.1','Proof that water is primarily moist and earth primarily dry','4.7.1','Illud enim dicitur primo tale, ratione cuius alia sunt talia',
  '"First moist" reads as first in time; "primo" is defined here as that by reason of which other things are such.')
d('Mete','A:5.2.2.1.2.3','Place. At 4.8.1 the second member is "de ipsa coagulatione et liquefactione et aliis speciebus"; 4.10.1 opens "nunc determinat de aliis speciebus minus principalibus". So 4.10-13 may be the end of A:5.2.2.1.2.2.2 ("... and the other species"), not a third member beside A:5.2.2.1.2.2. Against this, 4.8.1 may mean only thickening and softening (4.9.4-5). Nothing at 4.7.2 or 4.8.1 announces a third member.')
w = 'Begins at a bare lecture opening, on a level with the pointers that follow it in the lecture. With those only in the notes, this heading seems to cover the whole lecture, which it does not. '
d('Mete','A:5.2.2.1.2.3.2.1', w+'Either widen it as proposed (then the six conditions need a part "What can be softened" to stand under), or make the pointers of 4.11 parts beside it.',
  'What can be softened, soaked, bent or straightened, and broken or shattered','4.11.1','Determinat de mollificabili magis in speciali')
d('Mete','A:5.2.2.1.2.3.2.2', w+'Either widen it as proposed, or make the pointers of 4.12 parts beside it.',
  'What can take an impression, be molded, squeezed, drawn out, hammered, split, or compressed','4.12.1','Ostendit quae sunt impressibilia et quae non')
d('Mete','A:5.2.2.1.2.3.2.3', w+'Either widen it as proposed, or make the pointers of 4.13 parts beside it.',
  'What can be burnt, give off exhalation or vapor, and be set aflame','4.13.1','Ostendit quae sint ustibilia et quae non ustibilia')

for work, r in R.items():
    ids = [n['id'] for n in json.load(open(f'drafts/{work}/{work}.json', encoding='utf-8'))]
    assert set(r) <= set(ids), set(r) - set(ids)
    json.dump([r.get(i, {'id': i, 'verdict': 'ok'}) for i in ids], open(f'review/{work}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
