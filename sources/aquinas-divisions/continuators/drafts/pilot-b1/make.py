"""python3 -I make.py : writes the pilot-b1 drafts and notes. Rows: id | heading | la | said | first | ibi | flags/unsure."""
import json
from pathlib import Path
H = Path(__file__).resolve().parent
B, A = 'broad', 'arg'

INT = [
('1','Whether the parts of a conjoined predicate may be inferred separately','tractat secundam dubitationem','2.7.1','2.7.1','verum autem aliquando est dicere',B),
('1.1','The question: separate inference as sometimes allowed, sometimes not','primo, movet ipsam quaestionem','2.7.1','2.7.1','verum autem aliquando est dicere'),
('1.2','Solution to the question of separate inference','secundo, solvit eam','2.7.1','2.7.2','sed quando in adiecto'),
('1.2.1','When the parts may not be inferred separately','primo, respondet parti negativae quaestionis, quando scilicet non licet','2.7.2','2.7.2','sed quando in adiecto'),
('1.2.1.1','Predicates conjoined of opposites: parts never inferred separately','primo, ostendit quod numquam ex praedicato coniuncto ex oppositis possunt inferri eius partes divisim','2.7.2','2.7.2','sed quando in adiecto'),
('1.2.1.2','Predicates conjoined of non-opposites: parts not always inferred separately','secundo, quod nec hoc licet universaliter in praedicato coniuncto ex non oppositis','2.7.2','2.7.6','vel etiam quando'),
('1.2.1.2.1','The rule corrected by "always" and "not always": Homer is a poet','Et primo, hoc proponit quasi emendans quod immediate dixerat','2.7.6','2.7.6','vel etiam quando est'),
('1.2.1.2.2','Proof from "is" as predicated of Homer accidentally','probat hoc, quod modo dictum est, ex eo quod altera pars istius compositi','2.7.7','2.7.7','secundum accidens',0,'He says "Et primo, hoc proponit" and then only "Deinde cum dicit ... probat hoc", without "secundo"; taken as the second member.'),
('1.2.2','When the parts may be inferred separately','secundo, ibi: quare in quantiscumque et cetera, respondet parti affirmativae, quando scilicet licet','2.7.2','2.7.8','quare in quantiscumque'),
('1.2.2.a1','First condition','quod nulla inter partes coniuncti oppositio sit','2.7.8','2.7.8','neque contrarietas aliqua',A,'He counts "duas conditiones" but does not number them here; 2.7.9 has "secundae conditionis".'),
('1.2.2.a2','Second condition','quod secundum se praedicentur','2.7.8','2.7.8','et secundum se, et non secundum accidens',A),
('1.3','Refutation of the error that what is not, is, because opinable','tertio, ex hoc excludit quemdam errorem','2.7.1','2.7.17','quod autem non est'),
('2','Consequences of modal enunciations','hic determinare intendit de consequentiis earum','2.10.1','2.10.1',None,B),
('2.1','The truth about the consequences of modal enunciations','primo, tradit veritatem','2.10.1','2.10.2',None),
('2.1.1',"The consequences of modals in the ancients' opinion",'primo, ponit consequentias earum secundum opinionem aliorum','2.10.1','2.10.2',None,0,'The lemma, "consequentiae vero fiunt secundum infrascriptum ordinem", stands in 2.10.3, after an introductory count of the modals.'),
('2.1.1.a1','First order','Et hic est primus ordo modalium consequentium se','2.10.3','2.10.3','consequentiae vero fiunt secundum infrascriptum ordinem',A,'The four orders are the ancients\' as Aristotle reports them ("Formaverunt enim quatuor ordines modalium"); listed as a counted series.'),
('2.1.1.a2','Second order','In secundo autem dixerunt','2.10.3','2.10.3',None,A),
('2.1.1.a3','Third order','In tertio vero ordine dixerunt','2.10.3','2.10.3',None,A),
('2.1.1.a4','Fourth order','In quarto demum ordine dixerunt','2.10.3','2.10.3',None,A),
('2.1.2',"The true consequences, from examination of the ancients' opinion",'secundo, examinando et corrigendo dictam opinionem, determinat veritatem','2.10.1','2.10.5','ergo impossibile'),
('2.1.2.1','Consequences of enunciations of the impossible','primo examinat consequentias earum de impossibili','2.10.5','2.10.5','ergo impossibile et non impossibile'),
('2.1.2.2','Consequences of enunciations of the necessary','secundo, illarum de necessario','2.10.5','2.10.6','necessarium autem'),
('2.1.2.2.1',"Examination of the ancients' sayings on the necessary",'primo examinat dicta antiquorum','2.10.6','2.10.6','necessarium autem'),
('2.1.2.2.1.1','What the ancients said well and ill on the necessary','Primo, declarat quid bene et quid male dictum sit ab antiquis in hac re','2.10.6','2.10.6','necessarium autem'),
('2.1.2.2.1.2',"Answer to a tacit objection in defense of the ancients' first order",'respondet cuidam tacitae obiectioni','2.10.7','2.10.7','non enim est negatio eius'),
('2.1.2.2.1.3','Why the necessary and the impossible do not follow the possible alike','manifestat id quod praemiserat, scilicet, quod non simili modo ad illas de possibili sequuntur','2.10.9','2.10.9','causa autem cur'),
('2.1.2.2.1.4','Proof that the ancients misplaced the contradictories of the necessary','manifestat aliud quod proposuerat, scilicet, quod contradictoriae de necessario male situatae sint','2.10.11','2.10.11','aut certe impossibile est'),
('2.1.2.2.2','The true consequences of the necessary and of all modals','secundo, determinat veritatem intentam','2.10.6','2.10.13','at vero neque necessarium'),
('2.1.2.2.2.1','Proof that "not necessary not to be" follows "possible to be"','primo, determinat quae enunciatio de necessario sequatur ad possibile','2.10.13','2.10.13','at vero neque necessarium'),
('2.1.2.2.2.1.a1','First ground','Primum motivum est per locum a divisione','2.10.13','2.10.13','at vero neque necessarium',A,'"Ground" for "motivum".'),
('2.1.2.2.2.1.a1.1','The two members to exclude: "necessary to be" and "necessary not to be"','Huius communis divisionis primo proponit reliqua duo membra excludenda','2.10.13','2.10.13','at vero neque necessarium esse, neque necessarium non esse'),
('2.1.2.2.2.1.a1.2','Proof that both excluded members diminish "possible to be"','secundo probat hoc sic','2.10.13','2.10.13','illi enim'),
('2.1.2.2.2.1.a1.2.1','"Possible to be" as open to being and not being','Et primum horum explanans ait','2.10.13','2.10.13','cum dico, possibile esse',0,'A pair inside the exposition of a minor premise: "primum horum explanans ... Quoad secundum vero subdit". Perhaps too fine for a part.'),
('2.1.2.2.2.1.a1.2.2','The necessary as excluding one of the two possibilities','Quoad secundum vero subdit','2.10.13','2.10.13','Si vero dicas',0,'See the member before it.'),
('2.1.2.2.2.1.a1.3','Conclusion: "not necessary not to be" as companion of "possible to be"','Tertio subdit conclusionem','2.10.13','2.10.13','relinquitur ergo'),
('2.1.2.2.2.1.a2','Second ground','Secundum motivum ad idem','2.10.17','2.10.17','hoc enim verum est',A),
('2.1.2.2.2.2','The four orders of all modals rightly arranged','secundo, ordinat consequentias omnium modalium','2.10.13','2.10.18','sequuntur enim'),
]
CAEL = [
('1','The elements as not one only','ostendit ea non esse unum tantum, reprobando opiniones ponentium contrarium','3.c9.1','3.c9.1',None,B),
('1.1','The matter to be treated: whether the elements are several or one','primo praemittit intentionem suam','3.c9.1','3.c9.1',None),
('1.2','Opinions that there is one element, and their refutation','Deinde cum dicit quidam enim prosequitur','3.c9.2','3.c9.2','quidam enim'),
('1.2.1','Opinions that water, air, something between, or fire is the one element','primo ponit opiniones ponentium unum tantum','3.c9.2','3.c9.2','quidam enim'),
('1.2.2','Refutation of the opinions that there is one element','secundo cum dicit, quicumque quidem igitur, improbat eas','3.c9.2','3.c9.3','quicumque quidem igitur'),
('1.2.2.1','Refutation of the opinions separately','reprobat opiniones praedictas: et primo divisim','3.c9.3','3.c9.3','quicumque quidem'),
('1.2.2.1.1','Refutation of the opinion that air, water, or something between is first','Circa primum improbat opinionem ponentium aerem vel aquam vel aliquod medium primum elementum','3.c9.3','3.c9.3','quicumque quidem'),
('1.2.2.1.1.a1','First argument','Circa primum ponit rationes duas','3.c9.3','3.c9.3','quicumque quidem',A),
('1.2.2.1.1.a2','Second argument','secundam cum dicit: adhuc autem spissitudine','3.c9.3','3.c9.4','adhuc autem spissitudine',A),
('1.2.2.1.1.a2.1','Elements made by rarefaction and condensation as merely relative','ponit secundam rationem primo','3.c9.4','3.c9.4','adhuc autem'),
('1.2.2.1.1.a2.2','The same absurdity for several elements determined by greatness and smallness','Secundo cum dicit, quod accidit plura dicentibus, extendit eam contra ponentes elementa determinari magnitudine et parvitate','3.c9.4','3.c9.5','quod accidit plura dicentibus'),
('1.2.2.1.2','Refutation of the opinion that fire is first','secundo cum dicit, quicumque quidem ignem, opinionem ponentium ignem','3.c9.3','3.c9.6','quicumque quidem ignem'),
('1.2.2.1.2.1','The opinion that fire is first, in its diverse forms','primo exponit opinionem illorum: et diversitatem circa ipsam tangit','3.c9.6','3.c9.6','quicumque autem'),
('1.2.2.1.2.2','Proof that fire, indivisible or divisible, is not the first element','secundo cum dicit: utriusque autem eadem improbat eam','3.c9.6','3.c9.7','utriusque autem eadem'),
('1.2.2.1.2.2.1','Proof that indivisible fire is not the first element','Primo igitur probat, quod indivisibile existens non potest esse elementum primum','3.c9.7','3.c9.7','utriusque autem'),
('1.2.2.1.2.2.1.a1','First argument','Circa primum adducit rationes duas','3.c9.7','3.c9.7','utriusque autem',A),
('1.2.2.1.2.2.1.a2','Second argument','Secundam ponit cum dicit: adhuc non contingit','3.c9.7','3.c9.8','adhuc non contingit',A),
('1.2.2.1.2.2.2','Proof that divisible fire is not the first element','Secundo cum dicit, si autem divisibile, quod etiam nec si sit divisibile','3.c9.7','3.c9.9','si autem divisibile'),
('1.2.2.1.2.2.2.1','Divisible fire as determined by figure','primo ostendit, quod si ignis sit divisibilis, et sit determinatus figura, non potest esse elementum primum','3.c9.9','3.c9.9','si autem'),
('1.2.2.1.2.2.2.1.a1','First argument','dicens primo quod, si ignis sit elementum primum et divisibile','3.c9.9','3.c9.9','si autem',A),
('1.2.2.1.2.2.2.1.a2','Second argument','Secundam rationem ponit dicens','3.c9.9','3.c9.9',None,A),
('1.2.2.1.2.2.2.2','Divisible fire as not determined by figure','Secundo cum dicit, magnitudine autem, quod nec etiam si non determinetur figura','3.c9.9','3.c9.10','magnitudine autem'),
('1.2.2.1.2.2.2.2.a1','First argument','dicens primo, quod dicentibus ignem determinari magnitudine','3.c9.10','3.c9.10','magnitudine autem',A),
('1.2.2.1.2.2.2.2.a2','Second argument','Secundam rationem ponit dicens: adhuc autem','3.c9.10','3.c9.10','adhuc autem',A),
('1.2.2.2','Refutation of the opinions together: one element, one natural motion','secundo autem cum dicit, commune autem; communiter per unam communem rationem','3.c9.3','3.c9.11','commune autem'),
]
POL = [
('1','The best constitution for most cities and most men','declarat quae sit optima respublica pluribus civitatibus et pluribus hominibus simpliciter','4.10.1','4.10.1',None,B),
('1.1','The matter to be treated: the best life and constitution attainable by most','In prima dicit intentum suum','4.10.1','4.10.1',None),
('1.2','The best constitution and the relation of the others to it','In secunda prosequitur','4.10.1','4.10.2','si enim bene'),
('1.2.1','The best life and constitution possible for most cities','Et primo ostendit quae sit optima vita et respublica possibilis pluribus civitatibus','4.10.2','4.10.2','si enim'),
('1.2.1.1','The best life of man: the mean life','In prima ostendit quae sit optima vita hominis','4.10.2','4.10.2','si enim'),
('1.2.1.2','The same account and limit for the constitution as for the life','Secundo, quod ista eadem est ratio et terminus reipublicae possibilis pluribus civitatibus','4.10.2','4.10.3','eosdem autem'),
('1.2.1.3','The best constitution possible for most cities','In tertia, quae sit optima respublica possibilis pluribus civitatibus','4.10.2','4.10.4','in omnibus itaque'),
('1.2.1.3.1','The best city','Et primo probat quae sit optima civitas','4.10.4','4.10.4','in omnibus'),
('1.2.1.3.1.1','The best city as composed of middle citizens','Primo, ostendit quod civitas est optima, quae est ex mediis','4.10.4','4.10.4','in omnibus'),
('1.2.1.3.1.1.1','The middle citizens as best','Primo, ostendit qui sint optimi cives, quoniam medii','4.10.4','4.10.4','in omnibus'),
('1.2.1.3.1.1.1.1','The middle citizens as best, since virtue is in the mean','primo concludit ex praecedentibus, quod medii sunt optimi cives','4.10.4','4.10.4','in omnibus'),
('1.2.1.3.1.1.1.2','Proof by arguments that the middle citizens are best','Secundo probat per rationem','4.10.4','4.10.5','facillima enim'),
('1.2.1.3.1.1.1.2.a1','First argument','In prima intendit istam rationem','4.10.5','4.10.5','facillima enim',A),
('1.2.1.3.1.1.1.2.a2','Second argument','Secunda, ibi, adhuc autem et cetera','4.10.5','4.10.6','adhuc autem',A),
('1.2.1.3.1.1.1.2.a3','Third argument','Tertia, ibi, adhuc autem qui et cetera','4.10.5','4.10.7','adhuc autem qui',A),
('1.2.1.3.1.1.1.2.a4','Fourth argument','Quarta, ibi, qui autem et cetera','4.10.5','4.10.8','qui autem',A),
('1.2.1.3.1.1.2','The city of middle citizens as best','Secundo, quae optima civitas','4.10.4','4.10.9','vult autem civitas'),
('1.2.1.3.1.2','The city of middle citizens as well preserved','Secundo, quod talis civitas bene salvatur','4.10.4','4.10.10','et salvantur'),
('1.2.1.3.1.2.1','The middle citizens as preserved, neither plotting nor plotted against','Et primo ostendit, quod bene salvatur','4.10.10','4.10.10','et salvantur'),
('1.2.1.3.1.2.2','The middle citizens as living without danger','Secundo quod vivunt sine periculo','4.10.10','4.10.11','propter hoc bene'),
('1.2.1.3.2','The best constitution','Secundo, concludit quae sit optima respublica','4.10.4','4.10.12','palam ergo'),
('1.2.1.3.2.1','The middle constitution as best, from the best city','In prima infert ex dictis quod respublica media est optima','4.10.12','4.10.12','palam ergo'),
('1.2.1.3.2.1.1','The middle constitution as best: the middle citizens restrain rich and poor','In prima facit quod dictum est','4.10.12','4.10.12','palam ergo'),
('1.2.1.3.2.1.2','Corollary: middle possessions in those who govern as the greatest good','In secunda infert corollarium','4.10.12','4.10.13','propter quod'),
('1.2.1.3.2.2','Proof by signs that the middle constitution is best','Secundo probat hoc per signa et effectus','4.10.12','4.10.14','quod autem'),
('1.2.1.3.2.2.a1','First sign','secundum quod declarat per tria','4.10.14','4.10.14','quod autem',A,'He calls the first "istam rationem", but the series "per signa", and the next two "secundum signum", "tertium signum".'),
('1.2.1.3.2.2.a1.1','Freedom from sedition where the middle citizens are many','Primo, quia ubi sunt plures medii, non sunt seditiones nec turbationes','4.10.14','4.10.14',None,0,'"Hoc autem probat dupliciter": two proofs of the minor premise. Headed by matter as parts of a listed member; could be listed as "First proof", "Second proof".'),
('1.2.1.3.2.2.a1.2','Longer life of popular states, which have more middle citizens','Hoc idem probat secundo ex alio','4.10.14','4.10.14',None,0,'See the member before it.'),
('1.2.1.3.2.2.a2','Second sign','Secunda ibi, signum autem et cetera','4.10.14','4.10.15','signum autem',A),
('1.2.1.3.2.2.a3','Third sign','Tertia ibi, manifestum autem et cetera','4.10.14','4.10.16','manifestum autem',A),
('1.2.1.3.2.2.a3.1','Popular states and powers of the few as arising from lack of middle citizens','Et ponit primo signum','4.10.16','4.10.16','manifestum autem'),
('1.2.1.3.2.2.a3.2','Why popular states and powers of the few are more numerous','Secundo rationem assignat cuiusdam quod in signo est dictum','4.10.16','4.10.17','adhuc autem propter'),
('1.2.1.3.2.2.a3.2.a1','First argument','secundum quod probat hoc per duas rationes','4.10.17','4.10.17','adhuc autem propter',A),
('1.2.1.3.2.2.a3.2.a2','Second argument','Secunda ibi, adhuc autem et eorum et cetera','4.10.17','4.10.18','adhuc autem et eorum',A),
('1.2.2','The other constitutions as better or worse by nearness to the best','Secundo qualiter aliae respublicae se habent ad vitam','4.10.2','4.10.19','aliarum autem politiarum'),
]
NOTES = {
'Int': [
('2.7.1','doubt','Et adverte quod notanter adduxit exemplum de homine albo','His own remark on why the example was chosen.'),
('2.7.3','doubt','Dubitatur hic primo circa id quod supponitur','Two doubts of his own ("primo", "Dubitatur secundo") on "Caesar is a dead man". No parts.'),
('2.7.4','doubt','Ad hoc simul dicitur quod aliud est loqui de duobus terminis secundum se','His answer to both doubts, by his own distinction ("Primo namque modo ... Secundo autem modo").'),
('2.7.5','doubt','Dubitatur quoque circa id quod ait: inest aliquid oppositorum quae consequitur contradictio','A third doubt of his own, on a phrase of the text, with his answer.'),
('2.7.7','doubt','Considerandum est hic quod ad solvendam illam conclusionem negativam','His own explanation why one instance is enough.'),
('2.7.9','doubt','nota quod ly secundum se potest dupliciter accipi','His own distinctions on "secundum se", and exclusion of the false senses; runs to the end of 2.7.11.'),
('2.7.10','doubt','Et hoc modo exponunt Averroes et Boethius','Others\' exposition, which he accepts.'),
('2.7.11','doubt','Et per hoc patet qualiter sit intelligenda ratio in textu superiore adducta','Looks back to the proof in 2.7.7; no new text.'),
('2.7.12','doubt','Sed occurrit circa hanc expositionem dubitatio non parva','A doubt about his own exposition, not about the text.'),
('2.7.13','doubt','Ad huius difficultatis evidentiam, nota primo hanc distinctionem','His answer; "nota primo ... Nota secundo" makes no parts.'),
('2.7.14','doubt','Sed contra hoc instatur','An instance against his answer, and his reply.'),
('2.7.15','doubt','Sed instatur adhuc quia secundum hoc, dicendo, est animal, ergo est','A second instance, and his reply.'),
('2.7.16','doubt','Potest ulterius dubitari circa principale','A last doubt of his own on the main rule, and his reply. The text resumes at 2.7.17.'),
('2.10.1','mismatch','secundo, movet quandam dubitationem circa determinata; ibi: dubitabit autem et cetera','No fault: this second member begins at 2.11.1, outside the pilot lectures, so it has no part here. In the full draft it is the sibling of P:2.1.'),
('2.10.2','doubt','Quoad primum considerandum est quod cum quilibet modus faciat duas affirmationes','His own count of the sixteen modals, before the lemma in 2.10.3.'),
('2.10.3','doubt','vocetur, cum Averroe, de caetero, in quolibet modo, affirmativa de dicto, et modo, affirmativa simplex','His own naming of the modals, from Averroes.'),
('2.10.4','doubt','Consideretur autem ex subscriptione appositae figurae','His figure of the four orders of the ancients.'),
('2.10.6','doubt','Ubi attendendum est quod cum quatuor sint enunciationes de necessario','His own preliminary with a figure, inside the first of the four members.'),
('2.10.7','doubt','Adverte quod, ut infra patebit, istae duae de necessario','His own remark.'),
('2.10.8','doubt','Boethius autem et Averroes non reprehensive legunt tam hanc, quam praecedentem textus particulam','Others\' exposition, which joins the first two members into one narration; he rejects it for his own, with Albert.'),
('2.10.10','doubt','Hinc apparet quod supra posita nostra expositio conformior est Aristoteli','Defence of his own exposition.'),
('2.10.12','doubt','Dubitatur hic: quia in I priorum dicitur quod ad possibile sequitur non necessarium','His own doubt, and his answer by two senses of "possible".'),
('2.10.13','mismatch','Et circa hoc tria facit: primo, determinat quae enunciatio de necessario sequatur ad possibile','Three are announced, two given ("secundo, ordinat consequentias omnium modalium"). 2.10.18 ends the lecture and 2.11.1 opens another member, so no third comes.'),
('2.10.14','doubt','Occurrit in hac parte dubium circa hoc quod dicit','His own doubt.'),
('2.10.15','doubt','Pro solutione huius, oportet reminisci habitudinis quae est inter possibile et necessarium','His answer to the doubt in 2.10.14.'),
('2.10.16','doubt','Oritur quoque alia dubitatiuncula','A second doubt of his own, and his answer. The text resumes at 2.10.17.'),
('2.10.18','doubt','Ubi vides quod nulla est inter Aristotelem et antiquos differentia','His own comparison of the two figures.'),
],
'Cael': [
('3.c9.5','doubt','sic igitur videtur exposuisse Alexander rationem istam','The exposition just given is Alexander\'s; the text\'s own argument ends here.'),
('3.c9.5','doubt','Simplicius autem dicit hanc expositionem extortam esse','Simplicius\'s objection to Alexander, and Peter\'s defence of Alexander ("Sed si magnitudo et parvitas ..."), to the end of the paragraph.'),
('3.c9.6','mismatch','Deinde cum dicit quicumque autem reprobat opinionem illorum','The lemma announced in 3.c9.3 is "quicumque quidem ignem". Same place in the text.'),
('3.c9.6','doubt','Et, si arguatur, quod eodem modo arguendi utitur philosophus in secundo hujus','Peter\'s own objection and answer ("dicendum ad hoc quod non est simile"), in the middle of the exposition; the text resumes at "Alii etiam rationabilius arguunt".'),
('3.c9.6','doubt','supponentes tria: primum scilicet quod corpora primo componuntur ex subtilissimo et simplicissimo','A count of three suppositions inside a reported opinion. It is his analysis of those men\'s argument, not a division of the text; not listed.'),
('3.c9.9','mismatch','si ignis indivisibilis existens et pyramide determinatus sit elementum','The text looks faulty: this is the second argument about divisible fire, so "divisibilis" is wanted.'),
('3.c9.11','pointer','Adhuc quoniam determinatum est prius quod plures sunt motus naturales et simplices','A further reason, from the several simple motions, where only "unam communem rationem" was announced. Left inside P:1.2.2.2.'),
],
'Pol': [
('4.10.2','doubt','Non enim consistit in actu primo: quia existens in actu primo in potentia est ad secundum actum','His own reasoning for the definition taken from the Ethics.'),
('4.10.2','mismatch','Secundo qualiter aliae respublicae se habent ad vitam','4.10.19 takes this up as "qualiter aliae respublicae se habent ad istam", that is, to the middle constitution; "vitam" looks faulty. The heading follows 4.10.19.'),
('4.10.5','doubt','Circa quod intelligendum est, quod astutia est inclinatio ad inveniendum diversos modos','His own digression on cunning, guile, and fraud, inside the first argument.'),
('4.10.8','mismatch','Huiusmodi rationis ponit minorem primo','A "primo" with no "secundo" after it; the rest is "quod declarat". No parts made.'),
('4.10.18','mismatch','Deinde cum dicit adhuc autem eorum ponit secundam rationem','The lemma announced in 4.10.17 is "adhuc autem et eorum". Same place.'),
('4.10.18','closing','Et tunc concludit dicens, quod quae sit optima respublica et propter quam causam, manifestum est','Closing summary, not announced; it closes P:1.2.1, not only the second argument.'),
('4.10.19','closing','Sic igitur apparet qualiter aliae se habent ad istam','His own closing sentence.'),
],
}
for w, au, rows in (('Int','Cajetan',INT),('Cael','Peter of Auvergne',CAEL),('Pol','Peter of Auvergne',POL)):
    text = {p['k']: p for p in json.load(open(H.parents[1] / f'in/{w}.json'))}
    out = []
    for r in rows:
        i, en, la, said, first, ibi = r[:6]
        fl = r[6] if len(r) > 6 else 0
        n = {'id': 'P:' + i, 'parent': 'P:' + i.rsplit('.', 1)[0] if '.' in i else 'W', 'en': en, 'la': la, 'said': said, 'first': first,
             'ibi': ibi, 'lectio': text[first]['lectio'], 'broad': fl == B, 'author': au}
        if fl == A: n['arg'] = True
        if len(r) > 7: n['unsure'] = r[7]
        out.append(n)
    (H / f'{w}.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
    ns = []
    for k, kind, la, note in NOTES[w]:
        assert la in text[k]['la'], (k, la)
        assert len(la.split()) <= 20, (k, len(la.split()))
        ns.append({'k': k, 'kind': kind, 'la': la, 'note': note})
    (H / f'{w}.notes.json').write_text(json.dumps(ns, ensure_ascii=False, indent=1) + '\n')
    print(w, len(ns), 'notes')
    for n in out: 
        assert len(n['en'].split())<=16
        if len(n['en'].split())>12: print(len(n['en'].split()), n['id'], n['en'])
