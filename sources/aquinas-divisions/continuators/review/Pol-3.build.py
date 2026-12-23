"""Writes Pol-3.json from the reader's verdicts: every part of Pol-3 was read against the Latin (5.1-5.13);
R holds the ones not found right, the rest were judged ok."""
import json
from pathlib import Path
H = Path(__file__).resolve().parent
parts = json.load(open(H.parent / 'drafts/Pol-3/Pol.json', encoding='utf-8'))
C = '2.1.1.1.2'; D = '2.1.1.2.2.2.2.2'; T = '2.1.2.1.2.2.2.2.2'
def ch(new, k, key, why): return dict(verdict='change', new=new, key_la=key, k=k, why=why)
def db(why, k=None, key=None, new=None):
    r = dict(verdict='doubtful', why=why)
    if new: r['new'] = new
    if key: r.update(key_la=key, k=k)
    return r
R = {
 '2.1.1.1.1.1.1.2.1.2.a1': db("Should not be listed: the two causes are Peter's own explanation of why the virtuous do not move sedition; he does not say that Aristotle gives them, and Aristotle's text (1301a39-b1) only says that they do so least. If they go, 5.1.5 makes a note of kind exposition.", '5.1.5', 'sed non faciunt propter duas causas'),
 '2.1.1.1.1.1.1.2.1.2.a2': db("Should not be listed, for the same reason as the first cause: Peter's own explanation, not a series of Aristotle's.", '5.1.5', 'Secunda ratio est, quia ad hoc quod aliquis debeat movere seditionem'),
 C+'.1.2.1': ch('Change into oligarchy or democracy from the fame or growth of one part', '5.3.9', 'respublicae transmutantur in paucorum statum et popularem ex eo quod aliquod collegium vel aliqua pars civitatis famam vel augmentum', 'The parent is the term of the change, the polity changed into; the heading gave only the cause and left the term out.'),
 C+'.2.1.2.2.1': ch('The mode of the change from the first democracy into the new', '5.4.13', 'ex populari statu primo in quo principantur antiqui liberi, transmutatio fit in popularem statum novum', '"Newest" is not in the Latin, which has "novum" set against "primo".'),
 C+'.2.2.1.1.2.1': db('He counts these ("duo sunt modi", "primo primum. Secundo secundum"), so by the rule they would be listed as First mode and Second mode, with the seven modes beneath the second. In 5.6.6 two counted modes with parts beneath them are listed. The headings are right if they stay parts.', '5.5.2', 'et primo primum. Secundo secundum'),
 C+'.2.2.1.1.2.2': db('The same choice as for the first of the two counted modes: listed, or a part named by its matter.', '5.5.3', 'prosequitur alium modum qui est propter solutionem divitum inter se'),
 C+'.2.2.1.1.2.2.a5.2': ch('When oligarchy is most changed: in war and in peace', '5.5.11', 'transmutatur paucorum status tempore belli et tempore pacis', 'As it stood it named no matter and could not be told from "When oligarchy is most corrupted" under the fourth mode.'),
 C+'.2.3.1.1.2.a1.1.2.1': db('Not announced: it is an only child, made to hold the two counted reasons. The rule is that no part is added that he does not announce; but if the reasons hang directly from the part above, they will read as reasons for the bad mixture, which they are not.', '5.6.7', 'respublica communi nomine nominata securior est quam status paucorum, et quam status optimatum. Et assignat duplicem rationem'),
 '2.1.1.2.2.1': ch('The source of the precepts: the contraries of the causes of corruption', '5.7.2', 'Si ergo habemus quae sunt principia transmutationis et corruptionis rerumpublicarum habemus quae sunt principia salvationis, quoniam contraria', '"Preservation from the contraries of corruption" can be read as being kept safe from those contraries; the point is that the precepts are taken from the contraries of what corrupts.'),
 '2.1.1.2.2.2.1.3.2': ch('Popular institutions to be introduced where many are alike', '5.7.6', 'si plures sint similes et aequales in republica, plura sunt introducenda, quae in statu populari statuta sunt et ordinata', '"The precept concluded:" reports what was done to the matter, the form the owner rejects; the matter stands without it.'),
 D+'.3.1.1.1': ch('General precept for all polities, on gain from office', '5.7.15', 'In prima ponit elementum generale quantum ad omnes respublicas', 'The heading gave the whole content of its first child, the precept itself; the parent now names the subject and the child the precept.'),
 D+'.3.1.1.1.1': ch('No office to be a source of gain', '5.7.15', 'documentum maximum in omni republica ad salvandum ipsam est ordinare et videre, ne principatus sit lucrativus', '"Neither sold nor gainful" joins into one precept two alternative expositions that Peter offers ("potest exponi dupliciter"); the text says only that office is not to be gainful.'),
 D+'.3.1.2.2.a2.1': ch('Whether virtue is needed besides power and love of the polity', '5.7.26', 'siquis diligat rempublicam et potentiam habeat, ad quid necessaria est virtus? Non enim videtur quod sit necessaria', '"Why virtue is needed" states the solution; this part is the doubt, which argues that it does not seem needed.'),
 D+'.4.1': ch('Making those who want the polity preserved stronger than those who do not', '5.7.29', 'ut pars illa quae diligit et vult salvationem reipublicae sit valentior et potentior quam alia quae non vult nec diligit', 'As it stood it reads as if the part willed that the polity be stronger than the rest.'),
 T+'.1.3': db('Answers to no announced member: 5.11.4 divides into two, and this follows the second. Under the brief it is a pointer for the notes, under the part on comparison with other polities, whether or not he goes on to divide it; its two children and three listed aims would go with it. It covers all the modes of intensifying, so it hangs in the right place if it is kept.', '5.11.19', 'reducit istos modos omnes ad tres'),
 T+'.1.3.2': ch('Recapitulation of the three aims of the tyrant', '5.11.20', 'recolligit modos istos. Et dicit quod isti sunt tres modi ad quos reducuntur omnia quae placent, et volunt tyranni', 'The heading said the same as its parent, the reduction of all the modes to three aims; this part gathers up the three.'),
 T+'.2.2.1.1.4': ch('Conduct as to removing others from power: by degrees', '5.12.16', 'si oporteat aliquem dimittere a potentatu, gradatim debet deponi', "\"Removal from power\" could be read as the tyrant's own removal."),
 T+'.2.2.1.1.5': db('Answers to no announced member: 5.12.2 announces four and names them. Under the brief it is a pointer for the notes, under the part on removal from power, whether or not he goes on to divide it; its two children and the two listed injuries would go with it.', '5.12.17', 'ostendit quid maxime observandum quantum ad iniurias'),
}
R = {'P3:' + k: v for k, v in R.items()}
ids = {n['id'] for n in parts}
assert not set(R) - ids, set(R) - ids
out = [dict(id=n['id'], **R.get(n['id'], {'verdict': 'ok'})) for n in parts]
json.dump(out, open(H / 'Pol-3.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
en = {n['id']: n['en'] for n in parts}
for k, v in R.items(): print(v['verdict'], k, '|', en[k], '=>', v.get('new', ''))
print('unsure "-":', [n['id'] for n in parts if n.get('unsure') == '-'])
