"""Build out/Meta-3.json (Aquinas on the Metaphysics, Books VII-IX) from the outline below.

python3 -I out/Meta-3.py   (from sources/aquinas-divisions)

Outline: one node a line, indented two spaces a level (indent gives the parent); fields split by " | ":
  KIND said | first | ibi | la | en [| unsure]
KIND: B broad part, P part, A listed member. ibi "-" = null. Ids are built from the indent:
top level M3:0 ... (parent M2:0, the determination of the truth, Books IV-XII, drafted in Meta-2);
children .1, .2 ...; listed members .a1, .a2 ...; lectio is read from `first`.
"""
import json
import re
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
TAG = 'M3:'
ROOT = 'M2:0'

OUTLINE = r"""
B 6.1.1 | 7.1.1 | ens dicitur multipliciter | In secunda incipit de ente determinare, scilicet in principio septimi | Determination of being per se and of its first principles | Announced in Book VI (6.1.1); may duplicate the Book IV-VI file's node
  B 7.1.1 | 7.1.1 | - | Haec enim scientia et determinat de ente inquantum est ens | Being as being, and the one that follows on it
    B 7.1.1 | 7.1.1 | - | ideo prima pars dividitur in partes duas | Being per se, outside the soul
      B 7.1.1 | 7.1.1 | - | In prima determinat de ente secundum quod dividitur per decem praedicamenta | Being as divided by the ten categories
        B 7.1.2 | 7.1.2 | - | In prima ostendit quod ad determinandum de ente, prout in decem praedicamenta dividitur, oportet determinare de sola substantia | The need to determine substance alone, and what of it
          P 7.1.2 | 7.1.2 | - | Primo ostendit quod de substantia est determinandum | Proof that substance alone must be determined
            P 7.1.2 | 7.1.3 | - | Primo ostendit quod intendens tractare de ente, de sola substantia debet tractare per rationem | Proof by reason that substance alone must be treated
              P 7.1.2 | 7.1.3 | - | Primo ostendit, quod substantia sit primum ens | Substance as the first being
                P 7.1.3 | 7.1.3 | - | Primo proponit intentum | The proposition: being said in many ways, first of substance
                P 7.1.4 | 7.1.4 | nam quando | Secundo ibi, nam quando probat propositum | Proof that substance is the first being
                  P 7.1.5 | 7.1.5 | - | Primo ex ipso modo loquendi sive praedicandi | The minor shown from the mode of predicating
                  P 7.1.8 | 7.1.8 | unde et | Secundo ibi, unde et probat idem per quoddam signum | The minor shown by a sign: the doubt whether accidents taken abstractly are beings
              P 7.1.2 | 7.1.13 | multipliciter quidem igitur dicitur primum | Secundo ostendit quomodo dicatur primum | How substance is first: in knowledge, in definition, and in time
            P 7.1.2 | 7.1.16 | et quod olim, et nunc | Secundo per consuetudinem aliorum | Proof from the custom of other philosophers that substance alone must be treated
          P 7.1.2 | 7.1.19 | videtur autem substantia | Secundo ostendit quid de ea sit tractandum | What must be treated about substance
            P 7.1.19 | 7.1.19 | - | Primo ponit opiniones aliorum de substantia | Other philosophers' opinions on substance
              P 7.1.19 | 7.1.19 | - | Primo proponit quid sit manifestum circa substantias | What is manifest about substances: sensible bodies
              P 7.1.21 | 7.1.21 | videntur quibusdam | Secundo ibi, videntur quibusdam recitat opiniones philosophorum de substantiis non manifestis | Opinions of the philosophers on substances not manifest
            P 7.1.19 | 7.1.24 | de his ergo | Secundo dicit, quid de earum veritate est inquirendum | What must be inquired about the truth of the opinions on substance
        B 7.1.2 | 7.2.1 | dicitur autem substantia et si non multiplicius | In secunda incipit de substantia determinare | Determination of substance
          B 7.2.1 | 7.2.1 | - | In prima ostendit modum et ordinem tractandi de substantia | The mode and order of treating substance, by dividing substance
            P 7.2.1 | 7.2.1 | - | substantia ad minus dicitur quatuor modis | The first division: four modes of substance
              A 7.2.1 | 7.2.1 | - | Quorum quidem modorum primus est | First mode
              A 7.2.2 | 7.2.2 | - | Secundus modus est | Second mode
              A 7.2.3 | 7.2.3 | - | Tertius modus est | Third mode
              A 7.2.4 | 7.2.4 | - | Quartus modus est | Fourth mode
            P 7.2.1 | 7.2.7 | tale vero modo quodam | Secunda incipit ibi, tale vero modo quodam | Subdivision of the subject into matter, form, and composite
              P 7.2.7 | 7.2.7 | - | Primo namque ponit divisionem | The subject divided into matter, form, and composite
              P 7.2.7 | 7.2.9 | quare si species | Secundo comparat partes divisionis adinvicem | Matter, form, and composite compared as substance
                P 7.2.9 | 7.2.9 | - | Primo ostendit quod forma sit magis substantia quam compositum | Form as more substance than the composite
                P 7.2.9 | 7.2.12 | et adhuc materia substantia sit | Secundo ostendit, quod materia sit maxime substantia, quod erat opinio quorumdam | The opinion that matter is most of all substance
                  P 7.2.12 | 7.2.12 | - | Primo ponit rationem antiquorum per quam ponebant materiam maxime et solum esse substantiam | The ancients' reason why matter alone is substance
                  P 7.2.12 | 7.2.16 | dico autem materiam quae secundum se | Secundo notificat quid sit materia | What matter is
                P 7.2.9 | 7.2.22 | sed impossibile | Tertio ostendit quod tam forma quam compositum est magis substantia quam materia | Form and composite as more substance than matter
              P 7.2.7 | 7.2.25 | attamen eam quae nunc ex ambobus | Tertio ostendit quomodo de istis partibus divisionis sit agendum | How to proceed with matter, form, and composite: the composite set aside
                A 7.2.25 | 7.2.26 | - | Et hoc propter duas rationes | First reason
                A 7.2.27 | 7.2.27 | - | Alia ratio est | Second reason
            P 7.2.1 | 7.2.28 | confitentur autem | Tertia vero incipit ibi, confitentur autem | The division into sensible and insensible substances: the order of treating them
              P 7.2.29 | 7.2.29 | - | Primo ostendit, quod de substantiis sensibilibus prius est agendum | Sensible substances to be treated first
              P 7.2.30 | 7.2.30 | quoniam autem | Secundo ibi, quoniam autem ostendit quid de substantiis sensibilibus sit determinandum | What must be determined about sensible substances: their quiddities
              P 7.2.31 | 7.2.31 | praeopere enim | Tertio ibi, praeopere enim assignat rationem praemissi ordinis | Reason for the order: from what is better known to us
          B 7.2.1 | 7.3.1 | et primo dicemus quaedam de eo | In secunda prosequitur tractatum substantiae | The treatise on substance pursued: sensible substances first
            B 7.3.1 | 7.3.1 | - | In prima determinat de essentia substantiarum sensibilium per rationes logicas et communes | Sensible substances by logical and common reasons
              B 7.3.1 | 7.3.1 | - | In prima ostendit cuiusmodi sit essentia substantiarum sensibilium | What kind the essence of sensible substances is
                B 7.3.1 | 7.3.1 | - | In prima determinat de essentia substantiarum sensibilium | The essence of sensible substances determined
                  B 7.3.2 | 7.3.2 | - | In prima ostendit cuiusmodi sit substantia rerum sensibilium | What kind the substance of sensible things is
                    B 7.3.2 | 7.3.2 | - | In prima inquirit cuiusmodi sensibilium sit essentia substantiarum | The essence of sensible things: what it is and how it stands to them
                      B 7.3.2 | 7.3.2 | - | In prima ostendit quid sit essentia rerum sensibilium | What essence is, and of which things
                        P 7.3.2 | 7.3.3 | - | In prima ostendit quid est quod quid erat esse | What essence is: what is predicated per se
                          P 7.3.2 | 7.3.3 | - | Primo removet ab eo quod quid erat esse praedicata per accidens | Exclusion from essence of what is predicated per accidens
                          P 7.3.2 | 7.3.6 | neque etiam hoc | Secundo ea, quae praedicantur per se, sicut propriae passiones de subiecto | Exclusion from essence of what is predicated per se as a proper attribute of its subject
                        P 7.3.2 | 7.3.10 | quoniam vero sunt et secundum alias | Secundo quorum est | Of which things there is essence
                          P 7.3.10 | 7.3.10 | - | Et primo movet quaestionem | The question whether things composed of subject and accident have essence and definition
                          P 7.3.10 | 7.3.13 | at vero secundum se dictorum | Secundo solvit eam | Solution to the question of which things have essence
                            P 7.3.13 | 7.3.13 | - | secundum quod duas ponit solutiones | First solution: essence and definition belonging to species of a genus alone
                            P 7.3.13 | 7.4.1 | aut et definitio sicut et quod quid | Secunda pars incipit ibi, aut et definitio sicut et quod quid | Second solution: essence and definition belonging first to substance, and to accidents secondarily
                              P 7.4.1 | 7.4.1 | - | Primo ponit solutionem | The second solution stated
                                P 7.4.1 | 7.4.1 | - | Primo ostendit quomodo definitio et quod quid est invenitur in substantia et accidentibus | How definition and essence are found in substance and in accidents
                                P 7.4.1 | 7.4.5 | oportet quidem igitur intendere | Secundo quomodo de utrisque praedicetur | How definition and essence are predicated of substance and accidents: neither univocally nor equivocally
                              P 7.4.1 | 7.4.9 | illud autem palam | Secundo probat eam | Proof of the second solution
                              P 7.4.1 | 7.4.12 | habet autem dubitationem | Tertio removet quasdam dubitationes, quae possent ex praedictis oriri | Two doubts arising from the solutions removed
                                P 7.4.12 | 7.4.12 | - | dividitur in duas, secundum duas dubitationes quas removet | The doubt whether accidents defined by addition have definition | Two counted doubts made parts, not listed, since Aquinas says "dividitur in duas" and the second has its own parts
                                P 7.4.12 | 7.4.17 | est autem et alia dubitatio | Secunda, ibi, est autem et alia dubitatio | The doubt whether things like the snub have essence
                                  P 7.4.17 | 7.4.17 | - | Primo movet dubitationem | The doubt about the snub raised
                                  P 7.4.17 | 7.4.21 | sed latet | Secundo ponit solutionem | Solution to the doubt about the snub
                            P 7.4.25 | 7.4.25 | - | Ultimo concludit ex praedictis | Conclusion: definition and essence of substances alone, or of them first and _simpliciter_
                      B 7.3.2 | 7.5.1 | utrum autem idem | In secunda qualiter se habeat ad ipsa sensibilia | Whether a thing and its essence are the same or other
                        P 7.5.1 | 7.5.1 | - | Primo movet quaestionem | The question raised: whether each thing is the same as its essence
                        P 7.5.1 | 7.5.2 | singulum enim non aliud | Secundo solvit eam | Solution to the question whether a thing and its essence are the same
                          P 7.5.2 | 7.5.2 | - | Primo ponit quaestionis solutionem | The solution stated
                            P 7.5.2 | 7.5.2 | - | Primo enim ostendit quid prima facie circa quaestionem propositam verum esse videatur | What seems true at first sight: each thing the same as its substance
                            P 7.5.2 | 7.5.3 | in dictis quidem itaque | Secundo ostendit in quo eius contrarium accidat | Where the contrary happens: things said per accidens
                          P 7.5.2 | 7.5.7 | in dictis vero secundum se | Secundo probat eam | Proof of the solution
                            P 7.5.7 | 7.5.7 | - | Primo manifestat eam quantum ad ea quae dicuntur per se | The solution shown in things said per se
                              P 7.5.7 | 7.5.7 | - | Primo manifestat propositam quaestionem quantum ad ea quae dicuntur per se | Essence and thing said per se as neither other nor separate
                                P 7.5.7 | 7.5.7 | - | Primo ostendit, quod in his, quae dicuntur per se, non est aliud quod quid erat esse, et id cuius est | Essence as not other than the thing said per se
                                P 7.5.7 | 7.5.8 | et siquidem absolute | Secundo quod non est separatum | Essence as not separate from the thing said per se
                              P 7.5.7 | 7.5.12 | necesse igitur est unum esse | Secundo concludit conclusionem intentam | Conclusion: each thing said per se one and the same with its essence
                            P 7.5.7 | 7.5.17 | secundum accidens vero dictum | Secundo quantum ad ea quae dicuntur per accidens | The solution shown in things said per accidens
                          P 7.5.2 | 7.5.18 | absurdum vero apparebit | Tertio ostendit contrarium solutionis praedictae esse absurdum et impossibile | Proof that the contrary of the solution is absurd
                            A 7.5.19 | 7.5.19 | - | Circa quarum primam dicit | First argument
                            A 7.5.21 | 7.5.21 | amplius si quae talis est | Secundam rationem ponit ibi, amplius si quae talis est | Second argument
                        P 7.5.1 | 7.5.22 | sophistici vero elenchi | Tertio ostendit quod ex solutione praedicta, possunt solvi sophisticae rationes | Solution to the sophistical refutations by the same solution
                    B 7.3.2 | 7.6.1 | eorum autem quae fiunt natura | In secunda inquirit causam generationis earum | The cause of generation of sensible substances: forms in matter, not separate forms
                      B 7.6.1 | 7.6.1 | - | In prima praemittit quaedam, quae sunt necessaria ad propositum ostendendum | Premises on generation
                        P 7.6.1 | 7.6.1 | - | Primo proponit quasdam divisiones circa rerum generationem | Two divisions of generation
                          P 7.6.1 | 7.6.1 | - | quarum prima accipitur penes ea quae generantur, et modum generationis | The first division: generation by nature, by art, and by chance
                          P 7.6.1 | 7.6.3 | omnia vero quae fiunt | Secunda penes ea quae ad generationem requiruntur | The second division: the agent, the matter, and what comes to be
                        P 7.6.1 | 7.6.5 | et generationes autem naturales | Secundo manifestat eas | The divisions of generation made clear
                          P 7.6.5 | 7.6.5 | - | Primo manifestat propositum | Agent, matter, and what comes to be in the three modes of generation
                            P 7.6.5 | 7.6.5 | - | Primo ostendit hoc in generatione naturali | In natural generation
                              P 7.6.5 | 7.6.5 | - | Primo manifestat quae generationes sint naturales | Which generations are natural
                              P 7.6.6 | 7.6.6 | hoc autem | Deinde cum dicit hoc autem exemplificat in generationibus naturalibus tria praemissa | Agent, matter, and what comes to be exemplified in natural generations
                              P 7.6.8 | 7.6.8 | omnia vero | probat quod unum trium, scilicet principium ex quo, inveniatur in omni generatione | Proof that matter is found in every generation
                              P 7.6.9 | 7.6.9 | universaliter vero | ostendit quomodo praedicta tria se habent ad naturam | How agent, matter, and what comes to be are each called nature
                            P 7.6.5 | 7.6.14 | generationes vero aliae | Secundo et in generatione quae fit secundum artem | In generation by art
                              P 7.6.14 | 7.6.14 | - | Primo distinguit generationem quae est secundum artem ab aliis generationibus, quae sunt secundum naturam | Generation by art distinguished from natural generation
                              P 7.6.14 | 7.6.24 | ab arte vero fiunt | Secundo ostendit quomodo fiat generatio ab arte | How generation by art comes about
                                P 7.6.24 | 7.6.24 | - | Primo ostendit quid sit principium activum in generatione quae est per artem | The active principle of generation by art: the species in the soul
                                P 7.6.24 | 7.6.26 | fit itaque sanitas | Secundo ostendit quomodo ab hoc principio generatio procedat | How generation proceeds from the species in the soul
                                  P 7.6.26 | 7.6.26 | - | Primo ostendit quomodo sanitas quae est in anima, sit principium sanationis | Health in the soul as principle of healing
                                  P 7.6.26 | 7.6.28 | generationum vero et motuum | Secundo quomodo diversimode accipitur principium in actione artis | The diverse ways of taking the principle in the action of art: thinking and making
                            P 7.6.5 | 7.6.31 | si vero a casu | Tertio in generationibus quae fiunt a casu | In generation by chance
                          P 7.6.5 | 7.6.32 | quare sicut dicitur | Secundo inducit conclusionem principaliter intentam | Conclusion: nothing comes to be unless something pre-exists
                            P 7.6.32 | 7.6.32 | - | Primo includit conclusionem intentam | The conclusion drawn: matter and form pre-existing
                            P 7.6.32 | 7.6.34 | ex quo vero ut materia fit | Secundo removet quamdam dubitationem | A doubt removed: why what comes to be is not named from its matter
                      B 7.6.1 | 7.7.1 | quoniam vero ab aliquo fit quod fit | In secunda ostendit propositum | Proof that the forms of sensible things are not generated by separate forms
                        B 7.7.1 | 7.7.1 | - | In prima ostendit quid sit illud quod generatur | What is generated: the composite, not the form
                          P 7.7.1 | 7.7.1 | - | Primo ostendit quod forma non generatur nisi per accidens | The form as generated only per accidens
                          P 7.7.1 | 7.7.8 | aeream vero sphaeram | Secundo ostendit quod compositum generatur | The composite as generated
                        B 7.7.1 | 7.7.11 | utrum igitur est ne quaedam | In secunda ostendit, quod causa generationis non est species separata | Proof that the cause of generation is not a separate species
                          P 7.7.11 | 7.7.11 | - | Primo ergo ostendit, quod species separatae non sunt causae generationis per modum generantis | Separate species as not causes of generation by way of the generator
                          P 7.7.11 | 7.7.16 | in quibusdam vero palam | Secundo, quod non per modum exemplaris | Separate species as not causes of generation by way of exemplar
                        B 7.7.1 | 7.8.1 | dubitabit autem aliquis | In tertia determinat quaedam quae possent esse dubia circa praedeterminata | Three doubts about generation made clear
                          P 7.8.1 | 7.8.1 | - | Et dividitur in partes tres, secundum quod tria dubia sunt quae manifestare intendit | The doubt why some things come to be by art and by chance, others by art only
                            P 7.8.1 | 7.8.1 | - | Primo ponit dubitationem | The first doubt raised
                            P 7.8.1 | 7.8.2 | causa vero | Secundo solvit eam | Solution to the doubt: matter able or unable to move itself
                          P 7.8.1 | 7.8.13 | palam vero ex dictis | Secunda pars incipit ibi, palam vero ex dictis | The doubt how what is generated comes from something like it
                            P 7.8.13 | 7.8.13 | - | Primo distinguit diversos modos quibus generatum est simile generanti | The diverse modes in which the generated is like its generator
                            P 7.8.13 | 7.8.18 | causa namque faciendi | Secundo manifestat eos | The modes of likeness shown
                              P 7.8.18 | 7.8.18 | - | Et primo in rebus artificialibus | The modes of likeness in things of art
                              P 7.8.18 | 7.8.21 | similiter itaque his | Secundo in rebus naturalibus | The modes of likeness in natural things
                          P 7.8.1 | 7.8.28 | non solum autem de substantia | Tertia ibi, non solum autem de substantia | The doubt whether only substantial forms are not generated
                            P 7.8.28 | 7.8.28 | - | Primo ostendit, quod hoc est verum in utrisque | Forms not generated, in substance and in the other categories alike
                            P 7.8.29 | 7.8.29 | - | Sed proprium ostendit quid differat inter substantiam et accidentia | What is proper to substance: a pre-existing substance in act generating it
                  B 7.3.2 | 7.9.1 | quoniam vero definitio ratio est | In secunda ex quibus constituatur, sicut ex partibus | Of what parts the substance of sensible things is constituted, and how it is one
                    B 7.9.1 | 7.9.1 | - | In prima ostendit ex quibus quod quid erat esse constituitur | The parts of which essence is constituted
                      B 7.9.1 | 7.9.1 | - | In prima movet dubitationem | Difficulties about the parts of the definition and of the thing
                        P 7.9.1 | 7.9.1 | - | Prima pars dividitur in duas dubitationes, quas movet, ad idem pertinentes | The difficulty whether the definition of the parts is in the definition of the whole | Two counted difficulties made parts ("dividitur in duas dubitationes"); could be listed instead
                        P 7.9.1 | 7.9.5 | amplius autem si priores sunt partes | secundam ibi, amplius autem si priores sunt partes | The difficulty whether the parts are prior to the whole
                      B 7.9.1 | 7.9.8 | aut multipliciter dicitur pars | In secunda solvit eam | Solution to the difficulties about the parts
                        B 7.9.8 | 7.9.8 | - | In prima ponit solutionem | The solution stated: parts of the species and parts of the matter
                        B 7.9.8 | 7.10.1 | dictum est igitur nunc ipsum | In secunda exponit eam | The solution explained
                          P 7.10.1 | 7.10.1 | - | In prima explanat solutionem superius positam | The solution made plain
                            P 7.10.1 | 7.10.1 | - | Primo solvit quaestionem quantum ad hoc, quod quaesitum fuit de prioritate partium | Solution as to the priority of the parts
                              P 7.10.1 | 7.10.1 | - | Primo ostendit quomodo partes sunt priores toto | How the parts are prior to the whole
                              P 7.10.1 | 7.10.3 | quoniam vero | Secundo manifestat per exemplum | The priority of the parts shown by example: soul and body
                            P 7.10.1 | 7.10.11 | sed rationis partes | Secundo quantum ad hoc, quod quaesitum fuit, utrum partes definiti intrent definitionem | Solution as to whether the parts of the defined enter the definition
                          P 7.10.1 | 7.10.17 | interrogationi vero obviare | In secunda docet qualiter sit ad quaestionem applicanda | How the solution is applied to the question
                        B 7.9.8 | 7.11.1 | dubitatur autem merito | Tertio determinat quamdam dubitationem, quae ex praedicta solutione oriri potest | A doubt arising from the solution: which parts belong to the species
                          P 7.11.1 | 7.11.1 | - | In prima determinat hanc dubitationem | Determination of the doubt which parts belong to the species
                            P 7.11.1 | 7.11.1 | - | Primo movet dubitationem | The doubt raised: which parts belong to the species and which to the individual
                            P 7.11.1 | 7.11.3 | quaecumque quidem igitur | Secundo solvit | Solution to the doubt which parts belong to the species
                              P 7.11.3 | 7.11.3 | - | Primo ponit solutionem secundum opinionem Platonicorum | The solution according to the Platonists' opinion
                                P 7.11.3 | 7.11.3 | - | Primo solvit propositam dubitationem quantum ad sensibilia | The Platonists' solution as to sensible things
                                P 7.11.3 | 7.11.7 | quoniam autem | Secundo quantum ad mathematica | The Platonists' solution as to mathematicals
                              P 7.11.3 | 7.11.12 | accidit itaque unam | Secundo improbat eam | Refutation of the Platonists' solution
                                A 7.11.12 | 7.11.12 | - | et ponit tres rationes: quarum prima est | First argument
                                A 7.11.13 | 7.11.13 | et contingit | Secundam ponit ibi, et contingit | Second argument
                                A 7.11.14 | 7.11.14 | quamvis sic | Tertiam ponit ibi, quamvis sic | Third argument | Aquinas: perhaps not a distinct argument but an absurdity following on the second
                              P 7.11.3 | 7.11.16 | quare omnia reducere | Tertio solvit secundum suam sententiam | The true solution to the doubt
                                P 7.11.16 | 7.11.16 | - | Et primo quantum ad naturalia | The true solution as to natural things
                                P 7.11.16 | 7.11.20 | circa mathematica | Secundo quantum ad mathematica | The true solution as to mathematicals
                            P 7.11.1 | 7.11.23 | palam autem | Tertio solutionem manifestando colligit | The solution gathered and shown in the animal
                          P 7.11.1 | 7.11.25 | utrum autem praeter materiam | In secunda ostendit quid restat dicendum | What remains to be determined about substances
                            A 7.11.25 | 7.11.25 | - | Et ponit quod duo remaneant determinanda | First thing remaining
                            A 7.11.28 | 7.11.28 | - | Secundum vero quod restat determinandum | Second thing remaining
                          P 7.11.1 | 7.11.29 | quid quidem igitur est quod quid erat | Tertio recapitulat ea quae dicta sunt | Recapitulation of what has been determined of essence
                    B 7.9.1 | 7.12.1 | nunc autem dicamus primum | In secunda ostendit quomodo ex illis fiat unum | The unity of definition from its parts
                      P 7.12.1 | 7.12.1 | - | Primo movet dubitationem | The doubt why a definition is one
                      P 7.12.1 | 7.12.2 | in hoc namque homo | Secundo obiicit ad utramque partem | Arguments on either side
                        P 7.12.2 | 7.12.2 | - | et primo ad ostendendum quod ex eis non fiat unum | Arguments that no one comes to be from the parts of definition
                          P 7.12.2 | 7.12.2 | - | Primo ostendit, quod ex genere et differentia non fit unum | No one from genus and difference
                          P 7.12.2 | 7.12.3 | si vero et participat | Secundo quod nec ex pluribus differentiis | No one from many differences
                        P 7.12.2 | 7.12.5 | oportet autem unum | Secundo ad contrarium | Argument to the contrary: definition as signifying one thing
                      P 7.12.1 | 7.12.6 | oportet autem intendere | Tertio solvit quaestionem | Solution to the doubt of the unity of definition
                        P 7.12.6 | 7.12.6 | - | Primo ostendit quomodo ex genere et differentia fit unum | How one comes to be from genus and difference
                        P 7.12.6 | 7.12.15 | at vero oportet dividi | Secundo quomodo ex pluribus differentiis fiat unum | How one comes to be from many differences
                          P 7.12.15 | 7.12.15 | - | Primo ostendit qualiter debeant sumi in definitione multae differentiae | How many differences are to be taken in a definition
                          P 7.12.15 | 7.12.19 | si itaque | Secundo ostendit quod si differentiae debito modo sumantur, non impediet multitudo differentiarum unitatem definitionis | Many differences rightly taken as not hindering the unity of definition
                            P 7.12.19 | 7.12.19 | - | Primo ostendit propositum | Proof that many differences do not hinder the unity of definition
                              P 7.12.19 | 7.12.19 | - | Primo ostendit quomodo ex multis differentiis fit unum, si differentiae per se sumuntur | Unity from differences taken per se: the last difference as the whole substance
                              P 7.12.19 | 7.12.24 | si vero secundum accidens | Secundo, quod hoc non potest esse si sumantur per accidens | No unity from differences taken per accidens
                            P 7.12.19 | 7.12.25 | quare palam | Secundo inducit conclusionem intentam | Conclusion: the definition as constituted by the last difference
                              P 7.12.25 | 7.12.25 | - | Primo ponit conclusionem | The conclusion stated
                              P 7.12.26 | 7.12.26 | palam autem | Secundo ibi, palam autem manifestat conclusionem inductam per quoddam signum | The conclusion shown by a sign: the order of the differences
                B 7.3.1 | 7.13.1 | quoniam vero de substantia perscrutatur | In secunda ostendit universalia non esse substantias rerum sensibilium, ut quidam dicebant | Proof that universals are not substances of sensible things
                  P 7.13.1 | 7.13.1 | - | Primo continuat se ad praecedentia | Link to what precedes: the modes of substance resumed
                  B 7.13.1 | 7.13.4 | videtur autem impossibile | Secundo prosequitur suam intentionem | Inquiry whether universals are substances
                    B 7.13.4 | 7.13.4 | - | In prima ostendit quod universalia non sunt substantiae, sicut quidam posuerunt | Proof that universals are not substances, as some held
                      B 7.13.4 | 7.13.4 | - | Primo ostendit in communi quod universalia non sunt substantiae | Universals in general as not substances
                        B 7.13.4 | 7.13.4 | - | In prima ostendit, quod universalia non sunt substantiae | Universals as not substances absolutely
                          P 7.13.4 | 7.13.5 | - | Primo ostendit universalia non esse substantias ex ea parte qua universalia praedicantur de multis | From the universal as predicated of many
                            P 7.13.4 | 7.13.5 | - | Primo enim ostendit, quod universale non est substantia, cum de pluribus praedicetur | Arguments that the universal, predicated of many, is not substance
                              A 7.13.7 | 7.13.7 | - | Circa quarum primam dicit | First argument
                              A 7.13.10 | 7.13.10 | amplius substantia | Secundam rationem ponit ibi, amplius substantia | Second argument
                            P 7.13.4 | 7.13.12 | sed an sic quidem non contingit | Secundo excludit quamdam cavillosam responsionem | Exclusion of a captious reply: the universal as substance in the way essence is
                          P 7.13.4 | 7.13.14 | amplius autem et impossibile et inconveniens | Secundo ex ea parte qua species ex universalibus componuntur, sicut ex partibus definitionis | From the universal as part of the definition
                            P 7.13.14 | 7.13.14 | - | Primo ponit rationes ad propositum | Arguments that the universal, as part of definition, is not substance
                              A 7.13.14 | 7.13.14 | - | Quarum primam ponit dicens | First argument
                              A 7.13.19 | 7.13.19 | amplius Socrati | Secundam rationem ponit ibi, amplius Socrati | Second argument
                              A 7.13.21 | 7.13.21 | si autem | Tertiam rationem ponit ibi, si autem | Third argument
                              A 7.13.23 | 7.13.23 | amplius autem | Quartam rationem ponit ibi amplius autem | Fourth argument
                            P 7.13.14 | 7.13.25 | habet autem quod accidit dubitationem | Secundo excludit quamdam dubitationem | A doubt removed: whether any substance is composite and definable
                        B 7.13.4 | 7.14.1 | manifestum autem ex his | In secunda, quod non sunt separata | Universals as not substances separate from sensibles
                          B 7.14.1 | 7.14.1 | - | In prima ostendit, quod universalia non sunt substantiae separatae | Universals as not separate substances
                            B 7.14.1 | 7.14.1 | - | Primo ostendit universalia non esse substantias separatas | Absurdities of positing universals as separate substances
                              P 7.14.1 | 7.14.1 | - | Primo ostendit inconvenientia, quae sequuntur ponentibus universalia esse substantias separatas, comparando genus ad species | Absurdities from comparing genus to species
                                P 7.14.1 | 7.14.1 | - | Primo proponit quamdam divisionem | The division: one animal in all the species, or another in each
                                P 7.14.1 | 7.14.2 | ratione namque palam | Secundo prosequitur primum membrum divisionis | The first member: one and the same animal in all the species
                                  P 7.14.2 | 7.14.2 | - | Et primo ostendit, quod sit unum et idem animal | Proof that animal is one and the same in man and horse
                                  P 7.14.2 | 7.14.3 | si quidem ergo | Secundo ostendit inconvenientia, quae sequuntur hoc posito | Absurdities following on one animal in all the species
                                    A 7.14.3 | 7.14.3 | - | quae sunt tria. Primum est | First absurdity
                                    A 7.14.4 | 7.14.4 | et quare | Secundum ponit ibi, et quare | Second absurdity
                                    A 7.14.5 | 7.14.5 | deinde si dicens | Tertium ponit ibi, deinde si dicens | Third absurdity
                                P 7.14.1 | 7.14.9 | sed si alterum in unoquoque | Tertio secundum | The second member: another animal in each species
                                  A 7.14.9 | 7.14.9 | - | Ducit autem ad quatuor inconvenientia | First absurdity
                                  A 7.14.10 | 7.14.10 | amplius multa | Secundum inconveniens ponit ibi, amplius multa | Second absurdity
                                  A 7.14.11 | 7.14.11 | et amplius | ponit tertium inconveniens | Third absurdity
                                  A 7.14.13 | 7.14.13 | amplius ex | Quartum ponit ibi, amplius ex | Fourth absurdity
                              P 7.14.1 | 7.14.14 | amplius autem in sensibilibus | Secundo comparando genus ad individua | Absurdities from comparing genus to individuals
                            B 7.14.1 | 7.15.1 | quoniam vero substantia altera | Secundo ostendit quod si sunt separatae, non sunt definibiles | Separate ideas as not definable
                              P 7.15.1 | 7.15.1 | - | Primo ostendit per rationes, quod ideae non possunt definiri | Proof by arguments that the ideas cannot be defined
                                P 7.15.1 | 7.15.1 | - | Circa primum ponit tres rationes: quarum primam ponit | First argument: no definition of corruptible singulars
                                P 7.15.8 | 7.15.8 | necessarium vero | ponit secundam rationem | Second argument: every definition made of names common to many
                                  P 7.15.8 | 7.15.8 | - | Primo ponit rationem | The second argument stated
                                  P 7.15.8 | 7.15.14 | si quis autem dicat | Secundo excludit quamdam cavillosam responsionem | Exclusion of a captious reply: the parts of the definition together fitting one idea alone
                                    P 7.15.14 | 7.15.14 | - | Primo quantum ad ipsas ideas | The reply excluded as to the ideas themselves
                                      P 7.15.14 | 7.15.14 | - | Primo excludit responsionem praedictam | The definition of an idea as belonging to other ideas too
                                      P 7.15.14 | 7.15.15 | et necesse esse priora | Secundo quod non primo | The definition of an idea as not belonging first to that idea
                                        A 7.15.15 | 7.15.15 | - | Primo sic | First argument
                                        A 7.15.17 | 7.15.17 | deinde quia | Secundo ibi, deinde quia ostendit idem alia ratione | Second argument
                                        A 7.15.18 | 7.15.18 | deinde autem | Tertio ibi, deinde autem ostendit idem tertia ratione | Third argument
                                    P 7.15.14 | 7.15.19 | amplius de multis | Secundo quantum ad ea, quorum sunt ideae | The reply excluded as to the things whose ideas they are
                                P 7.15.22 | 7.15.22 | quemadmodum ergo | ponit tertiam rationem principalem | Third argument: no definition of singulars among eternal things, as the sun and the moon
                              P 7.15.1 | 7.15.25 | quoniam propter quid nullus | Secundo per signum | Proof by a sign: no definition of an idea given by those who posit ideas
                          B 7.14.1 | 7.16.1 | manifestum autem est quod substantiarum | In secunda manifestat quoddam, quod in superioribus dubium reliquerat | The parts of substances as in potency, not in act
                      B 7.13.4 | 7.16.7 | quoniam vero unum dicitur | Secundo specialiter de uno et ente, quae maxime ponebantur esse substantiae rerum | Proof that the one and being in particular are not substances
                        P 7.16.7 | 7.16.7 | - | Primo praemittit propositum | The proposition: one and being said of things through their substance
                        P 7.16.10 | 7.16.10 | sed nec | Secundo ibi, sed nec probat propositum duabus rationibus | Proof that neither the one nor being is the substance of things
                          A 7.16.10 | 7.16.10 | - | Quarum primam ponit dicens | First argument
                          A 7.16.11 | 7.16.11 | amplius quod | Secundam rationem ponit ibi, amplius quod | Second argument
                    B 7.13.4 | 7.16.12 | sed species dicentes hic quidem dicunt recte | Secundo ostendit quantum ad quid recte dixerunt hoc ponentes, et quantum ad quid erraverunt | What the holders of the species said rightly and what wrongly
                      P 7.16.12 | 7.16.12 | - | in hoc recte dicunt, quod ponunt eas separatas | What the Platonists said rightly: the species as separate | Parts drawn from "quantum ad quid recte ... et quantum ad quid erraverunt", with no primo/secundo
                      P 7.16.13 | 7.16.13 | - | In hoc autem non dixerunt recte, quia dicunt unam speciem esse in multis | What the Platonists said wrongly: one species in many
              B 7.3.1 | 7.17.1 | quod autem oportet | In secunda ostendit, quod huiusmodi essentia habet rationem principii et causae | Essence as principle and cause
                P 7.17.1 | 7.17.1 | - | In prima dicit de quo est intentio | The intention: what substance as essence is, from another starting point
                P 7.17.1 | 7.17.2 | quaeritur autem ipsum propter quid | In secunda prosequitur suam intentionem | Essence as principle and cause, pursued
                  P 7.17.2 | 7.17.2 | - | Primo ostendit quod sit principium et causa | Proof that essence is principle and cause
                    P 7.17.2 | 7.17.3 | - | Primo ostendit propositum | Proof from the question why: always one thing asked of another
                    P 7.17.2 | 7.17.15 | latet autem maxime quod quaeritur | Secundo excludit quoddam quod posset videri propositae rationi repugnans | The difficulty of questions where nothing seems asked of another
                      P 7.17.15 | 7.17.15 | - | Primo movet dubitationem | The difficulty raised
                      P 7.17.15 | 7.17.17 | sed oportet corrigentes quaerere | Secundo solvit | Solution to the difficulty: the question corrected
                      P 7.17.15 | 7.17.22 | palam igitur quod in simplicibus | Tertio infert quoddam corollarium ex dictis | Corollary: no question about simple substances
                  P 7.17.2 | 7.17.25 | quoniam vero ex aliquo compositum fit | Secundo cuiusmodi principium sit | What kind of principle essence is
                    P 7.17.25 | 7.17.25 | - | Primo praemittit quoddam, quod est necessarium ad propositum ostendendum | Premise: the composite that is one, as a syllable, not a heap
                    P 7.17.25 | 7.17.28 | si igitur necesse illud | Secundo movet dubitationem | The difficulty whether what is in the composite besides the elements is an element or from elements
                    P 7.17.25 | 7.17.31 | videbitur autem utique esse aliquid | Tertio solvit | Solution to the difficulty
                      P 7.17.31 | 7.17.31 | - | Primo solvit eam quantum ad illud quod primo aspectu de ipsa apparet | The solution at first sight
                      P 7.17.31 | 7.17.32 | quoniam vero quaedam | Secundo solutionem corrigit, et ad veritatem reducit | The solution corrected
                        P 7.17.32 | 7.17.32 | - | Primo quantum ad hoc quod dixerat, quod hoc quod est in compositis praeter elementa, est substantia uniuscuiusque | Correction as to substance: nature in things that are by nature
                        P 7.17.32 | 7.17.33 | - | Secundo quantum ad hoc quod dixerat, quod hoc ipsum est elementum et causa essendi | Correction as to element and cause of being: not element but principle
            B 7.3.1 | 8.1.1 | ex his itaque dictis syllogizare oportet | In secunda per principia substantiarum sensibilium in octavo libro | Sensible substances by their own principles
              B 8.1.1 | 8.1.1 | - | In prima continuat se ad praecedentia | Link to the logical treatment of substance
                P 8.1.1 | 8.1.1 | - | Primo proponit in generali suam intentionem | The intention: to apply what was said logically to sensible substances
                P 8.1.1 | 8.1.2 | dictum est autem | Secundo repetit quaedam quae dicta sunt | Things said of substance repeated
                  P 8.1.2 | 8.1.2 | dictum est | Deinde cum dicit dictum est resumit quaedam eorum quae dicta sunt | That this science seeks the causes, principles, and elements of substances
                  P 8.1.3 | 8.1.3 | substantiae vero | Deinde cum dicit substantiae vero resumit aliquid superius dictorum | The modes of substance resumed
                    P 8.1.3 | 8.1.3 | - | Et primo ponit quae dicuntur substantiae in rerum natura existentes | Substances existing in the nature of things
                    P 8.1.4 | 8.1.4 | alias vero | ponit modos accipiendi substantias secundum rationis acceptionem | Substances according to the reason's way of taking them: quiddity, genus, and universal
                P 8.1.1 | 8.1.5 | quoniam autem quod quid erat esse substantia | Tertio ponit continuationem dictorum ad dicenda | Link of what was said to what is to be said
              B 8.1.1 | 8.1.6 | sensibiles autem substantiae omnes materiam habent | In secunda prosequitur suam intentionem | The principles of sensible substances: matter and form, and their union
                B 8.1.6 | 8.1.6 | - | In prima determinat de materia et forma, quae sunt principia substantiarum sensibilium | Matter and form as principles of sensible substances
                  B 8.1.6 | 8.1.6 | - | Primo ostendit, quod materia et forma sunt principia substantiarum sensibilium | Proof that matter and form are principles of sensible substances
                    B 8.1.6 | 8.1.6 | - | Primo manifestat, quod materia sit principium substantiarum sensibilium | Matter as principle of sensible substances
                      P 8.1.6 | 8.1.6 | - | Primo ostendit quid sit materia, dividens eam contra alias acceptiones substantiae | What matter is, divided against the other senses of substance
                      P 8.1.8 | 8.1.8 | quia vero | Secundo ibi, quia vero dicit, quod necesse est in substantiis sensibilibus ponere materiam quasi substantiam et subiectum | Proof from change that matter must be posited as substance and subject
                      P 8.1.10 | 8.1.10 | et hanc sequuntur | ostendit, quod materia non eodem modo est in omnibus substantiis sensibilibus | Matter as not alike in all sensible substances
                    B 8.1.6 | 8.2.1 | quoniam autem et quae quidem | Secundo manifestat hoc idem de forma | Form as principle of sensible substances
                      P 8.2.1 | 8.2.1 | - | Et primo continuat se ad praecedentia | Link to what precedes: form, as act, remaining to be said
                      P 8.2.2 | 8.2.2 | Democritus quidem | Secundo ibi, Democritus quidem prosequitur suam intentionem | Form as act, pursued
                        P 8.2.2 | 8.2.2 | - | Primo investigat differentias in rebus sensibilibus, quae formale principium demonstrant | The differences in sensible things that show the formal principle
                          P 8.2.2 | 8.2.2 | - | Primo investigat quasdam differentias accidentales rerum sensibilium | The accidental differences of sensible things
                            P 8.2.2 | 8.2.2 | - | Primo investigat differentias accidentales rerum sensibilium | The accidental differences investigated
                              P 8.2.2 | 8.2.2 | - | Primo ponit opinionem Democriti de differentiis rerum | Democritus's opinion: three differences of things
                              P 8.2.3 | 8.2.3 | videntur autem | Secundo ibi, videntur autem ostendit positionem Democriti esse insufficientem | Insufficiency of Democritus's opinion: the many other differences
                            P 8.2.2 | 8.2.4 | quare palam quia | Secundo ostendit qualiter praedictae differentiae se habent ad ea quorum sunt | How the differences stand to the things they belong to
                              P 8.2.4 | 8.2.4 | - | Primo ostendit, quod in his differentiis consistit esse eorum quorum sunt differentiae constitutivae | The being of things as consisting in their differences
                              P 8.2.4 | 8.2.5 | sumenda igitur sunt | Secundo concludit, quod ad cognoscendum principia essendi, oportet reducere differentias in aliqua prima genera | The differences to be reduced to first genera
                          P 8.2.2 | 8.2.6 | palam igitur ex his quia si substantia | Secundo ostendit comparationem earum ad substantiales differentias | The accidental differences compared with substantial differences: difference as act
                        P 8.2.2 | 8.2.9 | palam itaque ex his quia actus | Secundo quaedam corollaria concludit | Corollaries on form as act
                          A 8.2.9 | 8.2.9 | - | quorum primum est | First corollary
                          A 8.2.10 | 8.2.10 | propter quod | secundum ponit | Second corollary
                        P 8.2.12 | 8.2.12 | palam itaque | epilogat quae de forma dicta sunt | Summary of what was said of form
                  B 8.1.6 | 8.3.1 | oportet autem non ignorare | Secundo determinat ea, quae sunt consideranda circa utrumque | What must be considered about matter and about form
                    B 8.3.1 | 8.3.1 | - | In prima inquirit ea quae sunt consideranda circa principium formale | What must be considered about the formal principle
                      P 8.3.2 | 8.3.2 | - | In prima determinat de principio formali per comparationem ad species | The formal principle compared with Plato's species
                        P 8.3.2 | 8.3.3 | - | Unde prima pars dividitur in quatuor, secundum quod Aristoteles de quatuor praedictis inquirit | Whether the name of the species signifies the form only or the composite
                          P 8.3.3 | 8.3.3 | - | Primo movet quaestionem | The question raised: whether the name of the species signifies the composite or the form
                          P 8.3.5 | 8.3.5 | erit autem | ostendit quid sequatur, si quis dicit, quod nomina specierum utroque modo se habent in significando | What follows if the names of species signify in both ways
                          P 8.3.6 | 8.3.6 | verum et haec | ostendit philosophus ad quid tendit praedicta quaestio | What the question bears on: thing and essence the same in form alone
                        P 8.3.2 | 8.3.10 | non videtur | Secunda pars incipit, ibi, non videtur | Form as something besides the material parts
                        P 8.3.2 | 8.3.13 | necessarium itaque | Tertia, ibi, necessarium itaque | Form as neither generated nor corrupted per se
                        P 8.3.2 | 8.3.15 | si autem sunt corruptibilium | Quarta, ibi, si autem sunt corruptibilium | Whether the forms of corruptible things are separate
                          P 8.3.15 | 8.3.15 | - | Primo ostendit quid sit dubium circa hanc positionem | What is doubtful about separate forms
                          P 8.3.16 | 8.3.16 | attamen quia | Secundo attamen quia ostendit quid manifestum esse videtur circa hoc | What seems manifest: forms of some corruptible things not separable
                          P 8.3.17 | 8.3.17 | forsan quidem | Tertio forsan quidem excludit obviationem | An objection excluded: forms of artifacts perhaps not substances
                          P 8.3.18 | 8.3.18 | quare dubitatio | ostendit quid manifeste sit contra positionem Platonis | The Antisthenians' difficulty about definition, as telling against Plato's position | Not among the three Aquinas announces at 8.3.15; kept as a fourth sibling from his "Deinde cum dicit"
                      P 8.3.2 | 8.3.20 | palam autem | In secunda per comparationem ad numeros | The formal principle compared with numbers
                        A 8.3.20 | 8.3.20 | - | Dicit ergo primo | First likeness
                        A 8.3.21 | 8.3.21 | - | ponit secundam assimilationem | Second likeness
                        A 8.3.23 | 8.3.23 | - | ponit tertiam assimilationem | Third likeness
                        A 8.3.25 | 8.3.25 | - | ponit quartam assimilationem | Fourth likeness
                      P 8.3.26 | 8.3.26 | de generatione | epilogat quae dicta sunt | Summary of what was said of the formal principle
                    B 8.3.1 | 8.4.1 | de materiali autem substantia | In secunda, ea quae sunt consideranda circa principium materiale | What must be considered about the material principle
                      P 8.4.1 | 8.4.1 | - | Primo enim determinat de principio materiali per comparationem ad ea quae sunt ex materia | Matter compared with what is from matter
                        P 8.4.1 | 8.4.1 | - | Primo manifestat, utrum omnium sit una vel plures species materiae | Each thing's proper matter, though all are from one first matter
                        P 8.4.3 | 8.4.3 | - | secundo dicit quomodo e contrario unius sunt plures materiae | Many matters of one thing | No ibi given; the paragraph opens with Aristotle's "fiunt autem"
                      P 8.4.1 | 8.4.5 | contingit autem una materia existente | Secundo per comparationem ad alias causas | Matter compared with the other causes
                        P 8.4.5 | 8.4.5 | - | Et primo per comparationem ad agentem tantum, qui ex materia aliquid facit | Matter compared with the agent alone: diverse things from one matter by the mover
                        P 8.4.5 | 8.4.9 | quando itaque aliquis quaesierit | Secundo per comparationem ad omnes causas, prout materia est principium cognoscendi | Matter compared with all the causes, as principle of knowing
                          P 8.4.9 | 8.4.9 | - | Primo ostendit quod oportet reddere materiam cum aliis causis in generalibus et corruptibilibus | Matter to be given with the other causes in things generable and corruptible
                            P 8.4.9 | 8.4.9 | - | Primo enim, quia antiqui naturales assignabant tantummodo causam materialem | All the causes to be given
                            P 8.4.10 | 8.4.10 | oportet autem | Secundo ibi, oportet autem ostendit quod non solum oportet assignare omnes causas | The proximate causes to be given
                            P 8.4.11 | 8.4.11 | circa naturales | Tertio ibi, circa naturales epilogat quod dictum est | Summary on the causes of natural substances
                          P 8.4.9 | 8.4.12 | in naturalibus quidem | Secundo ostendit quomodo se habet materia in substantiis naturalibus perpetuis | Matter in natural perpetual substances: the heavenly bodies
                          P 8.4.9 | 8.4.15 | neque quaecumque ita quidem natura | Tertio quomodo se habet in accidentibus | Matter in accidents
                      P 8.4.1 | 8.4.18 | quoniam vero quaedam sine generatione | Tertio per comparationem ad transmutationem generationis et corruptionis, cuius subiectum est materia | Matter compared with the change of generation and corruption
                        P 8.4.18 | 8.4.18 | - | Et ideo primo ostendit quomodo diversimode fit transmutatio in diversis | How change happens diversely in diverse things
                        P 8.4.18 | 8.4.20 | habet autem dubitationem | Secundo movet quasdam dubitationes | Difficulties about matter and contraries
                          A 8.4.20 | 8.4.20 | - | Quarum prima est | First difficulty
                          A 8.4.22 | 8.4.22 | dubitatio autem | secundam dubitationem movet | Second difficulty
                B 8.1.6 | 8.5.1 | de dubitatione | In secunda de unione earum adinvicem | The union of matter and form
                  P 8.5.1 | 8.5.1 | - | Primo enim movet dubitationem | The difficulty raised: what makes the definition and the thing one
                    A 8.5.1 | 8.5.1 | - | Circa primum duas ponit rationes | First argument
                    A 8.5.3 | 8.5.3 | aliterque | Secundo ibi, aliterque et ponit secundam rationem | Second argument
                  P 8.5.1 | 8.5.4 | palam itaque, quia sic quidem acceptantibus | Secundo solvit | Solution to the difficulty: one as potency and the other as act
                    P 8.5.4 | 8.5.4 | - | Primo proponit unde appareat via ad solutionem dubitationis | The way to the solution
                    P 8.5.5 | 8.5.5 | - | secundo secundum viam praemissam solvit propositam dubitationem | The difficulty solved by that way
                      P 8.5.5 | 8.5.5 | - | Et primo solvit eam in naturalibus, quae generantur et corrumpuntur | In natural things generated and corrupted
                      P 8.5.6 | 8.5.6 | est autem | solvit praedictam dubitationem in mathematicis | In mathematicals
                      P 8.5.8 | 8.5.8 | quaecumque vero | solvit praedictam dubitationem quantum ad ea quae sunt omnino a materia separata | In things wholly separate from matter
                  P 8.5.1 | 8.5.11 | propter hanc vero dubitationem | Tertio excludit falsas opiniones circa praedictam quaestionem | Refutation of false opinions on the union of matter and form
                    P 8.5.11 | 8.5.11 | - | Primo ponit eorum positiones | The opinions: participation, co-existence, and life as medium
                    P 8.5.12 | 8.5.12 | equidem eadem | excludit dictas positiones | Refutation of the opinions
                    P 8.5.13 | 8.5.13 | causa vero | assignat causas erroris praedictorum | The cause of the error of these opinions
      B 7.1.1 | 9.1.1 | ergo de primo ente | In secunda determinat de ente secundum quod dividitur per potentiam et actum, in nono libro | Being as divided by potency and act
        B 9.1.1 | 9.1.1 | - | In prima continuat se ad praecedentia, et manifestat suam intentionem in hoc libro | Link to the treatise on substance, and the intention: potency and act
        B 9.1.1 | 9.1.6 | quod quidem igitur | In secunda prosequitur quod intendit | Potency and act determined
          B 9.1.6 | 9.1.6 | - | In prima determinat de potentia | Potency
            B 9.1.6 | 9.1.6 | - | In prima determinavit de potentia secundum se | Potency in itself
              P 9.1.6 | 9.1.6 | - | Prima in duas. In prima determinat de potentia | Potency in itself, and its modes
                P 9.1.6 | 9.1.6 | - | Primo ostendit quot modis dicitur potentia | The modes in which potency is said: all reduced to active potency
                P 9.1.6 | 9.1.14 | palam igitur quia est quidem, ut una | Secundo manifestat quamdam veritatem ex praemissis circa potentiam | Active and passive potency as in a way one and in a way not
              P 9.1.6 | 9.1.17 | et impotentia et impossibile | In secunda de impotentia | Impotency
            B 9.1.6 | 9.2.1 | quoniam autem haec quidem in inanimatis | Secundo per comparationem ad ea in quibus est | Potency compared with the things in which it is
              B 9.2.1 | 9.2.1 | - | In prima ostendit differentiam potentiarum adinvicem secundum diversitatem eorum in quibus sunt | Difference of potencies by the things in which they are: rational and irrational
                P 9.2.1 | 9.2.1 | - | Primo ostendit differentiam potentiarum secundum ea in quibus sunt | Potencies in inanimate things and in the soul, with reason and without
                P 9.2.4 | 9.2.4 | et quae quidem | Secundo ibi, et quae quidem assignat differentiam inter praedictas potentias | Rational potencies as to contraries, irrational as to one
                P 9.2.5 | 9.2.5 | causa autem | assignat philosophus causam praedictae differentiae | Cause of the difference: science as the reason of a thing and its privation
                P 9.2.9 | 9.2.9 | palam autem | ponit comparationem quorumdam modorum potentiae superius sub eis positorum | The potency to do well compared with the potency to do | Not among the three Aquinas announces at 9.2.1; kept from his "Deinde cum dicit"
              B 9.2.1 | 9.3.1 | sunt autem quidam | In secunda ostendit quomodo potentia et actus sint simul vel non sint in substantia | How potency and act are together or apart in the same subject
                B 9.3.1 | 9.3.1 | - | In prima excludit quorumdam falsas opiniones | Refutation of false opinions on potency and act
                  P 9.3.1 | 9.3.1 | - | In prima excludit opinionem dicentium nihil esse possibile, nisi quando est actu | Refutation of the opinion that nothing is possible except when it is in act
                    P 9.3.1 | 9.3.1 | - | Primo excludit dictam positionem erroneam | The erroneous position excluded
                      P 9.3.1 | 9.3.1 | - | Primo ponit opinionem | The opinion that a thing can act only when it acts
                      P 9.3.1 | 9.3.2 | quibus accidentia | Secundo destruit eam | Refutation of the opinion that a thing can act only when it acts
                        A 9.3.2 | 9.3.2 | - | quarum prima talis est | First argument
                        A 9.3.6 | 9.3.6 | et inanimata | secundam rationem ponit | Second argument
                        A 9.3.7 | 9.3.7 | at vero | tertiam rationem ponit | Third argument
                        A 9.3.8 | 9.3.8 | amplius si | quartam rationem ponit | Fourth argument
                      P 9.3.1 | 9.3.9 | si ergo non contingit | Tertio concludit suam intentionem | Conclusion: potency and act as diverse
                    P 9.3.1 | 9.3.10 | est autem possibile | Secundo ostendit quid sit esse possibile, et quid sit esse actu | What it is to be possible and to be in act
                      P 9.3.10 | 9.3.10 | - | Et primo quid sit esse in potentia | What it is to be in potency
                      P 9.3.11 | 9.3.11 | venit autem | Secundo ibi, venit autem ostendit quid sit esse in actu | What it is to be in act: the name of act from motion
                  P 9.3.1 | 9.3.13 | si autem est quod dictum est possibile | In secunda excludit opinionem dicentium e converso omnia esse possibilia, licet non sint actu | Refutation of the contrary opinion that all things are possible
                    P 9.3.13 | 9.3.13 | - | Primo destruit hanc positionem | The opinion that all things are possible destroyed
                    P 9.3.13 | 9.3.16 | simul autem palam | Secundo determinat quamdam veritatem circa consequentiam possibilium | A truth about the consequence of possibles
                B 9.3.1 | 9.4.1 | omnibus autem potentiis | In secunda determinat veritatem | The truth about potency and act in the same subject
                  P 9.4.1 | 9.4.1 | - | Primo ostendit quomodo actus praecedat potentiam in subiecto | How act precedes potency in the subject
                  P 9.4.1 | 9.4.2 | quoniam autem possibile | Secundo quomodo potentia praecedens actum, ad actum reducatur | How potency preceding act is brought to act
                    P 9.4.2 | 9.4.2 | - | Primo enim ostendit quomodo in hoc differunt diversae potentiae adinvicem, scilicet rationales et irrationales | How rational and irrational potencies differ in being brought to act
                      P 9.4.2 | 9.4.2 | - | Primo praemittit quaedam necessaria ad praedictam differentiam considerandam | Premises: the possible as determined to something, at a time, and in a way
                      P 9.4.4 | 9.4.4 | tales quidem | Secundo ibi, tales quidem ponit differentiam praedictarum potentiarum | The difference: irrational potencies acting of necessity, rational not
                      P 9.4.5 | 9.4.5 | hae quidem | Tertio ibi, hae quidem assignat causam praedictae differentiae | The cause of the difference: rational potency as of contraries
                    P 9.4.2 | 9.4.6 | necesse ergo | Secundo ostendit qualiter rationales potentiae ad actum reducantur | How rational potencies are brought to act
                      P 9.4.6 | 9.4.6 | - | Primo ostendit per quid potentia rationalis reducatur in actum | Rational potency brought to act by appetite or choice
                      P 9.4.7 | 9.4.7 | nullo namque | Secundo ibi, nullo namque respondet tacitae quaestioni | Reply to a tacit question: why "if nothing outside hinders" is not added
                      P 9.4.8 | 9.4.8 | propter quod | Tertio ibi, propter quod docet evitare inconveniens | Why a rational potency does not do contraries at once
          B 9.1.6 | 9.5.1 | quoniam autem de potentia secundum motum | In secunda de actu | Act
            B 9.5.1 | 9.5.1 | - | In prima determinat quid est actus | What act is
              P 9.5.1 | 9.5.1 | - | Primo continuat se ad praecedentia | Link to what precedes: act in mobile and immobile things
              P 9.5.3 | 9.5.3 | est autem | Secundo ibi, est autem determinat de actu | Act determined
                P 9.5.3 | 9.5.3 | - | Et primo ostendit quid sit actus | What act is, shown
                  P 9.5.3 | 9.5.3 | - | Primo ostendit quid est actus | Act shown by examples
                  P 9.5.4 | 9.5.4 | palam autem | respondet quaestioni tacitae | Reply to a tacit question: act known by induction and proportion, not by definition
                P 9.5.3 | 9.5.6 | dicuntur autem actu | Secundo quomodo diversimode dicatur in diversis | How act is said diversely in diverse things
                  A 9.5.6 | 9.5.6 | - | Et ponit duas diversitates: quarum prima est | First diversity
                  A 9.5.8 | 9.5.8 | aliter autem | Secundo ibi aliter autem ponit aliam diversitatem actus | Second diversity
            B 9.5.1 | 9.6.1 | quando autem potentia | In secunda, quando aliquid est in potentia ad actum | When a thing is in potency to act
              P 9.6.1 | 9.6.1 | - | Primo dicit de quo est intentio | The question: when a thing is in potency and when not
              P 9.6.2 | 9.6.2 | quemadmodum igitur | Secundo ibi, quemadmodum igitur solvit propositam quaestionem | Solution to the question when a thing is in potency
                P 9.6.2 | 9.6.2 | - | Primo ostendit in quali dispositione materia existens, dicatur esse in potentia ad actum | The disposition in which matter is in potency to act
                P 9.6.2 | 9.6.8 | videtur autem quod dicimus | Secundo quod a materia in tali dispositione denominatur solum id quod est in materia | What is named from matter so disposed: the thing made from it
                  P 9.6.8 | 9.6.8 | - | Primo ostendit qualiter mixtum a materia denominatur | How the thing made from matter is named from the matter denominatively
                  P 9.6.11 | 9.6.11 | ut puta | Secundo ibi, ut puta ponit similitudinem praedicationis denominativae | Likeness of denominative predication from matter and from attributes
                  P 9.6.12 | 9.6.12 | quaecumque quidem | Tertio ibi, quaecumque quidem ponit comparationem utriusque denominationis | The two denominations compared: substance and matter as last subjects
          B 9.1.6 | 9.7.1 | quoniam autem ipsum prius determinatum est | In tertia de comparatione actus ad potentiam | Act compared with potency
            B 9.7.1 | 9.7.1 | - | In prima comparat ea adinvicem secundum prius et posterius | Act and potency compared as prior and posterior
              P 9.7.1 | 9.7.1 | - | Primo proponit quod intendit | The intention: act prior to potency in diverse ways
              B 9.7.3 | 9.7.3 | ratione quidem | secundo ostendit propositum | Proof that act is prior to potency
                B 9.7.3 | 9.7.3 | - | Et primo, quod actus est prior potentia ratione | Act as prior to potency in reason
                B 9.7.3 | 9.7.4 | tempore vero prius | Secundo ostendit quomodo est prior tempore, et quomodo non | Act as prior to potency in time, and how not
                  P 9.7.4 | 9.7.4 | - | Primo manifestat hoc in potentiis passivis | Priority in time in passive potencies
                  P 9.7.4 | 9.7.7 | quapropter videtur impossibile | Secundo in potentiis activis quibusdam | Priority in time in active potencies acquired by exercise
                    P 9.7.7 | 9.7.7 | - | Primo ostendit propositum | Act preceding such potencies in the same individual
                    P 9.7.9 | 9.7.9 | unde sophisticus | Secundo ibi unde sophisticus ponit quamdam sophisticam obiectionem contra praedicta | A sophistical objection: the learner doing the work of an art without the art
                    P 9.7.10 | 9.7.10 | sed quia | Tertio ibi, sed quia solvit dictam obiectionem | Solution to the sophistical objection
                B 9.7.3 | 9.8.1 | at vero et substantia prius quidem | Tertio ostendit quod est prior secundum substantiam | Act as prior to potency in substance
                  B 9.8.1 | 9.8.1 | - | In prima ostendit propositum rationibus sumptis ex his, quae quandoque sunt in potentia quandoque in actu | Proof from things now in potency, now in act
                    P 9.8.1 | 9.8.1 | - | Quarum prima sumitur ex parte formae | First argument: from the form
                    P 9.8.1 | 9.8.2 | et quia omne ad principium vadit | Secunda ex parte finis, quae ponitur ibi, et quia omne ad principium vadit | Second argument: from the end
                      P 9.8.2 | 9.8.2 | - | Primo proponit rationem | The argument stated: what comes to be goes to its end as to a principle
                      P 9.8.2 | 9.8.3 | non enim ut visum habeant | Secundo manifestat quoddam in ratione suppositum | Act as the end of potency
                        P 9.8.3 | 9.8.3 | - | Quod quidem primo manifestat in potentiis activis naturalibus | In natural active potencies
                        P 9.8.4 | 9.8.4 | similiter autem | Secundo ibi, similiter autem manifestat idem in potentiis rationalibus | In rational potencies
                        P 9.8.5 | 9.8.5 | amplius autem | Tertio ibi, amplius autem manifestat idem in potentiis passivis | In passive potencies
                        P 9.8.6 | 9.8.6 | nam si non | Quarto ibi, nam si non manifestat propositum deducendo ad inconveniens | By leading to an absurdity: the wise and the foolish not differing
                      P 9.8.2 | 9.8.7 | quoniam vero est horum | Tertio determinat quoddam quod posset facere dubium circa praedicta | A doubt removed: act in the agent and act in the thing made
                    P 9.8.11 | 9.8.11 | quare manifestum | redit ad concludendum principale propositum | Conclusion: substance and form as act, prior to potency in substance and in time
                  B 9.8.1 | 9.9.1 | at vero magis proprie | In secunda vero per comparationem sempiternorum quae semper sunt actu ad mobilia quae quandoque sunt in potentia, quandoque in actu | Proof from comparing eternal with corruptible things
                    P 9.9.1 | 9.9.1 | - | In prima ostendit propositum | Act prior to potency, shown from eternal things
                      P 9.9.1 | 9.9.1 | - | Primo ostendit propositum, et hoc tali ratione | The argument: eternal things to corruptible as act to potency
                      P 9.9.2 | 9.9.2 | ratio vero | Secundo ibi, ratio vero probat quod supposuerat | Proof that nothing eternal is in potency
                        P 9.9.2 | 9.9.2 | - | Primo ponit rationem ad ostendendum hoc | The argument: every potency as of contradictories
                        P 9.9.5 | 9.9.5 | nihil ergo | Secundo ibi, nihil ergo infert conclusionem ex positione praemissa intentam | The conclusions drawn
                          P 9.9.5 | 9.9.5 | - | Primo concludit propositum circa sempiterna | No eternal substance in potency
                          P 9.9.7 | 9.9.7 | nec eorum | Secundo ibi, nec eorum concludit idem de necessariis | No necessary thing in potency
                          P 9.9.8 | 9.9.8 | neque utique | Tertio ibi, neque utique concludit idem de motu sempiterno | Eternal motion as not in potency
                            P 9.9.8 | 9.9.8 | - | Primo ex praedictis concludit propositum | The proposition concluded: what moves eternally in potency only to where
                            P 9.9.10 | 9.9.10 | propter quod | Secundo ibi, propter quod concludit quoddam corollarium ex dictis | Corollary: the sun, the stars, and the whole heaven always acting
                            P 9.9.14 | 9.9.14 | imitantur autem | Tertio ibi, imitantur autem comparat corpora corruptibilia incorruptibilibus in agendo | Corruptible bodies compared with incorruptible in acting
                              P 9.9.14 | 9.9.14 | - | Et primo quantum ad similitudinem | Their likeness: always acting
                              P 9.9.15 | 9.9.15 | potentiae vero | Secundo ibi, potentiae vero ponit comparationem secundum dissimilitudinem | Their unlikeness: potencies of contradictories
                    P 9.9.1 | 9.9.16 | si ergo aliquae sunt naturae | In secunda ex proposito ostenso excludit quoddam a Platone dictum | Refutation of Plato's position on science itself and motion itself as first
            B 9.7.1 | 9.10.1 | quod autem melior et honorabilior | In secunda secundum bene et male | Act and potency compared as good and evil
              P 9.10.1 | 9.10.1 | - | Primo dicit quod in bonis, actus est melior potentia | In good things act as better than potency
              P 9.10.3 | 9.10.3 | necesse autem | Secundo ibi, necesse autem ostendit quod e contrario in malis est actus peior potentia | In evil things act as worse than potency
                P 9.10.3 | 9.10.3 | - | Primo ostendit propositum ex ratione supra inducta | Proof from the reason given above: evil _simpliciter_ worse than the potency to evil
                P 9.10.4 | 9.10.4 | palam ergo | Secundo ibi, palam ergo concludit ex dictis quod ipsum malum non est quaedam natura praeter res alias | Conclusion: evil not a nature besides things
                P 9.10.5 | 9.10.5 | non ergo | Tertio ibi, non ergo inducit aliam conclusionem | Conclusion: no evil in eternal things
            B 9.7.1 | 9.10.6 | inveniuntur autem et diagrammata | In tertia secundum cognitionem veri et falsi | Act and potency compared as to knowing the true and the false
              B 9.10.6 | 9.10.6 | - | Primo comparat ipsa secundum intelligere | Act and potency compared as to understanding: geometrical truths found by act
                A 9.10.7 | 9.10.7 | - | Hoc autem notificat per duo exempla | First example
                A 9.10.9 | 9.10.9 | - | Secundum exemplum est circa hoc quaesitum | Second example
              B 9.10.6 | 9.11.1 | quoniam vero ens | Secundo vero secundum veritatem et falsitatem | Act and potency compared as to truth and falsity
                P 9.11.1 | 9.11.1 | - | Primo ponit quod verum et falsum praecipue dicitur secundum actum | The true and the false as said chiefly of act
                P 9.11.1 | 9.11.2 | hoc autem in rebus est componi aut dividi | Secundo manifestat propositum | Proof that the true and the false are chiefly in act
                  P 9.11.2 | 9.11.2 | - | Primo manifestat in substantiis continuis | Truth and falsity in composite things | The Latin reads "continuis"; the exposition is of composites, so headed as composite things
                    P 9.11.2 | 9.11.2 | - | Primo manifestat propositum | Truth in things as their being composed or divided
                    P 9.11.5 | 9.11.5 | si igitur | Secundo ibi, si igitur concludit ex dictis | Conclusion: the same statement sometimes true, sometimes false, only in things that can be composed or divided
                  P 9.11.2 | 9.11.7 | circa incomposita | Secundo in simplicibus | Truth and falsity in simple things
                    P 9.11.7 | 9.11.7 | - | Primo ostendit non similiter esse verum in simplicibus et in compositis | Truth not alike in simple and composite things
                    P 9.11.10 | 9.11.10 | sed hoc | Secundo ibi, sed hoc ostendit qualiter sit verum et falsum in simplicibus | How truth is in simple things: touching and saying, with ignorance, not falsity
                    P 9.11.16 | 9.11.16 | - | Et omnes adaptat quod dixerat de substantiis simplicibus ad principale propositum | Simple substances as always in act, and so only true
                  P 9.11.2 | 9.11.20 | esse vero ut verum | Tertio colligit utrumque | Summary: being as the true in composite and simple things
                P 9.11.1 | 9.11.23 | palam etiam et quia de immobilibus | Tertio concludit quoddam corollarium | Corollary: no deception as to time about immobile things
"""


