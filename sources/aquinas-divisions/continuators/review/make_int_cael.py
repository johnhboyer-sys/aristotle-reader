"""Writes review/Int.json and review/Cael.json: the verdicts of a reading of every paragraph; parts not named here were read and judged ok."""
import json
from pathlib import Path
H = Path(__file__).resolve().parent

INT = {
 'C:5.2.a2.2.1.2.1': dict(verdict='change', new='Division not always true without opposition: "Homer is a poet" does not give "Homer is"',
    key_la='ex hoc coniuncto, est poeta, de Homero enunciato, altera pars, ergo Homerus est, non sequitur', k='2.7.6',
    why='"What was said" cannot be understood in a list, and the rest only repeats the parent; the instance is what this stretch adds.'),
 'C:6.2.1.2.2.1.2': dict(verdict='change', new='Reply to a tacit defense: "necessary not to be" and "not necessary to be" not contradictories',
    key_la='non enim est negatio eius quod est, necesse non esse (quae erat in tertio ordine), illa quae dicit, non necesse est esse', k='2.10.7',
    why='American spelling: "defense".'),
 'C:6.2.2.1.2.1.2.2.1.a1': dict(verdict='doubtful',
    why='The two ways are of the possible ("possibile enim non uno modo dicitur, sed duobus"), not of equivocal power, under which they are listed: only this first way is of equivocal power, the second is of physical. The list wants a parent of its own, "Division of the possible, by which equivocal power is made known", which the notes have as a pointer (2.12.2).'),
 'C:6.2.2.1.2.1.2.2.1.a2': dict(verdict='doubtful',
    why='Hangs under "Nature of equivocal power", but it is the way of physical power, so called univocally ("sub secundo autem potentias univoce, activas scilicet et passivas"). Read under this parent it says the opposite of the text. See the first way.'),
 'C:6.2.2.1.2.1.2.2.2.1': dict(verdict='change', new='Difference: physical power in mobile things only, equivocal power in immobile things too',
    key_la='potentia haec ultimo dicta physica, est in solis illis rebus, quae sunt mobiles; illa autem est et in rebus mobilibus et immobilibus', k='2.12.3',
    why='"The one ... the other", read after the parent ("equivocal power with physical power"), gives mobile things only to the equivocal: the reverse of the text.'),
}
LIST = 'He counts the two ("praemittit duo: primo, quod ... Secundo, quod"), and names no other division. By rule 4 they would be listed, as the two suppositions of 4.ch2.5 are, not made parts; but "duo" has no noun, so the word for them would be ours.'
CAEL = {
 'P:1.2.2.1.2': dict(verdict='change', new='Each member of the division excluded: the elements as generable, not eternal',
    key_la='non stat dissolutio ad aliquod divisibile vel indivisibile aeternum existens, relinquitur ipsa esse generabilia et corruptibilia', k='3.ch6.5',
    why='"What follows for the elements" does not say what follows. The parallel part, 1.2.2.2.1.2, does.'),
 'P:2.2.2.1.2.2.1.1': dict(verdict='change', new="Heaviness in Democritus's and Leucippus's opinion: from indivisible solids",
    key_la='hujusmodi solida venientia in compositione aliorum induxerunt esse causam gravitatis', k='4.ch2.13',
    why='"Their" has no noun in the heading.'),
 'P:2.2.2.1.2.2.1.2': dict(verdict='change', new="Lightness in Democritus's and Leucippus's opinion: from void enclosed in bodies",
    key_la='plenum dixerunt esse causam gravitatis, vacuum autem levitatis', k='4.ch2.14',
    why='"Their" has no noun in the heading.'),
 'P:2.2.2.1.2.3': dict(verdict='change', new='The opinion from size and matter on the heavy and the light, and its refutation',
    key_la='reprobat tertiam opinionem, quae per alia quaedam dedit causam gravis et levis, puta magnitudinem et parvitatem, et materiam unam aut contrarias', k='4.ch2.21',
    why='The part is mostly refutation, which the heading leaves out; its two siblings both have "and its refutation".'),
 'P:2.2.2.2.2.2.2.2.2.1.3.1.2.1': dict(verdict='change', new='Air and water as heavy in their own regions, light only in bodies beneath them',
    key_la='habent gravitatem in regione propria, levitatem autem non habent nisi in illis quibus superferuntur: sicut aqua in terra, et aer in terra, et aqua', k='4.ch6.18',
    why='"Its" and "it" have no noun in the heading.'),
 'P:2.2.2.2.2.2.2.2.2.1.3.1.2.2': dict(verdict='change', new='Sign of the heaviness of air and water, with a corollary about fire',
    key_la='signum hujusmodi quod inter media elementa in locis propriis secundum aliquid gravitatem habent', k='4.ch6.19',
    why='"Manifestation of this heaviness" reports the act and points outside the heading.'),
 'P:2.2.2.2.2.2.2.2.2.2.2.2.2.1.1.1': dict(verdict='doubtful', new='First premise', why=LIST),
 'P:2.2.2.2.2.2.2.2.2.2.2.2.2.1.1.2': dict(verdict='doubtful', new='Second premise', why=LIST),
}
for w, V in (('Int', INT), ('Cael', CAEL)):
    ids = [n['id'] for n in json.load(open(H.parent / f'drafts/{w}/{w}.json', encoding='utf-8'))]
    assert set(V) <= set(ids), set(V) - set(ids)
    json.dump([dict(id=i, **V.get(i, dict(verdict='ok'))) for i in ids], open(H / f'{w}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