def flat(s):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', s)).strip().lower()


def main():
    paras = json.load(open(HERE.parent / 'in/Meta.json', encoding='utf-8'))
    lec = {p['k']: p['lectio'] for p in paras}
    text = {p['k']: flat(p['la']) for p in paras}
    out, stack, counts = [], [], {}
    for line in OUTLINE.strip('\n').split('\n'):
        depth = (len(line) - len(line.lstrip(' '))) // 2
        kind, rest = line.strip().split(' ', 1)
        f = [x.strip() for x in rest.split(' | ')]
        said, first, ibi, la, en = f[:5]
        unsure = f[5] if len(f) > 5 else None
        del stack[depth:]
        parent = stack[-1] if stack else ROOT
        if kind == 'A':
            k = counts.get((parent, 'a'), 0) + 1
            counts[(parent, 'a')] = k
            nid = f'{parent}.a{k}'
        else:
            n = counts.get(parent, -1 if parent == ROOT else 0) + 1
            counts[parent] = n
            nid = f'{TAG}{n}' if parent == ROOT else f'{parent}.{n}'
        assert flat(la) in text[said], (nid, said, la)
        assert ibi == '-' or flat(ibi) in text[said], (nid, said, ibi)
        node = {'id': nid, 'parent': parent, 'en': en, 'la': la, 'said': said, 'first': first,
                'ibi': None if ibi == '-' else ibi, 'lectio': lec[first], 'broad': kind == 'B'}
        if kind == 'A':
            node['arg'] = True
        if unsure:
            node['unsure'] = unsure
        out.append(node)
        stack.append(nid)
    (HERE / 'Meta-3.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(len(out), 'nodes')


if __name__ == '__main__':
    main()
