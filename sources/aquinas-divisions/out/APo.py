"""Builds out/APo.json (Aquinas's division of the Posterior Analytics) from the outline below.

Run: python3 -I out/APo.py   (then: python3 -I check.py APo out/APo.json --books 1,2 --context W)

Outline lines: two spaces of indent per level, then
    FLAG SAID FIRST | IBI | LA | HEADING [| UNSURE]
FLAG: B broad part, - part inside the lectiones, A listed member. FIRST '=' means the same as SAID.
IBI '~' means none. Ids are paths numbered from the outline (top level from 0; listed members aN).
"""
import json
import re
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent

SPEC = r'''
B 1.1.1 = | ~ | Sicut dicit Aristoteles in principio metaphysicae | Prooemium
B 1.1.7 1.1.8 | ~ | in prima, ostendit necessitatem demonstrativi syllogismi, de quo est iste liber | The need for demonstration
  B 1.1.9 = | ~ | primo, ostendit propositum | All learning as from pre-existing knowledge
    - 1.1.9 = | ~ | Primo, inducit universalem propositionem propositum continentem | The universal proposition: all learning from pre-existing knowledge
    - 1.1.10 = | mathematicae enim | manifestat propositionem praemissam per inductionem | Induction of the universal proposition
      - 1.1.10 = | ~ | Et primo, in demonstrativis in quibus acquiritur scientia | Induction from the demonstrative sciences
      - 1.1.11 = | similiter autem | manifestat idem in orationibus disputativis sive dialecticis | Induction from dialectical arguments
      - 1.1.12 = | similiter autem rhetoricae | manifestat idem in rhetoricis | Induction from rhetorical arguments
  B 1.1.9 1.2.1 | dupliciter autem | secundo, docet modum praecognitionis | The manner of foreknowledge
    B 1.2.1 = | ~ | primo, determinat modum praecognitionis quantum ad illa quae oportet praecognoscere ut habeatur cognitio conclusionis | Foreknowledge of what must be known before the conclusion
      - 1.2.1 1.2.2 | ~ | Primo ergo, determinat modum praecognitionis quantum ad cognitionem ipsam | Foreknowledge as to the knowing itself: that it is and what it is
      - 1.2.1 1.2.8 | est autem cognoscere | secundo, quantum ad cognitionis ordinem | Foreknowledge as to the order of knowing
    B 1.2.1 1.3.1 | antequam sit inducere | secundo, determinat modum praecognitionis ipsius conclusionis | Foreknowledge of the conclusion itself
      - 1.3.1 = | ~ | Primo namque determinat veritatem | The truth: the conclusion as known in one way and unknown in another
      - 1.3.2 = | si vero non | excludit ex veritate determinata quandam dubitationem, quam Plato ponit in libro Menonis | Removal of Plato's difficulty in the Meno
        - 1.3.3 = | ~ | Primo enim, proponit quod praedicta dubitatio vitari non potest, nisi supposita praedeterminata veritate | The difficulty as unavoidable without the truth determined
        - 1.3.4 = | non enim sicut | ponit falsam quorundam obviationem ad dubitationem Platonis | A false answer to Plato's difficulty
        - 1.3.5 = | et etiam sciunt | improbat hanc solutionem | Refutation of the false answer
        - 1.3.6 = | sed nihil | ponit veram solutionem dubitationis praedictae | The true solution to Plato's difficulty
B 1.1.7 1.4.1 | scire autem opinamur | in secunda, de ipso syllogismo demonstrativo determinat | Demonstration and its principles
  B 1.4.1 = | ~ | in prima, determinat de syllogismo demonstrativo; in secunda, de medio | The demonstration
    B 1.4.1 = | ~ | in prima, determinat de syllogismo demonstrativo absolute | The demonstration absolutely considered
      B 1.4.1 = | ~ | Prima in duas dividitur: in prima, determinat de syllogismo demonstrativo | The demonstration itself
        B 1.4.1 = | ~ | in prima, determinat de syllogismo demonstrativo per quem acquirimus scientiam | Demonstration as producing scientific knowledge
          B 1.4.1 = | ~ | primo, determinat de syllogismo demonstrativo, ostendendo quid sit | The definition of demonstration
            B 1.4.1 1.4.2 | ~ | primo, ostendit de demonstrativo syllogismo, quid est | What demonstration is
              - 1.4.3 = | ~ | primo, definit ipsum scire | Definition of knowing scientifically
                - 1.4.3 1.4.4 | ~ | Primo enim, determinat cuiusmodi scire sit, quod definire intendit | The kind of knowing to be defined: knowing _simpliciter_
                - 1.4.5 = | cum causam arbitramur | ponit definitionem ipsius scire simpliciter | Definition of knowing _simpliciter_
                - 1.4.6 = | manifestum igitur | manifestat positam definitionem | The definition made manifest from those who know and those who think they know
                - 1.4.7 = | quare cuius | concludit quoddam corollarium ex definitione posita | Corollary: what is known _simpliciter_ as necessary
                - 1.4.8 = | si quidem | respondet tacitae quaestioni, utrum scilicet sit aliquis alius modus sciendi | Answer to a tacit question: whether there is another way of knowing
              - 1.4.3 1.4.9 | dicimus autem scire | secundo, definit demonstrationem per finem eius, qui est ipsum scire | Definition of demonstration by its end
                - 1.4.9 = | ~ | Primo, ponit quod scire est finis syllogismi demonstrativi | Knowing as the end of demonstration
                - 1.4.9 = | demonstrationem autem | definit syllogismum demonstrativum per huiusmodi finem | Demonstration as a syllogism producing knowledge
                - 1.4.9 = | sed scientialem | Tertio, exponit hoc quod dixerat scientialem | Exposition of "scientific syllogism"
              - 1.4.3 1.4.10 | si igitur est scire ut posuimus | tertio, ex utraque definitione concludit definitionem demonstrationis, quae sumitur per comparationem materiae demonstrationis | Definition of demonstration from its matter
                - 1.4.10 = | ~ | primo, concludit | The definition from matter concluded
                  - 1.4.10 = | ~ | Primo, ponit consequentiam, qua demonstrationis materialis definitio concluditur ex praemissis | The inference of the definition from what precedes
                  - 1.4.11 = | sic enim erunt | excusat se ab additione alterius particulae | Why "from proper principles" is not added
                  - 1.4.12 = | syllogismus quidem | manifestat praemissae consequentiae necessitatem | Necessity of the inference
                - 1.4.10 1.4.13 | verum quidem igitur oportet esse | secundo, manifestat eam | The definition from matter made manifest
                  - 1.4.13 = | ~ | Primo ergo, ostendit quod semper procedit ex veris | Demonstration as from true premises
                  - 1.4.14 = | ex primis autem | ostendit quod demonstratio sit ex primis et immediatis | Demonstration as from first and immediate premises
                  - 1.4.15 = | causas quoque | probat quod demonstrationis propositiones sint causae conclusionis | Demonstration as from causes of the conclusion, prior and better known
            B 1.4.1 1.5.1 | est autem principium demonstrationis | secundo, notificat quaedam, quae in definitione syllogismi demonstrativi ponuntur | Things placed in the definition of demonstration | 1.5.1 divides this part in three, the third being the errors (1.7-8); followed 1.4.1, which makes the errors a part beside it
              B 1.5.1 = | ~ | in prima, ostendit quid sit propositio immediata | The immediate proposition
                - 1.5.1 = | ~ | primo, ostendit quid sit propositio immediata | What an immediate proposition is
                  - 1.5.1 = | ~ | Primo namque, resumit quod supra dictum erat, scilicet quod principium demonstrationis sit propositio immediata | The principle of demonstration as an immediate proposition, recalled
                  - 1.5.2 = | immediata autem | definit immediatam propositionem | Definition of the immediate proposition
                  - 1.5.3 = | propositio autem est | ostendit quid sit propositio, quae ponitur in definitione immediatae propositionis | What a proposition is
                    - 1.5.3 = | ~ | Primo namque definit propositionem simpliciter | Definition of the proposition _simpliciter_
                    - 1.5.4 = | dialectica | ponit differentiam inter dialecticam propositionem et demonstrativam | Dialectical and demonstrative propositions distinguished
                    - 1.5.5 = | enunciatio autem | definit enunciationem quae ponitur in definitione propositionis | Definition of the enunciation
                - 1.5.1 1.5.6 | immediati autem principii | secundo, dividit ipsam | Division of the immediate principle
                  - 1.5.6 = | ~ | primo dividit | The immediate principle divided into position and axiom
                  - 1.5.6 1.5.8 | positiones autem quaedam | secundo subdividit | Position subdivided into supposition and definition
              B 1.5.1 1.6.1 | quoniam autem oportet credere et scire | in secunda vero ostendit quod oporteat huiusmodi propositiones esse notiores conclusione | Immediate principles as better known than the conclusion
                - 1.6.1 1.6.2 | ~ | primo, ostendit quod immediata principia sunt magis nota conclusione | The principles as better known than the conclusion
                  - 1.6.2 = | ~ | Primo, proponit intentum | The thesis that the principles are better known
                  - 1.6.3 = | semper enim propter quod | probat propositum dupliciter | Proof that the principles are better known
                    A 1.6.3 = | ~ | Primo ratione ostensiva | First argument
                    A 1.6.5 = | non potest autem credere | probat idem ratione ducente ad impossibile | Second argument
                  - 1.6.6 = | magis enim necesse est | exponit quod dixerat | Exposition: of whom the thesis holds
                - 1.6.1 1.6.7 | non solum autem | secundo, ostendit quod etiam falsitas contrariorum debet esse notissima | The falsity of the principles' opposites as most known
            B 1.4.1 1.7.1 | quibusdam quidem igitur | tertio, excludit quosdam errores, qui ex praemissis circa demonstrationem oriri possunt | Refutation of errors about demonstration
              - 1.7.1 1.7.2 | ~ | primo, ponit errores | The two errors
              - 1.7.1 1.7.3 | supponentes quidem igitur | secundo, rationes errantium | Reasons of those in error
                - 1.7.3 = | ~ | Et primo ponit rationem dicentium quod non est scientia | The reason of those who deny that there is scientific knowledge
                - 1.7.4 = | quidam autem | ponit rationem dicentium omnium esse scientiam per demonstrationem | The reason of those who hold that everything is known by demonstration
              - 1.7.1 1.7.5 | nos autem dicimus | tertio, excludit rationum radices | Refutation of the roots of their reasons
                - 1.7.5 = | ~ | Et primo, hoc quod supponebant quod non esset scire nisi per demonstrationem | Refutation of the root that all knowing is by demonstration
                - 1.7.5 1.8.1 | circulo quoque | Secundo, hoc quod dicebant quod contingeret circulariter demonstrari | Refutation of the root that demonstration can be circular
                  A 1.8.3 = | ~ | Quarum prima est | First argument
                  A 1.8.6 = | accidit autem | Secundam rationem ponit | Second argument
                  A 1.8.7 = | at vero nec hoc possibile est | Tertiam rationem ponit | Third argument
          B 1.4.1 1.9.1 | quoniam autem impossibile est | secundo, determinat de materia syllogismi demonstrativi, ostendendo quae et qualia sint, ex quibus est | The premises of demonstration
            - 1.9.1 1.9.2 | ~ | primo, continuat se ad praecedentia | Connection with what precedes: what is known by demonstration as necessary
            B 1.9.1 1.9.3 | primum autem determinabimus | secundo, interponit quaedam quae sunt necessaria ad praecognoscendum | Things to be known beforehand: said of all, per se, and universal
              - 1.9.3 = | ~ | Primo, dicit de quo est intentio | The intention: to say what said of all, per se, and universal mean
              B 1.9.4 = | de omni quidem | determinat propositum | Said of all, per se, and universal defined
                B 1.9.4 = | ~ | Primo, ostendit quid sit dici de omni | Said of all
                  - 1.9.4 = | ~ | Circa primum duo facit. Primo, ostendit quid sit dici de omni | Definition of said of all
                  - 1.9.6 = | signum autem | manifestat positam definitionem per signum ab instantiis sumptum | Sign of the definition, from objections
                B 1.9.4 1.10.1 | per se autem | secundo, quid sit dici per se | Per se
                  - 1.10.1 1.10.2 | ~ | primo, ostendit quot modis dicitur aliquid per se | The modes of per se
                    A 1.10.3 = | ~ | Primus ergo modus dicendi per se est | First mode
                    A 1.10.4 = | ~ | Secundus modus dicendi per se est | Second mode
                    A 1.10.6 = | amplius quod non | ponit alium modum eius, quod est per se | Third mode
                    A 1.10.7 = | item alio modo | ponit quartum modum | Fourth mode
                  - 1.10.1 1.10.8 | quae ergo dicuntur | secundo, ostendit qualiter his modis demonstrator utatur | The demonstrator's use of the modes of per se
                B 1.9.4 1.11.1 | universale autem dico | tertio, quid sit universale | The universal
                  B 1.11.1 = | ~ | in prima, ostendit quid sit universale | What the universal is
                    - 1.11.1 1.11.2 | ~ | Circa primum duo facit: primo, ostendit quid sit universale | The universal in itself
                      - 1.11.1 1.11.2 | ~ | primo, ostendit quod universale continet in se et dici de omni et per se | The universal as containing said of all and per se
                        - 1.11.3 = | ~ | Primo dicit quod universale, scilicet praedicatum, est quod et de omni est | The universal as said of all and per se
                        - 1.11.4 = | manifestum igitur | infert quoddam corollarium ex dictis | Corollary: universal predicates as belonging of necessity
                        - 1.11.5 = | per se autem | ostendit quod per se et secundum quod ipsum est, idem est | Per se and "as such" as the same
                      - 1.11.1 1.11.6 | universale autem | secundo, ostendit quid supra ea addat | What the universal adds to them: belonging first
                        - 1.11.6 = | ~ | Primo, dicit quod tunc est universale praedicatum, cum non solum in quolibet est de quo praedicatur, sed et primo demonstratur inesse ei | The universal predicate as shown to belong first
                        - 1.11.7 = | ut duos rectos habere | manifestat per exemplum | Example: having angles equal to two right angles
                    - 1.11.1 1.11.8 | demonstratio autem per se | secundo, ostendit quomodo demonstrator universali utatur | The demonstrator's use of the universal
                  B 1.11.1 1.12.1 | oportet autem non latere | in secunda, ostendit quomodo in acceptione universalis contingit errare | Error in taking the universal
                    - 1.12.1 1.12.2 | ~ | primo, dicit quod aliquando circa hoc peccare contingit | The fact of error about the universal
                    - 1.12.1 1.12.3 | oberramus | secundo, assignat quot modis | The ways of erring about the universal
                      - 1.12.3 = | ~ | Primo, enumerat ipsos modos | The ways enumerated
                        A 1.12.3 = | ~ | Primo quidem, cum nihil aliud sit accipere sub aliquo communi | First way
                        A 1.12.4 = | ~ | Secundus modus est | Second way
                        A 1.12.5 = | ~ | Tertius modus est | Third way
                      - 1.12.6 = | si igitur | subiungit exempla ad praedictos modos | Examples of the ways
                        - 1.12.6 = | ~ | et primo ad tertium | Example of the third way: parallel lines
                        - 1.12.7 = | et si triangulus | ponit exemplum ad primum modum | Example of the first way: the isosceles as the only triangle
                        - 1.12.8 = | et proportionale | exemplificat de secundo modo | Example of the second way: alternate proportion
                          - 1.12.8 = | ~ | primo, ponit exemplum | The example of alternate proportion
                          - 1.12.8 1.12.9 | propter hoc nec si aliquis | secundo, inducit quoddam corollarium ex dictis | Corollary: no universal knowledge from the species one by one
                          - 1.12.8 1.12.10 | quando igitur non novit | tertio, assignat rationem dictorum | The reason: when one knows universally and _simpliciter_
                    - 1.12.1 1.12.11 | utrum autem secundum quod | tertio, dat documentum quomodo possit cognosci utrum vere acceptum sit universale | A rule for knowing whether the universal is truly taken
            B 1.9.1 1.13.1 | si igitur est demonstrativa | tertio, determinat propositum, scilicet ex quibus sit syllogismus demonstrativus | The premises from which demonstration proceeds
              B 1.13.1 = | ~ | in prima, ostendit ex quibus procedat demonstratio propter quid | The premises of demonstration _propter quid_
                B 1.13.1 = | ~ | Prima in duas: in prima, ostendit qualia sint ex quibus demonstratio procedit | The qualities of the premises: necessary, per se, and proper
                  B 1.13.1 = | ~ | Prima in tres: in prima, ostendit quod demonstratio est ex necessariis | Necessary premises
                    - 1.13.1 = | ~ | Circa primum duo facit: primo, ostendit quod demonstratio procedat ex necessariis | Proof that demonstration is from necessary premises
                      - 1.13.1 = | ~ | primo, continuat se ad praecedentia | Connection: demonstrative knowledge as from necessary principles
                      - 1.13.1 1.13.2 | quae autem sunt per se | secundo, probat propositum | Proof of the thesis
                        - 1.13.2 = | ~ | et primo, per rationem | Proof by reason
                          A 1.13.2 = | ~ | quarum prima talis est | First argument
                          A 1.13.4 = | aut igitur sic | Secundam rationem ponit | Second argument
                        - 1.13.2 1.13.5 | signum autem est | secundo, per signum | Proof by a sign
                      - 1.13.1 1.13.6 | manifestum autem ex his | tertio, infert ex dictis quandam conclusionem | Conclusion: the folly of taking premises only probable or true
                    - 1.13.1 1.13.8 | quod autem oporteat ex necessariis | secundo, probat quaedam quae supposuerat | Proof of what was supposed
                      - 1.13.8 = | ~ | primo, ostendit quod conclusio necessaria non potest sciri ex principiis non necessariis | A necessary conclusion as not known from premises not necessary
                        A 1.13.8 = | ~ | Primum ostendit duabus rationibus, quarum prima talis est | First argument
                        A 1.13.9 = | amplius si | Secundam rationem ponit | Second argument
                      - 1.13.8 1.13.10 | cum quidem igitur conclusio | secundo, quod licet non possit sciri necessarium ex non necessariis, tamen syllogizari potest | A necessary conclusion as syllogized, though not known, from premises not necessary
                    - 1.13.11 = | quoniam igitur | infert conclusionem principaliter intentam ex omnibus praedictis | Conclusion: demonstration as through a necessary middle | not in the division at 1.13.1; a "Deinde cum dicit" part, made a third sibling
                  B 1.13.1 1.14.1 | accidentium autem | in secunda, quod est ex his, quae sunt per se | Per se premises
                    - 1.14.1 1.14.2 | ~ | primo, ostendit quod demonstratio est de his, quae sunt per se | Demonstration as of what is per se
                    - 1.14.1 1.14.4 | et tamen opponet | secundo, movet dubitationem et solvit | The doubt why contingent premises are asked, and its solution
                      - 1.14.4 = | ~ | Primo, ponit dubitationem | The doubt why contingent premises are asked
                      - 1.14.5 = | oportet autem | solvit | Solution to the doubt why contingent premises are asked
                    - 1.14.1 1.14.6 | quoniam autem ex necessitate | tertio, ostendit quod demonstratio est ex his, quae sunt per se | Demonstration as from what is per se
                  B 1.13.1 1.15.1 | non ergo est ex alio genere | in tertia, quod procedat ex principiis propriis | Proper principles as not extraneous and not common | 1.15.1 makes this the first of two parts, the second being 1.18-22 ("difficile autem"); here 1.18-22 is the second part of 1.13.1's division
                    B 1.15.1 = | ~ | Prima in duas: in prima, ostendit quod demonstratio non procedit ex principiis extraneis | Proper principles as not extraneous
                      B 1.15.1 = | ~ | Prima in duas: in prima, ex praemissis ostendit quod demonstratio non est ex principiis extraneis | Proof that demonstration does not pass from one genus to another
                        - 1.15.1 1.15.2 | ~ | primo, proponit intentum | The thesis that demonstration does not pass from one genus to another
                        - 1.15.1 1.15.3 | tria enim sunt | secundo, probat propositum | Proof of the thesis
                          - 1.15.3 = | ~ | Primo, praemittit quae sint necessaria ad demonstrationem | The three things in demonstration
                          - 1.15.4 = | ex quibus igitur | ostendit quid praedictorum trium possit esse commune diversis scientiis et quid non | Which of the three can be common to diverse sciences
                          - 1.15.5 = | quare aut simpliciter | probat propositum | The thesis proved
                            - 1.15.5 = | ~ | Primo, inducit principale propositum per modum conclusionis | The thesis drawn as a conclusion: the genus the same _simpliciter_ or in some way
                            - 1.15.6 = | ex eodem enim genere | ostendit propositum hoc modo | The thesis shown: middle and extremes of the same genus
                        - 1.15.1 1.15.7 | propter hoc geometriae | tertio, concludit intentum | Conclusions from the thesis
                          A 1.15.7 = | ~ | Quarum prima est | First conclusion
                          A 1.15.8 = | neque si aliquid | Secunda conclusio ponitur | Second conclusion
                      B 1.15.1 1.16.1 | manifestum autem et si sint propositiones | in secunda, ex praemissis etiam ostendit quod demonstrationes non sunt de rebus corruptibilibus, sed de sempiternis | Demonstration as of things everlasting, not corruptible
                        - 1.16.1 1.16.2 | ~ | primo, ostendit quod sempiternorum et non corruptibilium est demonstratio | Demonstration and definition as of things everlasting
                          - 1.16.1 1.16.2 | ~ | primo, ostendit quod demonstratio non sit corruptibilium, sed sempiternorum | Demonstration as of things everlasting
                            - 1.16.1 1.16.2 | ~ | primo, proponit conclusionem intentam | The conclusions proposed
                              A 1.16.2 = | ~ | Prima est quod necesse est conclusionem demonstrationis | First conclusion
                              A 1.16.2 = | ~ | Secunda conclusio est | Second conclusion
                            - 1.16.1 1.16.3 | quod autem universaliter | secundo, ponit rationem probantem ipsam | The reason proving the conclusions
                          - 1.16.1 1.16.4 | similiter se habet | secundo, ostendit idem de definitione | Definition as of things everlasting
                        - 1.16.1 1.16.8 | eorum autem | secundo, ostendit qualiter sit eorum quae sunt ut frequenter | Demonstration of what happens for the most part
                    B 1.15.1 1.17.1 | quoniam autem manifestum est | in secunda, ostendit quod non procedit ex principiis communibus | Proper principles as not common
                      - 1.17.1 = | ~ | primo, ostendit propositum | Proof that demonstration is not from common principles
                        - 1.17.1 = | ~ | Primo, proponit intentum | The thesis: demonstration from proper principles, not only true and immediate
                        - 1.17.2 = | est enim sic demonstrare | probat propositum | Proof of the thesis: Bryson's squaring of the circle
                        - 1.17.3 = | si vero non | excludit quandam dubitationem | Removal of a doubt
                      - 1.17.1 1.17.4 | si autem hoc est | secundo, inducit quandam conclusionem ex dictis | Conclusion: no science demonstrates its own principles
                        - 1.17.4 = | ~ | Primo, inducit conclusionem | The conclusion drawn
                        - 1.17.5 = | et namque scivit | ostendit praeeminentiam huiusmodi scientiae, quae considerat principia communia, scilicet primae philosophiae, ad alias | Pre-eminence of first philosophy over the other sciences
                        - 1.17.6 = | sed demonstratio | redit ad principalem conclusionem | Return to the principal conclusion: how demonstration passes to another genus
                B 1.13.1 1.18.1 | quid quidem igitur prima significent | in secunda, docet quae sint demonstrationis principia | The principles themselves: proper and common | 1.13.1 sets this part's cue at "quid quidem igitur prima significent" (1.18.4); 1.15.1 announces the same part at "difficile autem" (1.18.1), where its exposition begins
                  - 1.18.1 = | ~ | Primo, ostendit necessitatem huiusmodi determinationis | Need for determining proper and common principles
                  B 1.18.2 = | dico autem principia | determinat de principiis propriis et communibus | Proper and common principles, in themselves and in the sciences
                    B 1.18.2 1.18.3 | ~ | primo enim determinat de principiis propriis et communibus | Proper and common principles in themselves
                      - 1.18.2 1.18.3 | ~ | primo, distinguit principia a non principiis | Principles distinguished from what are not principles
                        - 1.18.3 = | ~ | Primo, ostendit quae sint principia | What principles are
                        - 1.18.4 = | quid quidem igitur | ostendit convenientiam et differentiam inter principia et non principia | Agreement and difference of principles and what are not principles
                      - 1.18.2 1.18.5 | sunt autem quibus | secundo, principia ad invicem | Principles distinguished from one another
                        - 1.18.5 = | ~ | et primo, principia propria a communibus | Proper principles distinguished from common
                          - 1.18.5 1.18.6 | ~ | in prima, dividit principia propria et communia | Division of proper and common principles
                            - 1.18.6 = | ~ | Primo, ponit divisionem | The division stated
                            - 1.18.7 = | propria principia | exemplificat de utrisque | Examples of proper and common principles
                            - 1.18.8 = | sufficiens autem est | ostendit quomodo praemissis principiis scientiae demonstrativae utantur | Use of proper and common principles in the demonstrative sciences
                              - 1.18.8 = | ~ | Et primo quidem de communibus | Use of common principles
                              - 1.18.9 = | sunt autem propria | ostendit qualiter demonstrativae scientiae utantur propriis principiis | Use of proper principles
                          - 1.18.5 1.18.10 | quasdam tamen scientias | in secunda, manifestat quoddam quod poterat esse dubium | A doubt cleared: sciences that pass over some principles
                        - 1.18.5 1.19.1 | non est autem suppositio | secundo, communia ad invicem | Common principles distinguished from one another
                          - 1.19.1 = | ~ | in prima, ponit distinctionem communium principiorum ad invicem | Distinction of the common principles
                            - 1.19.1 1.19.2 | ~ | primo, distinguit communes animi conceptiones a petitionibus, sive suppositionibus | Common conceptions distinguished from postulates and suppositions
                            - 1.19.1 1.19.4 | quaecunque quidem igitur | secundo, petitiones et suppositiones ad invicem | Postulates and suppositions distinguished from each other
                          - 1.19.1 1.19.5 | termini igitur non | in secunda, ostendit differentiam definitionis a quodam genere principiorum communium | Definitions distinguished from suppositions
                            - 1.19.5 = | ~ | distinguit definitiones a suppositionibus per duas rationes | Definitions as not saying that anything is or is not | the two reasons are made parts, not a listed series, because Aquinas divides the first ("Circa primum duo facit")
                              - 1.19.5 = | ~ | primo, ponit rationem | The reason: terms are only understood, not supposed
                              - 1.19.6 = | neque geometra | excludit quamdam dubitationem | Removal of a doubt: the geometer's lines as no false supposition
                            - 1.19.5 1.19.7 | amplius petitio | quarum secunda incipit | Definitions as neither universal nor particular
                          - 1.19.1 1.19.8 | species quidem igitur | in tertia, excludit quemdam errorem | Refutation of the error that Ideas are needed for demonstration
                    B 1.18.2 1.20.1 | non contingere autem | secundo, ostendit qualiter ad huiusmodi principia se habeant demonstrativae scientiae | The demonstrative sciences in relation to common and proper principles
                      B 1.20.1 = | ~ | in prima, ostendit qualiter se habeant demonstrativae scientiae circa communia | The sciences in relation to common principles
                        - 1.20.1 1.20.2 | ~ | primo, ostendit qualiter se habeant demonstrativae scientiae circa prima principia inter communia | The sciences in relation to the first of the common principles
                          - 1.20.1 1.20.2 | ~ | primo, ostendit quomodo se habeant demonstrativae scientiae circa hoc principium, quod, non contingit simul affirmare et negare | The principle that one cannot affirm and deny at once
                          - 1.20.1 1.20.3 | omne autem affirmare | secundo, quomodo se habeant circa istud principium, de quolibet est affirmatio vel negatio vera | The principle that of anything the affirmation or the negation is true
                        - 1.20.1 1.20.4 | communicant autem omnes scientiae | secundo, quomodo se habeant communiter circa omnia principia communia | The sciences in relation to all the common principles
                          - 1.20.4 = | ~ | Primo, dicit quod omnes scientiae in communibus principiis communicant hoc modo, quod omnes utuntur eis | All sciences as sharing the common principles by using them
                          - 1.20.5 = | et dialectica de omnibus | ostendit quod quaedam scientiae utuntur principiis communibus alio modo quam dictum est | Dialectic and first philosophy as treating the common principles otherwise
                      B 1.20.1 1.21.1 | si autem idem est interrogatio | in secunda, qualiter se habeant circa propria | The sciences in relation to proper principles
                        B 1.21.1 = | ~ | in prima, ostendit quod in qualibet scientia sunt propriae interrogationes, responsiones et disputationes | Proper questions, answers, and disputations in each science
                          - 1.21.1 1.21.2 | ~ | primo, ostendit quod in qualibet scientia sunt propriae interrogationes | Proper questions in each science
                            - 1.21.1 1.21.2 | ~ | primo, ostendit quod in qualibet scientia sunt interrogationes propriae | That each science has its proper questions
                            - 1.21.1 1.21.4 | sed ex quibus aut demonstratur | secundo, quae sunt illae | Which questions are proper
                              - 1.21.4 = | ~ | Et primo, in quantum assumuntur ut propositiones | Proper questions as premises
                              - 1.21.4 1.21.5 | et de his quidem | secundo, in quantum sumuntur ut conclusiones | Proper questions as conclusions
                          - 1.21.1 1.21.6 | neque omnem interrogationem utique | secundo, ostendit quod in qualibet scientia sunt propriae responsiones et disputationes | Proper answers and disputations in each science
                            - 1.21.6 = | ~ | Et primo quod sint propriae responsiones | Proper answers
                            - 1.21.6 1.21.7 | si autem disputat | secundo, quod sint propriae disputationes | Proper disputations
                        B 1.21.1 1.22.1 | quoniam autem sunt geometricae | in secunda, ostendit quomodo in qualibet scientia sunt propriae deceptiones | Proper deceptions in each science
                          - 1.22.1 1.22.2 | ~ | in prima, movet quasdam quaestiones | Questions about deceptions proper to a science
                            A 1.22.2 = | ~ | Ponit ergo primo tres quaestiones, quarum prima est | First question
                            A 1.22.2 = | et secundum unamquamque | Secundam quaestionem ponit | Second question
                            A 1.22.2 = | et utrum secundum ignorantiam | Tertiam quaestionem ponit | Third question
                          - 1.22.1 1.22.3 | secundum geometriam vero | in secunda, solvit | Solutions to the questions about deceptions
                            - 1.22.3 = | ~ | et primo, solvit primam | Solution to the first question: questions not geometrical
                            - 1.22.3 1.22.4 | de geometria autem | secundo, secundam | Solution to the second question: questions from ignorance of geometry
                            - 1.22.3 1.22.5 | in doctrinis autem | tertio, tertiam | Solution to the third question: deceiving syllogisms in the demonstrative sciences
                              - 1.22.5 = | ~ | primo, ostendit quod in demonstrativis scientiis non sit paralogismus in dictione | No paralogism in diction in the demonstrative sciences
                              - 1.22.5 1.22.6 | non oportet autem | secundo, quod non sit paralogismus extra dictionem | No paralogism outside diction in the demonstrative sciences
                                - 1.22.6 = | ~ | primo ostendit qualiter ferenda esset instantia in demonstrativis | How an objection is to be brought in the demonstrative sciences
                                - 1.22.6 1.22.7 | contingit autem quosdam | secundo, ostendit quod in eis non potest esse paralogismus secundum fallaciam extra dictionem | No deception by the fallacy of the consequent
                                  - 1.22.7 1.22.8 | ~ | primo, ostendit qualiter fiat paralogismus secundum fallaciam consequentis | How the paralogism of the consequent arises
                                  - 1.22.7 1.22.9 | aliquando quidem | secundo, quod ex hoc modo non accidit deceptio in demonstrativis | No deception from it in the demonstrative sciences
                                    - 1.22.9 = | ~ | primo, manifestat quod ex hoc modo syllogizandi non semper accidit deceptio | Deception as not always following from this way of syllogizing
                                    - 1.22.10 = | si autem esset impossibile | ostendit quod in demonstrativis scientiis contingit praedicto modo syllogizari absque deceptione | Syllogizing this way without deception in the demonstrative sciences
                                      A 1.22.10 = | ~ | Primo sic | First argument
                                      A 1.22.11 = | convertuntur autem magis | Secundam rationem ponit | Second argument
                                      A 1.22.12 = | augentur autem | Tertiam rationem ponit | Third argument
                B 1.13.1 1.23.1 | sed quia differt et propter quid | in secunda, ex quibus procedat demonstratio quia | The premises of demonstration _quia_
                  B 1.23.1 = | ~ | primo, ostendit differentiam utriusque in eadem scientia | Demonstration _quia_ and _propter quid_ in the same science
                    - 1.23.1 1.23.2 | ~ | primo, ponit duplicem differentiam utriusque demonstrationis in eadem scientia | The twofold difference in the same science
                      A 1.23.3 = | ~ | Uno igitur modo differt scire quia ab hoc quod est scire propter quid | First difference
                      A 1.23.4 = | ~ | Alio modo differunt | Second difference
                    - 1.23.1 1.23.5 | ut quod prope sint planetae | secundo, manifestat per exempla | Examples of the difference
                      - 1.23.5 1.23.6 | ~ | in prima, ponit exempla de demonstratione quia, quae est per effectum | Demonstration _quia_ through the effect
                        - 1.23.5 1.23.6 | ~ | in prima, ponit exempla de syllogismo qui fit per effectum convertibilem | Through a convertible effect
                          - 1.23.5 1.23.6 | ~ | Prima dividitur in duas partes secundum duo exempla quae ponit | First example: the planets as near because they do not twinkle
                            - 1.23.5 1.23.6 | ~ | primo, ponit exemplum de demonstratione quia, quae est per effectum | The example as demonstration _quia_
                            - 1.23.5 1.23.7 | contingit autem | secundo, docet quomodo posset converti in demonstrationem propter quid | The example converted into demonstration _propter quid_
                          - 1.23.5 1.23.8 | item sic lunam | secunda pars incipit | Second example: the moon as spherical from its waxing
                        - 1.23.5 1.23.9 | in quibus autem media | in secunda, de syllogismo qui fit per effectum non convertibilem | Through an effect not convertible
                      - 1.23.5 1.24.1 | amplius in quibus medium | in secunda, de demonstratione quia, quae est per causam mediatam | Demonstration _quia_ through a remote cause
                        - 1.24.1 = | ~ | primo, manifestat propositum | Demonstration through a middle placed outside
                          - 1.24.1 = | ~ | primo, proponit intentum | The thesis: demonstration _quia_ through a middle placed outside
                          - 1.24.1 1.24.3 | ut quare non respirat | secundo, manifestat per exemplum | Example: why a wall does not breathe
                          - 1.24.1 1.24.4 | syllogismus autem | tertio, ordinat in forma syllogistica | The example in syllogistic form
                        - 1.24.1 1.24.5 | comparantur autem | secundo, ostendit qualiter in huiusmodi demonstrationibus media se habeant ad conclusiones | How such middles stand to the conclusions
                    - 1.24.6 = | secundum quidem | epilogat quod dixerat | Summary of the differences in the same science | not in the division at 1.23.1; a "Deinde cum dicit" part, made a third sibling
                  B 1.23.1 1.25.1 | alio autem modo | secundo, in diversis | Demonstration _quia_ and _propter quid_ in diverse sciences
                    - 1.25.1 = | ~ | Primo, proponit intentum | The thesis: _quia_ to one science, _propter quid_ to another
                    - 1.25.1 1.25.2 | huiusmodi autem sunt | manifestat propositum | The thesis made manifest
                      - 1.25.1 1.25.2 | ~ | primo, manifestat propositum in scientiis, quarum una est sub altera | In sciences one under another
                        - 1.25.1 1.25.2 | ~ | primo, ostendit qualiter se habeant scientiae ad invicem, quarum una est sub altera | How such sciences stand to one another
                          - 1.25.1 1.25.2 | ~ | primo, ostendit quomodo praedictae scientiae se habeant ad invicem secundum ordinem | Order of the subalternate sciences: one under another
                          - 1.25.1 1.25.3 | fere autem univocae | secundo, ostendit qualiter se habeant ad invicem secundum convenientiam | Agreement of the subalternate sciences: almost univocal
                        - 1.25.1 1.25.4 | hoc enim ipsum | secundo, ostendit quomodo in praedictis scientiis ad unam earum pertinet quia, et ad aliam propter quid | _Quia_ to one, _propter quid_ to the other
                          - 1.25.4 = | ~ | primo, ostendit quomodo scientiae, quae sub se continent alias, habent dicere propter quid | The higher science as giving the _propter quid_
                          - 1.25.4 1.25.5 | habet autem se | secundo, quomodo scientiae, quae sub eis continentur, habent dicere propter quid respectu aliarum scientiarum | The lower science as giving the _propter quid_ with respect to another
                      - 1.25.1 1.25.6 | multae autem non sibi | secundo, in scientiis, quarum una non est sub altera | In sciences not one under another
          B 1.4.1 1.26.1 | figurarum autem magis faciens scire | tertio, determinat de forma ipsius, ostendendo in qua figura praecipue fiat | The form of the demonstration
            - 1.26.1 1.26.2 | ~ | ostendens in qua figura praecipue fiat syllogismus demonstrativus | The first figure as most productive of knowledge
              A 1.26.2 = | ~ | Primum ostendit tribus rationibus, quarum prima talis est | First argument
              A 1.26.3 = | postea ipsius quod quid est | Secundam rationem ponit | Second argument
              A 1.26.4 = | amplius haec quidem | Tertiam rationem ponit | Third argument
            - 1.26.1 1.26.5 | sicut autem esse a in b | ostendit in secunda parte quomodo contingit propositionem negativam esse immediatam | How a negative proposition can be immediate
              - 1.26.5 = | ~ | Primo, proponit intentum | The thesis that a negative can be immediate
              - 1.26.6 = | cum igitur aut a quidem | manifestat propositum | The thesis made manifest
                - 1.26.6 = | ~ | primo, ostendit quomodo propositio negativa sit mediata | When a negative proposition is mediate
                  - 1.26.6 = | ~ | primo, manifestat propositum | Mediate negatives: a term contained in some whole
                  - 1.26.6 1.26.7 | quod autem contingit b non esse | secundo, ostendit quoddam quod supposuerat | Proof of what was supposed: from the coordinations of the categories
                - 1.26.6 1.26.8 | si vero neutrum | secundo, quomodo sit immediata | When a negative proposition is immediate
        B 1.4.1 1.27.1 | ignorantia autem secundum negationem | in secunda, ostendit quomodo etiam in nobis per syllogismum acquiritur aliqua ignorantia | Ignorance and error in the demonstrative sciences
          - 1.27.1 1.27.2 | ~ | primo enim ostendit qualis ignorantia per syllogismum induci possit | The kinds of ignorance: of negation and of disposition
          B 1.27.1 1.27.5 | simplicis quidem igitur opinionis | secundo, ostendit modum, quo talis syllogismus procedit | How ignorance is caused
            B 1.27.5 = | ~ | Et primo quomodo causatur ignorantia, quae est per syllogismum | Ignorance caused by syllogism
              B 1.27.5 = | ~ | primo, ostendit quomodo causetur ignorantia per syllogismum in primis et immediatis | Ignorance by syllogism in immediate propositions
                B 1.27.5 1.27.6 | ~ | primo, ostendit quomodo causetur ignorantia, qua existimatur esse quod non est | Ignorance by which what is not is thought to be
                  - 1.27.5 1.27.6 | ~ | primo, proponit modum, quo praedicta ignorantia communiter causatur | The common way it is caused
                  - 1.27.5 1.27.7 | contingit quidem | secundo, assignat diversitates circa hoc contingentes | Variations by the falsity of the premises
                    - 1.27.7 1.27.8 | ~ | primo, ostendit quomodo huiusmodi syllogismus procedat ex duabus falsis | From two false premises
                      - 1.27.7 1.27.8 | ~ | Primo ergo ostendit quomodo huiusmodi syllogismus procedat ex duabus falsis contrariis veris | Both premises false as contrary to the true
                      - 1.27.7 1.27.9 | potest autem sic se habere | secundo, quomodo accipitur contradictio | Both premises false as contradictory to the true
                    - 1.27.7 1.27.10 | sed alteram contingit | secundo, quomodo procedat ex altera falsa | From one false premise
                  - 1.27.5 1.27.12 | ipsius quidem igitur esse | tertio, respondet tacitae quaestioni | Answer to a tacit question: such deception in the first figure only
                B 1.27.5 1.28.1 | quae vero ipsius non esse | secundo, quomodo causetur ignorantia, qua existimatur non esse quod est | Ignorance by which what is is thought not to be
                  - 1.28.1 = | ~ | Et primo, in prima figura | In the first figure
                    - 1.28.1 = | ~ | Primo, ostendit de quo est intentio | The intention: in how many ways in the first figure
                    - 1.28.1 1.28.2 | contingit quidem | prosequitur propositum | The ways pursued
                      - 1.28.1 1.28.2 | ~ | Et primo, ostendit quomodo fiat talis syllogismus in prima figura ex duabus falsis | From two false premises
                      - 1.28.1 1.28.3 | contingit autem et altera | secundo, quomodo fiat ex altera vera et altera falsa | From one true and one false premise
                        - 1.28.3 = | ~ | Et primo ostendit quomodo possit esse maior vera et minor falsa | Major true, minor false
                        - 1.28.3 1.28.4 | sed et eam quae est | secundo, quomodo contingit e converso | Minor true, major false
                  - 1.28.1 1.28.5 | sed in media figura | secundo, in secunda | In the second figure
                    - 1.28.5 = | ~ | Et primo, quando utraque est falsa | Both premises false
                    - 1.28.5 1.28.6 | similiter autem et alteram esse falsam | secundo, quando altera tantum | One premise false
                      - 1.28.6 = | ~ | Et primo in secundo modo secundae figurae | In the second mood of the second figure
                      - 1.28.6 1.28.7 | similiter autem fit transposito | secundo in primo | In the first mood of the second figure
              B 1.27.5 1.29.1 | in his autem quae non individua | secundo, quomodo causetur in his, quae non sunt prima et immediata | Ignorance by syllogism in mediate propositions
                - 1.29.1 1.29.2 | ~ | Et primo, quomodo concludatur propositio negativa falsa, quae opponitur affirmativae verae | False negative conclusions
                  - 1.29.1 1.29.2 | ~ | primo, ostendit quomodo hoc fiat in prima figura | In the first figure
                    - 1.29.1 1.29.2 | ~ | primo, ostendit quomodo fit syllogismus ignorantiae in propositionibus mediatis, per medium proprium | Through the proper middle
                    - 1.29.1 1.29.3 | similiter autem est, et si ex alia ordinatione | secundo, quomodo fit per medium quidem non proprium, sed tamen similem habitudinem habens ad terminos | Through a middle not proper but like the proper
                    - 1.29.1 1.29.4 | si vero non per proprium medium | tertio, ostendit quomodo fit praedictus syllogismus per medium extraneum | Through an extraneous middle
                  - 1.29.1 1.29.5 | sed per mediam figuram | secundo, in secunda | In the second figure
                - 1.29.1 1.29.6 | si vero sit affirmativus | secundo, quomodo concludatur affirmativa falsa, quae opponitur negativae verae | False affirmative conclusions
                  - 1.29.6 = | ~ | Et primo, quando fit per proprium medium | Through the proper middle
                  - 1.29.6 1.29.7 | similiter autem et si ex alia | secundo quando fit per medium simile proprio | Through a middle like the proper
                  - 1.29.6 1.29.8 | cum vero fit per non proprium | tertio, quando fit per medium extraneum | Through an extraneous middle
            B 1.27.5 1.30.1 | manifestum est autem | secundo, quomodo proveniat ignorantia homini sine syllogismo | Ignorance without syllogism
              - 1.30.1 1.30.2 | ~ | Et primo, ostendit in quibus habeatur talis ignorantia ex necessitate | Ignorance of necessity where a sense is lacking
              - 1.30.1 1.30.4 | siquidem addiscimus | secundo, probat propositum | Proof: all learning by demonstration or induction, and induction from sense
      B 1.4.1 1.31.1 | est autem omnis syllogismus per tres terminos | in secunda, ostendit quod non sit in demonstrationibus in infinitum procedere | Proof that demonstrations cannot proceed infinitely
        B 1.31.1 = | ~ | Et primo, movet quaestionem | The question raised
          - 1.31.1 1.31.2 | ~ | primo, praemittit quaedam, quae sunt necessaria ad intellectum quaestionis | Things needed to understand the question
            - 1.31.1 1.31.2 | ~ | primo, praemittit de forma syllogistica, quam oportet in demonstrationibus observare | The syllogistic form to be kept in demonstrations
              A 1.31.2 = | ~ | Quorum primum est commune omni syllogismo | First point
              A 1.31.2 = | ~ | Secundum autem pertinet ad syllogismum affirmativum | Second point
              A 1.31.2 = | ~ | Tertium est quod pertinet ad syllogismum negativum | Third point
            - 1.31.1 1.31.3 | manifestum igitur est quod principia | secundo, resumit qualis debeat esse demonstrationis materia | The matter of demonstration recalled
              - 1.31.3 = | ~ | primo enim proponit demonstrationis materiam | The matter of demonstration: principles and suppositions
              - 1.31.3 1.31.4 | secundum quidem igitur opinationem | secundo, ostendit differentiam huius materiae ad materiam syllogismi dialectici | Difference from the matter of the dialectical syllogism
              - 1.31.3 1.31.5 | habet autem sic se | tertio, differentiam positam manifestat | The difference made manifest: predication per se and accidental
          - 1.31.1 1.31.6 | sit igitur c huiusmodi | secundo, movet quaestionem | The questions raised
            - 1.31.6 1.31.7 | ~ | primo, movet quaestiones in quibus locum habent | Where the questions have place
              - 1.31.6 1.31.7 | ~ | primo, movet quaestiones in demonstrationibus affirmativis | The questions in affirmative demonstrations
                - 1.31.6 1.31.7 | ~ | primo, movet quaestiones | The questions on the three terms
                  A 1.31.7 = | ~ | Et primo, movet quaestionem ex parte maioris extremitatis | First question
                  A 1.31.8 = | et iterum si de a quidem | movet quaestionem ex parte minoris termini | Second question
                  A 1.31.10 = | amplius media | movet tertiam quaestionem ex parte medii termini | Third question
                - 1.31.6 1.31.11 | est autem hoc intendere | secundo, ostendit ad quid huiusmodi quaestiones pertineant | What the questions bear on: demonstrations
              - 1.31.6 1.31.12 | similiter autem dico et in privativis | secundo, ostendit quod hae quaestiones similiter locum habent in demonstrationibus negativis | The questions in negative demonstrations
            - 1.31.6 1.31.13 | sed in convertentibus | secundo, ostendit in quibus locum non habent | Where the questions have no place: convertible terms
        B 1.31.1 1.32.1 | quod quidem igitur non contingit media | secundo, determinat eam | The question determined
          B 1.32.1 = | ~ | In prima parte, ostendit quod quarumdam dubitationum solutio reducitur ad solutionem aliarum | Reduction of some questions to others
            - 1.32.1 1.32.2 | ~ | primo enim ostendit quod dubitatio, quae potest esse circa media, reducitur ad dubitationem, quae movetur de extremis | The question of middles reduced to that of extremes
              - 1.32.1 1.32.2 | ~ | primo, proponit quod intendit | The thesis: no infinite middles if the extremes stop
              - 1.32.1 1.32.3 | si enim a praedicante | secundo, probat propositum | Proof of the thesis
              - 1.32.1 1.32.4 | nec si aliquis dicat | tertio, excludit quamdam obviationem | Refutation of an objection
            - 1.32.1 1.32.6 | manifestum est autem in privativis | secundo, ostendit quod dubitatio, quae est circa negativas demonstrationes, reducitur ad dubitationem, quae est de affirmativis | The question of negatives reduced to that of affirmatives
              - 1.32.6 = | ~ | primo, proponit quod intendit | The thesis: a stop in negatives if in affirmatives
              - 1.32.6 1.32.7 | tripliciter enim demonstratur | secundo, probat propositum | Proof of the thesis
                - 1.32.7 = | ~ | Et primo in prima figura | In the first figure
                - 1.32.7 1.32.8 | iterum sit b quidem | secundo in secunda | In the second figure
                - 1.32.7 1.32.9 | tertius autem est | tertio in tertia | In the third figure
              - 1.32.6 1.32.10 | manifestum est autem | tertio, excludit quamdam obviationem | Refutation of an objection: proof through different figures
          B 1.32.1 1.33.1 | quod autem in illis, si logice | In secunda, solvit dubitationem quantum ad illa, in quibus per se et principaliter difficultas consistit | The principal question: a stop upward and downward in affirmatives
            B 1.33.1 = | ~ | in prima parte, ostendit propositum logice | Logical proof
              - 1.33.1 1.33.2 | ~ | in prima, ostendit quod non sit procedere in infinitum in praedicatis, quae praedicantur in eo quod quid | No infinite process in predicates of what a thing is
              - 1.33.1 1.33.3 | universaliter autem sic dicimus | in secunda, ostendit quod non sit procedere in infinitum universaliter in praedicatis affirmativis | No infinite process in affirmative predicates universally
                - 1.33.3 = | ~ | primo, quaedam praemittit, quae sunt necessaria ad propositum ostendendum | Preliminaries on the kinds of predicates
                  - 1.33.3 = | ~ | primo, distinguit praedicata per accidens a praedicatis per se | Accidental and per se predicates distinguished
                  - 1.33.3 1.33.6 | quare autem in eo quod quid est | secundo, distinguit praedicata per se ad invicem | Per se predicates distinguished from one another
                    - 1.33.6 = | ~ | primo, distinguit praedicata ad invicem secundum diversa genera | Predicates distinguished by the categories
                    - 1.33.6 1.33.7 | amplius substantiam quidem | secundo, ostendit differentiam praedicatorum | Difference of substantial and accidental predicates
                      - 1.33.7 = | ~ | primo, proponit differentiam | The difference stated
                      - 1.33.7 1.33.8 | ut de homine et albo | secundo, manifestat per exempla | Examples: man as white and man as animal
                      - 1.33.7 1.33.9 | species enim gaudeant | tertio, excludit quamdam obviationem | Refutation of an objection from the Platonic Ideas
                - 1.33.3 1.34.1 | amplius si non est | secundo, ostendit propositum | Proof of no infinite process in predicates
                  - 1.34.1 = | ~ | Et dividitur haec pars in partes duas, secundum duos modos quibus ostendit propositum | First way of proof
                    - 1.34.1 1.34.2 | ~ | primo, ostendit quod non est procedere in infinitum in praedicatis per modum circulationis | No infinite process by circular predication
                      - 1.34.1 1.34.2 | ~ | primo, praemissis suppositis, addit quaedam adhuc necessaria ad propositum ostendendum | Further suppositions added
                      - 1.34.1 1.34.3 | impossibile est aeque praedicari | secundo, ex his et aliis praemissis concludit propositum | The thesis concluded: no mutual predication
                      - 1.34.1 1.34.4 | aut enim sicut substantia | tertio, probat | Proof that there is no mutual predication
                        - 1.34.4 = | ~ | et primo, in praedicatis essentialibus | In essential predicates
                          - 1.34.4 = | ~ | primo, ponit quamdam divisionem essentialium praedicatorum | Division of essential predicates: genus and difference
                          - 1.34.4 1.34.5 | haec autem ostensa | secundo, resumit quoddam, quod supra probatum est | Essential predicates as finite, recalled
                          - 1.34.4 1.34.6 | si quidem igitur genera | tertio, probat propositum | No circular predication of essential predicates
                        - 1.34.4 1.34.7 | verum etiam ipsius qualis | secundo, in accidentalibus | In accidental predicates
                    - 1.34.1 1.34.8 | sed utique quod neque in sursum | secundo, quod non procedatur in infinitum in eis secundum rectitudinem in sursum neque in deorsum | No infinite process upward or downward
                      - 1.34.8 1.34.9 | ~ | primo resumit quaedam supra posita | Suppositions recalled
                        A 1.34.9 = | ~ | primo resumit quod de unoquoque possunt aliqua praedicari | First supposition
                        A 1.34.9 = | ~ | Secundo, resumit quod haec, scilicet substantialia praedicata, sunt finita | Second supposition
                        A 1.34.9 = | ~ | Tertio, resumit quod genera praedicamentorum sunt finita | Third supposition
                        A 1.34.9 = | ~ | Quarto, resumit quod | Fourth supposition
                        A 1.34.9 = | ~ | Quinto, resumit ut non dicamus | Fifth supposition
                      - 1.34.8 1.34.10 | neque in sursum ergo | secundo ex his probat intentum | The thesis proved from the suppositions
                  - 1.34.1 1.34.11 | adhuc autem alius | Secunda pars incipit | Second way of proof: otherwise everything would be demonstrable
            B 1.33.1 1.35.1 | analytice autem manifestum | in secunda, ostendit idem analytice | Analytic proof
              B 1.35.1 1.35.2 | ~ | in prima ostendit principale propositum | The principal thesis proved analytically
                - 1.35.1 1.35.2 | ~ | primo, proponit quod intendit | The thesis: the analytic way as shorter
                - 1.35.1 1.35.3 | demonstratio quidem enim | secundo, probat propositum | Proof of the thesis
                  - 1.35.3 = | ~ | primo, proponit qua praedicatione analytica, id est demonstrativa scientia, utatur, quia praedicatione per se | Demonstration as using per se predication
                  - 1.35.3 1.35.4 | per seipsa vero | secundo, resumit quot sunt modi talis praedicationis | The two modes of per se predication recalled
                  - 1.35.3 1.35.5 | horum autem neutra contingunt | tertio, ostendit quod in nullo modo praedicationis per se possit procedi in infinitum | No infinite process in either mode of per se predication
                    - 1.35.5 1.35.6 | ~ | primo, ostendit quod necessarium est esse statum in utroque modo praedicationis per se, tam in sursum quam in deorsum | A stop upward and downward in both modes
                      - 1.35.5 1.35.6 | ~ | primo, ostendit propositum in secundo modo dicendi per se | In the second mode of per se
                        A 1.35.6 = | ~ | Circa quarum primam sic procedit | First argument
                        A 1.35.7 = | at vero necesse est omnia | Secundam rationem ponit | Second argument
                      - 1.35.5 1.35.8 | neque etiam quaecunque | secundo, in primo modo | In the first mode of per se
                    - 1.35.5 1.35.9 | si autem sic est | secundo, concludit quod non possit esse infinitum in mediis | Conclusion: no infinite middles
                    - 1.35.5 1.35.10 | si vero hoc | tertio, concludit quod non potest procedi in infinitum in demonstrationibus | Conclusion: no infinite process in demonstrations
              B 1.35.1 1.36.1 | monstratis autem his manifestum | in secunda infert quaedam corollaria ex dictis | Corollaries
                - 1.36.1 1.36.2 | ~ | primo, ostendit quod necesse est accipere aliquas primas propositiones | The need to reach first propositions
                  - 1.36.1 1.36.2 | ~ | primo, ostendit quod necesse est devenire ad aliquod primum, quando unum de pluribus praedicatur | When one is predicated of several
                    - 1.36.1 1.36.2 | ~ | primo, proponit intentum | The thesis: no infinite series of common terms
                    - 1.36.1 1.36.3 | ut scaleno | secundo, manifestat propositum | Example: scalene and isosceles
                    - 1.36.1 1.36.4 | sit autem b | tertio, probat | Proof of the thesis
                    - 1.36.1 1.36.6 | in eodem quidem genere | quarto, excludit quamdam obviationem | Refutation of an objection
                  - 1.36.1 1.36.7 | manifestum autem | secundo, quando unum praedicatur de uno | When one is predicated of one
                    - 1.36.7 = | ~ | Et primo, in affirmativis | In affirmatives
                    - 1.36.7 1.36.8 | similiter autem et si a | secundo, in negativis | In negatives
                - 1.36.1 1.36.9 | cum autem oportet demonstrare | secundo, quomodo illis primis sit utendum in demonstrationibus | How the first propositions are used in demonstrating
                  - 1.36.9 1.36.10 | ~ | Et primo, in demonstrationibus affirmativis | In affirmative demonstrations
                    - 1.36.9 1.36.10 | ~ | primo, ostendit qualiter oporteat sumere propositiones primas et immediatas in demonstrationibus | How first and immediate propositions are taken
                    - 1.36.9 1.36.11 | et quemadmodum in aliis | secundo, ostendit quomodo huiusmodi propositiones se habeant ad demonstrationes | The immediate proposition as a principle of demonstration
                    - 1.36.9 1.36.12 | in ostensivis quidem igitur | tertio, epilogat | Summary: the middle never falls outside
                  - 1.36.9 1.36.13 | in privativis autem | secundo, in negativis | In negative demonstrations
                    - 1.36.13 = | ~ | Et primo, in prima figura | In the first figure
                    - 1.36.13 1.36.14 | si vero oporteat monstrare | secundo, in secunda | In the second figure
                    - 1.36.13 1.36.15 | in tertio autem modo | tertio, in tertia | In the third figure
    B 1.4.1 1.37.1 | cum autem demonstratio sit alia quidem universalis | in secunda, comparando demonstrationem demonstrationi | Comparison of demonstrations and sciences
      B 1.37.1 = | ~ | in prima, agit de comparatione demonstrationis | Comparison of demonstrations
        - 1.37.1 1.37.2 | ~ | primo, movet dubitationem de comparatione demonstrationum | The doubt which demonstration is better
        - 1.37.1 1.37.3 | primo quidem igitur | secundo, dicit quo ordine sit procedendum | The order of proceeding
        B 1.37.1 1.37.4 | videbitur quidem igitur | tertio, prosequitur dubitationes motas | The three comparisons of demonstrations pursued
          B 1.37.4 = | ~ | Et primo, de comparatione demonstrationis particularis et universalis | Universal and particular demonstration compared
            - 1.37.4 1.37.5 | ~ | primo, proponit rationes ad ostendendum quod particularis demonstratio sit potior quam universalis | Arguments that particular demonstration is better
              A 1.37.5 = | ~ | Et prima ratio talis est | First argument
              A 1.37.6 = | amplius si universale quidem | Universale non est aliquid praeter singularis | Second argument
              A 1.37.6 = | ~ | Demonstratio autem universalis facit opinionem, ex ipso modo suae demonstrationis | Third argument
            - 1.37.4 1.37.7 | aut primum quidem | secundo, solvit eas | Solutions to the arguments for particular demonstration
              A 1.37.7 = | ~ | Et primo primam | First solution
              A 1.37.8 = | amplius si quidem sit quaedam | Secundam rationem solvit | Second solution
              A 1.37.9 = | amplius neque una necessitas | Tertiam rationem solvit | Third solution
            - 1.37.4 1.38.1 | amplius si demonstratio | tertio, ponit rationes in contrarium | Arguments that universal demonstration is better
              A 1.38.2 = | ~ | Prima ergo ratio talis est | First argument
              A 1.38.3 = | amplius usque ad hoc | Secundam rationem ponit | Second argument
              A 1.38.4 = | amplius quantocumque | Tertiam rationem ponit | Third argument
              A 1.38.5 = | amplius si magis praeponenda | Quartam rationem ponit | Fourth argument
              A 1.38.6 = | amplius autem et sic | Quintam rationem ponit | Fifth argument
              A 1.38.7 = | maxime autem manifestum est | Sextam rationem ponit | Sixth argument
              A 1.38.8 = | et universalis quidem | Septimam rationem ponit | Seventh argument
          B 1.37.4 1.39.1 | quod autem affirmativa | secundo, de comparatione affirmativae et negativae | Affirmative demonstration as better than negative
            A 1.39.2 = | ~ | In quarum prima hoc praesupponit | First argument
            A 1.39.6 = | amplius quoniam ostensum est | Secundam rationem ponit | Second argument
            A 1.39.7 = | amplius iuxta hoc | Tertiam rationem ponit | Third argument
            A 1.39.8 = | amplius si principium syllogismi | Quartam rationem ponit | Fourth argument
            A 1.39.9 = | adhuc et principalior | Quintam rationem ponit | Fifth argument
          B 1.37.4 1.40.1 | quoniam autem categorica | tertio, de comparatione ostensivae et ducentis ad impossibile | Ostensive demonstration as better than demonstration leading to the impossible
            - 1.40.1 = | ~ | primo, proponit quod intendit | The thesis: ostensive demonstration as better
            - 1.40.1 1.40.2 | oportet autem scire | secundo, praemittit quaedam necessaria ad propositum ostendendum | Preliminaries: the two demonstrations compared
              - 1.40.2 = | ~ | primo, ostendit quae sit demonstratio negativa | What negative demonstration is
              - 1.40.2 1.40.3 | quae vero ad impossibile | secundo, ostendit quae sit demonstratio ducens ad impossibile | What demonstration leading to the impossible is
              - 1.40.2 1.40.4 | termini igitur | tertio, concludit comparationem unius ad alteram | Agreement and difference of the two demonstrations
            - 1.40.1 1.40.5 | natura autem prior | tertio, probat propositum | Proof of the thesis
      B 1.37.1 1.41.1 | certior autem scientia est | in secunda, de comparatione scientiae | Comparison of sciences
        B 1.41.1 = | ~ | in prima parte comparat scientiam ad scientiam | Science compared with science
          - 1.41.1 1.41.2 | ~ | primo, comparat scientiam ad scientiam secundum certitudinem | Sciences compared by certitude
            A 1.41.2 = | ~ | Primum modum ponit | First way
            A 1.41.3 = | ~ | Secundum modum ponit | Second way
            A 1.41.4 = | ~ | Tertium modum ponit | Third way
          B 1.41.1 1.41.6 | una scientia autem | secundo, secundum unitatem et pluralitatem | Sciences compared by unity and plurality
            B 1.41.6 = | ~ | primo enim ostendit unitatem et diversitatem esse in scientiis et secundum subiectum et principia | Unity and diversity of sciences from subject and principles
              - 1.41.6 1.41.7 | ~ | primo, ostendit quid faciat ad unitatem vel diversitatem scientiae | What makes a science one or diverse
                - 1.41.6 1.41.7 | ~ | primo, ostendit quid faciat unitatem scientiae | What makes a science one
                  - 1.41.6 1.41.7 | ~ | primo enim ponit quod unitas scientiae consideratur ex unitate generis subiecti | Unity of science from one subject genus
                  - 1.41.6 1.41.8 | quaecunque ex primis | secundo, ostendit quale sit genus, quod potest esse subiectum scientiae | What genus can be the subject of a science
                    A 1.41.8 = | ~ | Quarum unam ponit dicens | First condition
                    A 1.41.9 = | ~ | Secundam conditionem ponit | Second condition
                - 1.41.6 1.41.10 | altera autem scientia | secundo, quid faciat scientiarum diversitatem | What makes sciences diverse
                  - 1.41.10 = | ~ | Et primo, ponit hanc rationem | Diversity of sciences from diversity of principles
                  - 1.41.10 1.41.13 | huiusmodi autem signum | secundo, manifestat eam | A sign of diversity from principles
              - 1.41.6 1.41.14 | plures autem demonstrationes | secundo, ostendit quoddam necessarium ad cognoscendum quid faciat ad pluralitatem scientiarum | One conclusion demonstrated through several middles
                A 1.41.14 = | ~ | Uno quidem modo, quando ponuntur plura media in eadem coordinatione | First way
                A 1.41.15 = | ~ | Alio modo hoc contingit | Second way
            B 1.41.6 1.42.1 | eius autem quod est a fortuna | secundo, prosequitur et de subiectis et de principiis | Subjects and principles of science pursued
              B 1.42.1 = | ~ | Et primo, de subiectis de quibus est scientia | The subjects of science
                - 1.42.1 1.42.2 | ~ | primo ostendit quod scientia non est eorum quae sunt a fortuna | No science of what is by chance
                - 1.42.1 1.42.4 | neque per sensum est scire | secundo ostendit quod non est eorum quae cognoscuntur per sensum | No science of what is known by sense
                  - 1.42.4 1.42.5 | ~ | primo, ostendit quod scientia non consistit in sensu | Science as not consisting in sense
                    - 1.42.4 1.42.5 | ~ | primo, ostendit scientiam non esse per sensum | Science as not through sense
                      - 1.42.4 1.42.5 | ~ | primo, ostendit veritatem | The truth: sense of the particular, science of the universal
                      - 1.42.4 1.42.7 | sed manifestum est | secundo, excludit quorumdam errorem | Refutation of the error that science consists in sensing
                    - 1.42.4 1.42.8 | universale autem honorabile | secundo, praefert scientiam sensui | Science preferred to sense
                  - 1.42.4 1.42.10 | sunt tamen quaedam reducta | secundo, ostendit quomodo sensus ordinatur ad scientiam | How sense is ordered to science
              B 1.42.1 1.43.1 | eadem autem principia | secundo, de principiis | The principles of science: not the same for all syllogisms
                - 1.43.1 1.43.2 | ~ | Et primo, ostendit hoc logice | Logical proof
                  - 1.43.1 1.43.2 | ~ | primo, ostendit propositum per differentiam syllogismorum falsorum a veris | From the difference of false and true syllogisms
                    - 1.43.1 1.43.2 | ~ | primo, ostendit propositum | The thesis shown
                    - 1.43.1 1.43.3 | et si namque sit verum | secundo, excludit quamdam obviationem | Refutation of an objection: the true concluded from the false
                  - 1.43.1 1.43.4 | postea neque falsae | secundo, per differentiam falsorum ad invicem | From the difference of false syllogisms among themselves
                  - 1.43.1 1.43.5 | neque verorum | tertio, per differentiam syllogismorum verorum ad invicem | From the difference of true syllogisms among themselves
                    A 1.43.5 = | ~ | Quarum prima sumitur ex differentia principiorum propriorum | First argument
                    A 1.43.6 = | sed neque communium principiorum | Secunda ratio ponitur | Second argument
                    A 1.43.7 = | amplius principia non multo | Tertiam rationem ponit | Third argument
                    A 1.43.8 = | amplius principia, haec quidem | Quartam rationem ponit | Fourth argument
                - 1.43.1 1.43.9 | si vero aliter | secundo, ostendit hoc analytice | Analytic proof
                  A 1.43.9 = | ~ | Circa quarum primam dicit | First argument
                  A 1.43.10 = | at vero neque quod ex omnibus | Secundam rationem ponit | Second argument | 1.43.11 (an objection excluded) and 1.43.12 (the conclusion) belong to this argument
                  A 1.43.13 = | manifestum autem hoc est | Tertiam rationem ponit | Third argument
        B 1.41.1 1.44.1 | scibile autem et scientia differunt | in secunda, comparat scientiam ad alios modos cognoscendi | Science compared with other ways of knowing
          - 1.44.1 = | ~ | in prima, agit de comparatione scientiae ad opinionem, quae est verorum et falsorum | Science compared with opinion
            - 1.44.1 = | ~ | in prima, determinat veritatem | The truth about science and opinion
              - 1.44.1 = | ~ | primo enim, proponit differentiam esse inter scientiam et opinionem | The difference of science and opinion
              - 1.44.1 1.44.2 | quoniam quidem scientia | secundo, ostendit quid pertineat ad scientiam | What belongs to science: the universal and necessary
              - 1.44.1 1.44.3 | sunt autem quaedam vera | tertio, ostendit quid pertineat ad opinionem | What belongs to opinion: the contingent
                A 1.44.3 = | ~ | Primo quidem per modum divisionis | First argument
                A 1.44.6 = | et confessum autem | probat idem per id quod communiter apparet | Second argument
                A 1.44.7 = | adhuc autem nullus opinatur probare | probat idem per experimentum | Third argument
            - 1.44.1 1.44.8 | qualiter ergo est idem | in secunda, excludit dubitationem | The doubts about science and opinion, and their solution
              - 1.44.8 = | ~ | Et primo, movet dubitationes | The doubts raised
                A 1.44.8 = | ~ | quarum una est de opinabili et scibili | First doubt
                A 1.44.8 = | ~ | Secunda dubitatio est de scientia et opinione | Second doubt
              - 1.44.8 1.44.9 | aut si quidem sic | secundo, solvit | Solutions to the doubts
                - 1.44.9 = | ~ | Et primo secundam, quae est de identitate scientiae et opinionis | Solution to the second doubt: whether science and opinion are the same
                - 1.44.9 1.44.10 | eiusdem autem | secundo, primam, quae est de identitate sciti et opinati | Solution to the first doubt: whether the known and the opined are the same
          - 1.44.1 1.44.11 | reliqua autem quomodo oportet | in secunda, de comparatione scientiae ad alios habitus cognoscitivos, qui sunt semper verorum | Science compared with the other habits of knowing
            - 1.44.11 = | ~ | Et primo, ad illos habitus qui sunt de principiis et de conclusionibus | The habits of principles and conclusions
            - 1.44.11 1.44.12 | solertia autem | secundo, ad habitum qui specialiter respicit medium | Shrewdness, the habit that looks to the middle
  B 1.4.1 2.1.1 | quaestiones sunt aequales numero | in secunda, de medio ex quo syllogismus demonstrativus procedit: et hoc in secundo libro | The principles of demonstration | 1.4.1 names this part "the middle from which demonstration proceeds"; 2.1.1 calls Book II "de principiis eius" and divides it into the middle and the first propositions
    B 2.1.1 = | ~ | in prima, determinat de cognitione medii in demonstrationibus | The middle term: the definition and the cause
      B 2.1.1 = | ~ | in prima, investigat quid sit medium in demonstrationibus | What the middle of demonstration is
        - 2.1.1 2.1.2 | ~ | primo enim, ponit numerum quaestionum | The number of questions
          - 2.1.1 2.1.2 | ~ | primo, enumerat quaestiones | The four questions enumerated
          - 2.1.1 2.1.3 | cum quidem enim utrum hoc | secundo, manifestat compositas quaestiones | The composite questions
            - 2.1.3 = | ~ | Et hanc quaestionem primo exponit | The question whether it is so
            - 2.1.4 = | cum autem scimus | manifestat consequentem quaestionem | The question why it is so
          - 2.1.1 2.1.5 | quaedam autem alio modo | tertio, simplices | The simple questions: whether it is and what it is
        - 2.1.1 2.1.6 | quaerimus autem cum quaeramus | secundo, ex ipsis quaestionibus investigat propositum, ostendens qualiter quaestiones pertineant ad medium demonstrationum | Every question as a question of the middle
          - 2.1.6 = | ~ | primo, proponit quod intendit | The thesis: the four questions paired
          - 2.1.6 2.1.7 | dico autem quia | secundo, manifestat quod dixerat | Whether it is so and whether it is, as in part and _simpliciter_
          - 2.1.6 2.1.8 | contingit itaque in omnibus quaestionibus | tertio, probat propositum | Proof that every question is of the middle
            - 2.1.8 = | ~ | Et primo, probat per rationem | Proof by reason: the middle as the cause
            - 2.1.8 2.1.10 | quod autem sit medii | secundo, probat per signum | Proof by a sign: the eclipse seen from the moon
      B 2.1.1 2.2.1 | quomodo autem quod quid est ostenditur | in secunda parte inquirit quomodo illud medium nobis innotescat | How the middle becomes known
        B 2.2.1 = | ~ | in prima parte ostendit quomodo quod quid est et propter quid se habent ad demonstrationem | What a thing is and why it is, in relation to demonstration
          B 2.2.1 2.2.2 | ~ | in prima, manifestat quomodo se habeat ad demonstrationem ly quid est | What a thing is, in relation to demonstration
            - 2.2.2 = | ~ | primo, dicit de quo est intentio | The intention: how what a thing is is shown, and the order of proceeding
            B 2.2.2 2.2.3 | principium autem sit futurorum | secundo, prosequitur propositum | Disputation and truth about showing what a thing is
              B 2.2.3 = | ~ | Unde primo, procedit circa praemissa disputative opponendo | Disputation against the demonstration of what a thing is
                B 2.2.3 = | ~ | primo, procedit disputando de ipsa definitione, quae significat quod quid est | Disputation about definition and demonstration
                  - 2.2.3 = | ~ | primo, inquirit disputative utrum omnium quorum est demonstratio, sit definitio | Whether there is definition of all that is demonstrated
                    - 2.2.3 = | ~ | primo, dicit de quo est intentio | The intention: to begin from what is most fitting
                    - 2.2.3 2.2.4 | dubitabit enim utique aliquis | secundo, exequitur propositum | Proof that not all that is demonstrated is defined
                      A 2.2.4 = | ~ | Primo quidem, quia definitio est indicativa eius quod quid est | First argument
                      A 2.2.5 = | postea neque eorum quae sunt | ostendit idem dicens | Second argument
                      A 2.2.6 = | sufficiens autem fides est | ostendit idem per inductionem | Third argument
                      A 2.2.7 = | amplius si definitio substantiae | ostendit idem per rationem | Fourth argument
                  - 2.2.3 2.2.8 | quid autem cuius est definitio | secundo, utrum e converso omnium quorum est definitio, sit demonstratio | Whether there is demonstration of all that is defined
                    A 2.2.8 = | ~ | quarum prima iam supra tacta est | First argument
                    A 2.2.9 = | amplius principia demonstrationum | Secundam rationem ponit | Second argument
                  - 2.2.3 2.2.10 | sed utrum si non omnis | tertio, utrum alicuius eiusdem sit definitio et demonstratio | Whether the same thing has both definition and demonstration
                    A 2.2.10 = | ~ | Quarum prima est, quia definitio est manifestativa eius quod quid est | First argument
                    A 2.2.11 = | amplius omnis demonstratio | Secundam rationem ponit | Second argument
                    A 2.2.12 = | amplius alterum est quod quid est | Tertiam rationem ponit | Third argument
                B 2.2.3 2.3.1 | ipsius autem quid est utrum syllogismus | secundo, de ipso quod quid est per definitionem significato | Disputation about what a thing is and demonstration
                  - 2.3.1 = | ~ | Et primo, proponit quod intendit | The question whether there is syllogism of what a thing is
                  B 2.3.1 2.3.3 | syllogismus quidem enim | secundo, exequitur propositum | Arguments that what a thing is is not demonstrated
                    B 2.3.3 = | ~ | primo, excludit quosdam speciales modos, quibus posset videri quod possit demonstrari quod quid est | Special ways of demonstrating it excluded
                      B 2.3.3 2.3.4 | ~ | primo, ostendit quod non potest demonstrari quod quid est per acceptionem convertibilium terminorum | Not through convertible terms
                        - 2.3.3 2.3.4 | ~ | primo, praemittit quaedam quae sunt necessaria ad propositum ostendendum | Suppositions needed for the proof
                          A 2.3.4 = | ~ | Quorum primum pertinet ad syllogismum | First supposition
                          A 2.3.4 = | ~ | Aliud autem pertinet ad ipsum quod quid est | Second supposition
                        - 2.3.3 2.3.5 | si enim ipsius ca proprium est | secundo, inducit rationem | The argument from convertible terms
                          - 2.3.5 = | ~ | primo, dicit qualem oporteat esse syllogismum qui concludit quod quid est | What a syllogism concluding what a thing is would require
                            - 2.3.5 = | ~ | primo enim ostendit quid requiratur ad syllogismum concludentem quod quid est, ex eo quod est proprium | Requirement from its being proper
                            - 2.3.5 2.3.6 | at vero et si a | secundo, quid requiratur ex eo quod praedicatur in quid | Requirement from its being predicated in what a thing is
                            - 2.3.5 2.3.7 | si vero aliquis | tertio, ostendit quod sine his talis syllogismus esse non possit | Such a syllogism impossible without these
                          - 2.3.5 2.3.8 | si ergo quod quid est | secundo, concludit inconveniens, quod ex hoc sequitur | The absurdity: the middle already what a thing is
                          - 2.3.5 2.3.9 | et omnino si est monstrare | tertio, exemplificat in terminis | Example in terms: man
                        - 2.3.3 2.3.10 | oportet autem in duabus propositionibus | tertio, manifestat inconveniens quod sequitur | The absurdity made manifest: begging the question
                          - 2.3.10 = | ~ | Primo, ostendit modum quo convenienter hoc manifestetur | The way to make it manifest
                          - 2.3.11 = | qui quidem itaque per conversionem | proponit quod intendit | The thesis: proof by convertible terms begs the question
                          - 2.3.12 = | non enim si consequitur | probat propositum | Proof of the thesis
                      B 2.3.3 2.4.1 | at vero neque per divisionem | secundo, quod non potest demonstrari per divisionem | Not through division
                        - 2.4.1 2.4.2 | ~ | primo, ostendit propositum | Proof that what a thing is is not demonstrated through division
                          - 2.4.1 2.4.2 | ~ | primo, ostendit propositum per rationem communem omnibus quae syllogizari possunt | Proof from what is common to all that can be syllogized
                          - 2.4.1 2.4.5 | quid enim prohibet | secundo, ostendit propositum quantum ad ea quae sunt propria ei quod quid est | Proof from what is proper to what a thing is
                            A 2.4.5 = | ~ | Quarum prima est | First argument
                            A 2.4.6 = | amplius quid prohibet aut apponere | Secundam rationem ponit | Second argument
                        - 2.4.1 2.4.7 | contingit autem solvere | secundo, excludit quamdam solutionem | Refutation of an answer: taking all that is predicated in what a thing is
                          - 2.4.7 = | ~ | Et primo, proponit eam | The answer stated
                          - 2.4.7 2.4.8 | sed syllogismus tamen | secundo, excludit ipsam | Refutation of the answer
                      B 2.3.3 2.5.1 | sed utrum sit demonstrare | tertio, quod non potest demonstrari accipiendo id quod requiritur ad quod quid est | Not by supposing what is required for what a thing is
                        - 2.5.1 2.5.2 | ~ | primo, ostendit propositum | Proof that what a thing is is not demonstrated from a supposition
                          - 2.5.1 2.5.2 | ~ | primo, inducit rationes proprias ad propositum | Arguments proper to this way
                            - 2.5.1 2.5.2 | ~ | primo, ostendit quod non potest demonstrari quod quid est per hoc quod accipiatur id quod pertinet ad rationem eius quod quid est | Not from a supposition of what belongs to what a thing is
                              - 2.5.1 2.5.2 | ~ | primo, movet quaestionem | The question raised
                              - 2.5.1 2.5.3 | aut iterum accipit | secundo, argumentatur ad propositum | Arguments against it
                                A 2.5.3 = | ~ | Quarum prima est | First argument
                                A 2.5.4 = | amplius sicut neque in syllogismo | Secundam rationem ponit | Second argument
                            - 2.5.1 2.5.5 | ex suppositione autem | secundo, ostendit quod non potest demonstrari quod quid est huius rei, ex hoc quod accipitur quod quid est alterius rei | Not from a supposition of what another thing is
                              - 2.5.5 = | ~ | primo, proponit quod intendit | The thesis: no demonstration from what another thing is
                              - 2.5.5 2.5.6 | etenim hic accipiens | secundo, probat propositum | Proof of the thesis
                                A 2.5.6 = | ~ | Quarum prima est | First argument
                                A 2.5.7 = | accipit autem ad demonstrandum | Secundam rationem ponit | Second argument
                          - 2.5.1 2.5.8 | ad utrosque autem | secundo, inducit quamdam rationem communem ad id quod nunc dicitur, et ad id quod supra dictum est | An argument common to division and supposition
                        - 2.5.1 2.5.9 | qualiter igitur definiens | secundo, concludit ex omnibus praemissis quod nullo modo quod quid est demonstrari possit | Conclusion: what a thing is demonstrated in none of these ways
                    B 2.3.3 2.6.1 | amplius quomodo demonstrabit | secundo, ponit rationes communes ad hoc | Common arguments that what a thing is is not demonstrated
                      - 2.6.1 2.6.2 | ~ | primo, praemittit quoddam quod est necessarium ad propositum ostendendum | Preliminary: whoever knows what a thing is knows that it is
                      - 2.6.1 2.6.3 | at vero si demonstrabit quod quid est | secundo, ostendit propositum | Proof of the thesis
                        - 2.6.3 = | ~ | primo, ostendit quod non potest ostendi quod quid est demonstratione | What a thing is as not shown by demonstration
                          A 2.6.3 = | ~ | quarum prima talis est | First argument
                          A 2.6.4 = | postea et per demonstrationem | Secundam rationem ponit | Second argument
                          A 2.6.5 = | manifestum autem est secundum nunc | Tertiam rationem ponit | Third argument
                        - 2.6.3 2.6.6 | si ergo et definiens demonstrat | secundo, quod non potest ostendi definitione | What a thing is as not shown by definition
                          - 2.6.6 = | ~ | Unde primo, ostendit quid ex hoc sequatur | What follows: definition as only an account of the name
                          - 2.6.6 2.6.7 | sed inconveniens | secundo, ostendit illud quod sequitur esse inconveniens | Why that is absurd
                            A 2.6.7 = | ~ | Quarum prima est | First argument
                            A 2.6.8 = | amplius omnes rationes | Secundam rationem ponit | Second argument
                            A 2.6.9 = | amplius neque una scientia | Tertiam rationem ponit | Third argument
                      - 2.6.1 2.6.10 | ex his igitur neque definitio | tertio, epilogat quae dicta sunt | Summary of the disputation
              B 2.2.3 2.7.1 | iterum autem speculandum est quid horum | secundo, veritatem determinando | The truth: how what a thing is becomes known
                - 2.7.1 = | ~ | Et primo, dicit de quo est intentio | The intention: what in the disputation was said well
                - 2.7.1 2.7.2 | quoniam autem sicut diximus | secundo, exequitur propositum | The truth determined
                  - 2.7.2 = | ~ | Et primo, quantum ad ipsum quod quid est | What a thing is, as made manifest
                    - 2.7.2 = | ~ | Et primo, ponit modum logicae probationis | By logical proof
                    - 2.7.2 2.7.4 | quo autem modo contingat | secundo, modum demonstrativae probationis | Through demonstration
                      - 2.7.4 2.7.5 | ~ | primo, ostendit quomodo manifestetur quod quid est per demonstrationem in aliquibus | In some things: those with another cause
                        - 2.7.4 2.7.5 | ~ | primo, praemittit quaedam quae sunt necessaria ad propositum ostendendum | Preliminaries on what a thing is and why
                          A 2.7.5 = | ~ | quorum primum est comparatio quaedam ipsius quod quid est ad propter quid | First point
                          A 2.7.6 = | hoc autem si est | Secundum ponit | Second point
                          A 2.7.7 = | sed quaecunque quidem | Tertium ponit | Third point
                        - 2.7.4 2.7.8 | quorum igitur habemus | secundo, manifestat propositum | The thesis made manifest: the eclipse
                        - 2.7.4 2.7.9 | quomodo quidem igitur | tertio, epilogat | Summary: what a thing is known through the why
                      - 2.7.4 2.8.1 | est autem quorumdam | secundo, ostendit quod non est ita in omnibus | Not in all things: those with no other cause
                  - 2.7.2 2.8.5 | definitio autem quoniam dicitur ratio | secundo, quantum ad definitionem, quae est ratio significativa eius | Definition, as related to demonstration
                    - 2.8.5 2.8.6 | ~ | primo, ostendit qualiter definitio se habeat ad demonstrationem | How definition stands to demonstration
                      - 2.8.5 2.8.6 | ~ | primo, proponit unum modum definitionis significantis quid est | Definition signifying what the name means
                      - 2.8.5 2.8.7 | alia vero terminus | secundo, proponit alium modum definitionis significantis propter quid | Definition showing why
                      - 2.8.5 2.8.8 | quare prima quidem | tertio, ostendit qualiter utraque definitio se habeat ad demonstrationem | How each definition stands to demonstration
                    - 2.8.5 2.8.9 | differt enim dicere propter quid | secundo, manifestat quod dixerat per exemplum | Example: thunder
                      - 2.8.9 = | ~ | primo, manifestat per exempla quae dicta sunt | The example of thunder
                      - 2.8.9 2.8.10 | immediatorum autem definitio | secundo, colligit ex praemissis diversitatem definitionum | The kinds of definition gathered
                - 2.7.1 2.8.11 | manifestum est igitur ex dictis | tertio, epilogat quae dicta sunt | Summary: what a thing is taken from demonstration, not demonstrated
          B 2.2.1 2.9.1 | quoniam autem scire opinamur cum sciamus causam | in secunda, manifestat quomodo se habeat ad demonstrationem ly propter quid, quod significat causam | Why it is, the cause, in relation to demonstration
            B 2.9.1 = | ~ | primo, ostendit quomodo causae assumantur in demonstratione | The causes as middles of demonstration
              - 2.9.1 2.9.2 | ~ | primo, proponit quod intendit | The thesis: the middle of demonstration as the cause
              - 2.9.1 2.9.3 | et hoc enim existente | secundo, manifestat propositum | The thesis made manifest
                - 2.9.3 2.9.4 | ~ | primo, ostendit quomodo diversae causae sumuntur ut media demonstrationis in diversis rebus | The four causes as middles in diverse things
                  - 2.9.3 2.9.4 | ~ | primo, manifestat quomodo causa materialis accipiatur in demonstratione | The material cause
                    - 2.9.3 2.9.4 | ~ | primo, proponit modum quo causa materialis assumitur in demonstratione | How the material cause is taken
                    - 2.9.3 2.9.5 | manifestum est autem | secundo, ponit exemplum | Example: the angle in a semicircle
                  - 2.9.3 2.9.7 | at vero ipsius | secundo, manifestat propositum in causa formali | The formal cause
                  - 2.9.3 2.9.8 | propter quid autem Medorum | tertio, ostendit idem de causa efficienti | The efficient cause: the war of the Medes
                  - 2.9.3 2.9.9 | quorumcunque autem | quarto autem, in causa finali | The final cause
                    - 2.9.9 = | ~ | primo, proponit exemplum in causa finali | Example: walking after supper
                    - 2.9.9 2.9.10 | generationes autem e contrario | secundo, ostendit differentiam inter causam finalem et causam quae est principium motus | Difference of the final cause from the principle of motion
                - 2.9.3 2.9.11 | contingit autem idem | secundo, ostendit quomodo unius et eiusdem rei possunt esse diversae causae | Several causes of one and the same thing
                  - 2.9.11 = | ~ | primo, manifestat plures causas esse eiusdem | Several causes of one effect: light through a lantern
                  - 2.9.11 2.9.12 | plurima autem huiusmodi | secundo, ostendit in quibus habeat locum quod dictum est | Where this has place
                    - 2.9.12 = | ~ | primo, ostendit quomodo hoc se habeat in his quae sunt a natura | In things from nature
                    - 2.9.12 2.9.13 | in his autem quae sunt | secundo, quomodo se habeat in his quae sunt a proposito | In things from purpose
                    - 2.9.12 2.9.14 | quare finis bonus | tertio, infert quoddam corollarium | Corollary: good reached by nature or by art
            B 2.9.1 2.10.1 | eadem autem causa est | secundo, quomodo diversimode in diversis rebus | Causes as middles diversely in diverse things
              - 2.10.1 2.10.2 | ~ | prima quidem secundum quod causa simul est cum effectu vel non simul | Cause simultaneous with its effect or not
                - 2.10.1 2.10.3 | ~ | primo, ostendit quomodo aliquid demonstretur per causam quae est simul cum eo cuius est causa | Cause simultaneous with its effect
                  - 2.10.3 = | ~ | primo, proponit quod intendit | The thesis: the same cause for being, coming to be, past, and future
                  - 2.10.3 2.10.4 | ut propter quid factus est defectus | secundo, manifestat propositum per exempla | Examples: eclipse and ice
                - 2.10.1 2.10.5 | in his autem quae non simul | secundo, quomodo demonstratur aliquid per causam quae non est simul cum eo cuius est causa | Cause not simultaneous with its effect
                  - 2.10.5 = | ~ | Et primo, in his quae fiunt in directum | In things that come to be in a straight line
                    - 2.10.5 = | ~ | primo, proponit quaestionem | The question whether the effect follows the cause continuously in time
                      - 2.10.5 = | ~ | primo, proponit quaestionem | The question stated
                      - 2.10.5 2.10.6 | sicut videtur nobis | secundo, manifestat eam | The question made manifest
                    - 2.10.5 2.10.7 | est igitur a posterius facto | secundo, interponit quoddam quod necessarium est praecognoscere ad solutionem quaestionis | Preliminary: syllogism from the later to the earlier
                      - 2.10.7 = | ~ | Et primo, proponit quod intendit | The thesis: syllogizing from what came later
                      - 2.10.7 2.10.8 | neque enim determinati | secundo, probat propositum | Proof of the thesis
                        - 2.10.8 = | ~ | primo, probat propositum ratione accepta ex parte temporis absolute considerati | From time taken absolutely
                          - 2.10.8 = | ~ | Et hoc primo manifestat quantum ad determinatum tempus | As to a determinate time
                          - 2.10.9 = | neque quoniam hoc factum est | probat idem quantum ad tempus indeterminatum | As to an indeterminate time
                        - 2.10.8 2.10.10 | amplius enim neque indeterminatum | secundo, ex parte temporis quod contingit esse medium inter causam priorem et effectum posteriorem | From the time between cause and effect
                    - 2.10.5 2.11.1 | speculandum est igitur quid est continens | tertio, solvit quaestionem | Solution to the question
                      - 2.11.1 2.11.2 | ~ | primo, ostendit quomodo se habeant fieri et factum esse secundum temporis continuitatem | Coming to be and having come to be as not contiguous
                      - 2.11.1 2.11.3 | de hoc quidem igitur | secundo, ostendit propositum | The thesis: how the cause is taken as an immediate middle
                        - 2.11.3 2.11.4 | ~ | Et primo, ostendit propositum | The thesis shown
                          - 2.11.3 2.11.4 | ~ | primo, ostendit propositum in praeteritis | In past things
                            - 2.11.3 2.11.4 | ~ | primo, ostendit propositum | The thesis in past things
                            - 2.11.3 2.11.5 | aut semper intercidet | secundo, excludit quamdam obviationem | Refutation of an objection: infinite intermediate events
                          - 2.11.3 2.11.6 | similiter autem in eo quod erit | secundo, in futuris | In future things
                        - 2.11.3 2.11.7 | habet autem sic se in operibus | secundo, manifestat per exempla | Examples: a house built
                  - 2.10.5 2.12.1 | quoniam autem videmus | secundo, in his quae fiunt circulariter | In things that come to be in a circle
                    - 2.12.1 2.12.2 | ~ | Et primo, ostendit propositum | The thesis: in circular generation the terms follow each other
                    - 2.12.1 2.12.3 | in operibus autem videtur sic | secundo, manifestat per exempla | Example: rain and cloud
              - 2.10.1 2.12.4 | sunt autem quidem quaedam quae fiunt universaliter | secunda prout causa producit effectum semper aut sicut frequenter | Cause producing its effect always or for the most part
                - 2.12.4 = | ~ | primo, proponit quod intendit | The thesis: what is for the most part from a middle for the most part
                - 2.12.4 2.12.5 | si enim a de b | secundo, probat propositum | Proof of the thesis
                - 2.12.4 2.12.6 | quomodo quidem igitur | tertio, epilogat quae dicta sunt | Summary: the causes as middles in diverse things
        B 2.2.1 2.13.1 | quomodo autem oportet venari | in secunda parte ostendit quomodo oporteat investigare quod quid est et propter quid | Searching for what a thing is and why it is
          B 2.13.1 = | ~ | et primo, quomodo investigetur quod quid est | Searching for what a thing is
            - 2.13.1 = | ~ | primo, dicit de quo est intentio | The intention: how to search for the predicates in what a thing is
            B 2.13.1 2.13.2 | eorum autem igitur quae insunt semper | secundo, exequitur propositum | The predicates of what a thing is, and the search for them
              B 2.13.2 2.13.3 | ~ | primo, manifestat qualia oporteat esse illa, quae accipiuntur ad constituendum quod quid est | Predicates that constitute what a thing is
                - 2.13.2 2.13.3 | ~ | primo, praemittit quamdam divisionem | Predicates wider than the subject but within the genus
                - 2.13.2 2.13.4 | huiusmodi accipienda sunt | secundo, proponit qualia oporteat esse quae accipiuntur ad constituendum quod quid est | Such predicates taken until together they convert with the thing
                  - 2.13.4 = | ~ | Et primo, proponit quod intendit | The rule stated
                  - 2.13.4 2.13.5 | ut Trinitati omni | secundo, manifestat per exemplum | Example: the number three
                - 2.13.2 2.13.8 | quoniam autem ostensum est | tertio, probat | Proof of the rule
                  - 2.13.8 = | ~ | primo, quod oporteat praedicta universaliter et ex necessitate praedicari de ternario | The predicates as belonging universally and of necessity
                  - 2.13.8 2.13.9 | quod autem substantia ex his | secundo, quod ex praedictis constituatur ipsa essentia ternarii | The predicates as constituting the essence
              B 2.13.2 2.14.1 | congruum autem est cum totum aliquod | secundo, quomodo sint inquirenda | How such predicates are searched for
                B 2.14.1 = | ~ | primo, proponit modum maxime convenientem ad investigandum ea quae sunt in definitione ponenda, scilicet per divisionem generis | Search by division of the genus
                  - 2.14.1 2.14.2 | ~ | primo, ostendit quod oportet uti divisione generis ad investigandum particulas definitionis | The use of division of the genus
                    - 2.14.1 2.14.2 | ~ | primo, ostendit veritatem | The truth about division
                      - 2.14.1 2.14.2 | ~ | primo, ostendit qualiter per divisionem generis investigentur definitionis particulae | How the parts of the definition are searched for by division
                        - 2.14.1 2.14.2 | ~ | primo, ostendit quod oportet uti divisione generis ad definiendum | Dividing the genus first
                        - 2.14.1 2.14.3 | post autem accepto | secundo, quomodo oportet accipere differentias | Taking the differences from proper accidents
                      - 2.14.1 2.14.4 | divisiones autem quae sunt | secundo, quomodo processus divisionis sit utilis ad propositum | How division helps in defining
                      - 2.14.1 2.14.5 | differt autem | tertio, quomodo sunt cavenda ea, quae circa hunc processum defectum inducere possunt | Faults to avoid in division
                        - 2.14.5 = | ~ | primo, ostendit quod oportet cavere inordinationem | Disorder avoided
                        - 2.14.5 2.14.6 | amplius autem ad nil relinquendum | secundo, quod oportet cavere diminutionem | Omission avoided
                    - 2.14.1 2.15.1 | nihil autem oportet dividentem | secundo, excludit errorem | Refutation of two errors about division
                      - 2.15.1 = | ~ | Circa primum tria facit | Refutation of the error that the definer must know all things
                        - 2.15.1 = | ~ | Primo proponit exclusionem erroris | The error excluded: the definer need not know all things
                        - 2.15.2 = | et tamen impossibile quidam dicunt | narrat opinionem errantium | The opinion of those in error
                        - 2.15.3 = | primum quidem igitur | improbat quod dictum est dupliciter | Refutation of the opinion
                          A 2.15.3 = | ~ | Et primo quidem interimit | First argument
                          A 2.15.4 = | postea cum accipiat opposita | improbat quae dicta sunt alio modo | Second argument
                      - 2.15.1 2.15.5 | omne autem incidere | Secundum, ibi: omne autem incidere | Refutation of the second error: that every division must exhaust its genus
                  - 2.14.1 2.15.6 | ad consequendum autem terminum | secundo, ostendit quid oporteat in tali investigatione observari | What must be kept in such a search
                    - 2.15.6 = | ~ | Et primo, proponit quod intendit | The three things required
                    - 2.15.6 2.15.7 | est autem horum unum | secundo, manifestat propositum | The three things made manifest
                      - 2.15.7 = | ~ | Et primo, ostendit quomodo tria praedicta possunt observari | How the three are kept
                        - 2.15.7 = | ~ | Primo ostendit quomodo observetur primum | Taking what is predicated in what a thing is
                        - 2.15.8 = | ordinare autem sicut oportet | manifestat quomodo observetur secundum | Ordering the parts
                        - 2.15.9 = | quod autem haec omnia sint | manifestat, qualiter possit tertium observari | Taking all the parts
                      - 2.15.7 2.15.10 | manifestum est autem | secundo, ostendit quod praedicta tria observata sufficiant | The three as sufficient for defining
                B 2.14.1 2.16.1 | quaerere autem oportet | secundo, ponit quemdam alium modum per similia et differentia | Search through things alike and different
                  - 2.16.1 2.16.2 | ~ | primo, docet praedictum modum investigandi | The way taught
                  - 2.16.1 2.16.3 | ut puta dico | secundo, manifestat per exemplum | Example: magnanimity
                  - 2.16.1 2.16.4 | semper autem est omnis definitio | tertio, probat hunc modum esse convenientem | Fitness of this way
                    - 2.16.4 2.16.5 | ~ | primo, ostendit hunc modum esse convenientem | The way as fitting
                      - 2.16.4 2.16.5 | ~ | primo, ostendit praedictum modum esse convenientem quantum ad terminum | Fitting as to its end: something common
                      - 2.16.4 2.16.6 | faciliusque est singulare | secundo, quantum ad processum | Fitting as to its process: from the less common
                        A 2.16.6 = | ~ | primo, ratione facilitatis | First argument
                        A 2.16.7 = | sicut autem in demonstrationibus | ostendit idem ex ratione evidentiae | Second argument
                    - 2.16.4 2.16.8 | si autem neque disputare | secundo, ostendit quid oportet in hoc modo vitare | What to avoid: metaphor
          B 2.13.1 2.17.1 | ad habendum autem | secundo, quomodo investigetur propter quid | Searching for why it is
            B 2.17.1 = | ~ | primo, ostendit quomodo oporteat investigari propter quid | How the why is searched for
              - 2.17.1 2.17.2 | ~ | primo, ostendit quomodo alicuius quaestionis propositae possit investigari propter quid | The why of one question
                - 2.17.1 2.17.2 | ~ | primo, docet accipere propter quid, accipiendo commune univocum | Through a common univocal term
                  - 2.17.1 2.17.2 | ~ | primo, docet investigare propter quid, accipiendo commune univocum, quod est genus nominatum | Through a named genus
                  - 2.17.1 2.17.3 | nunc quidem igitur | secundo, accipiendo quodcunque aliud commune | Through any other common term
                - 2.17.1 2.17.4 | amplius autem alius modus | secundo, accipiendo commune analogum | Through a common analogous term
              - 2.17.1 2.17.5 | eadem autem problemata | secundo, ostendit quomodo diversae quaestiones communicant in propter quid | Diverse questions sharing in the why
                - 2.17.5 = | ~ | et primo, quantum ad unitatem medii | Through one middle
                - 2.17.5 2.17.6 | alia autem | secundo, quantum ad ordinem mediorum | Through middles one under another
            B 2.17.1 2.18.1 | de causa autem et cuius est causa | secundo, movet quasdam quaestiones circa ipsum propter quid | Questions about the cause
              B 2.18.1 2.18.2 | ~ | quarum prima est de coexistentia causae ad causatum | Whether cause and effect are together
                - 2.18.1 2.18.2 | ~ | primo, proponit quaestionem | The question stated
                - 2.18.1 2.18.3 | si enim non est | secundo, obiicit | Arguments that cause and effect are always together | the two reasons are made parts, not a listed series, because Aquinas divides the second ("circa hoc tria facit")
                  - 2.18.3 = | ~ | Quarum prima sumitur ex ratione causae et causati | The argument from the nature of cause and effect
                  - 2.18.4 = | et si demonstrentur per altera | Secundam rationem ponit | The argument from their being demonstrated through each other
                    - 2.18.4 2.18.5 | ~ | primo, ponit rationem | The argument stated
                    - 2.18.4 2.18.6 | si autem non contingit | secundo, removet errorem qui posset consequi | Refutation of an error: that each is demonstrated alike through the other
                    - 2.18.4 2.18.7 | quod autem non deficere | tertio, probat quoddam quod supposuerat | Proof that the earth's interposition causes the eclipse
                - 2.18.1 2.18.8 | aut contingit unius | tertio, solvit | Solution to the question
                  - 2.18.8 = | ~ | primo, ostendit in quibus non sit verum | Where cause and effect do not always follow each other
                  - 2.18.8 2.18.9 | aut si semper | secundo, in quibus sit verum | Where they always follow each other
              B 2.18.1 2.19.1 | utrum autem contingat | secunda pertinet ad unitatem causae | Whether one effect has one cause
                - 2.19.1 = | ~ | primo, ostendit quomodo ad unitatem effectus sequatur unitas causae | One cause for one effect
                  - 2.19.1 = | ~ | primo, proponit quaestionem | The question stated
                  - 2.19.2 = | aut si quidem per se | solvit quaestionem distinguendo | Solution by distinction: cause per se, sign, and accident
                  - 2.19.3 = | est autem et causam et | manifestat positam solutionem | The solution made manifest
                - 2.19.1 2.19.4 | habet autem sic consequi | secundo, ex hoc manifestat consecutionem causae et effectus | How cause and effect follow each other
                  - 2.19.4 = | ~ | primo, ostendit qualis sit consecutio causae et effectus | How cause, effect, and subject follow one another
                  - 2.19.4 2.19.5 | in figuris autem | secundo, ordinat huiusmodi consequentiam in figura syllogistica | The following set in syllogistic figure
                  - 2.19.4 2.19.6 | si autem in atomum | tertio, movet quamdam dubitationem ex praemissis | A doubt raised from the foregoing
    B 2.1.1 2.20.1 | de principiis autem qualiter fiunt cognita | in secunda, de cognitione primarum propositionum | The first indemonstrable principles
      - 2.20.1 = | ~ | Et primo, dicit de quo est intentio | The intention: how the first principles are known, doubts first
      - 2.20.1 2.20.2 | quod quidem igitur | secundo, exequitur propositum | Doubts about knowing the first principles, and their solution
        - 2.20.2 = | ~ | primo, movet dubitationem | The doubts raised
          - 2.20.2 = | ~ | primo, praemittit quoddam ex quo ostenditur necessitas huiusmodi inquisitionis | Need for the inquiry
          - 2.20.2 2.20.3 | immediatorum autem | secundo, movet quaestiones | The questions about knowing the first principles
            A 2.20.3 = | ~ | Quarum prima est | First doubt
            A 2.20.3 = | ~ | Secunda dubitatio est | Second doubt
            A 2.20.3 = | ~ | Tertia quaestio est | Third doubt
          - 2.20.2 2.20.4 | si quidem | tertio, obiicit ad quaestionem | Objections on the third doubt
            - 2.20.4 = | ~ | Et primo obiicit ad unam partem | Against the habit of principles as always in us, hidden
            - 2.20.5 = | si autem accipimus | obiicit ad contrarium | Against its arising from no prior knowledge
            - 2.20.6 = | manifestum igitur est | concludit ex praemissis duabus rationibus | Conclusion from both objections
        - 2.20.2 2.20.7 | necesse itaque est habere | secundo, solvit | Solutions to the doubts
          - 2.20.7 = | ~ | Et primo, solvit ultimam | Solution to the last doubt: how knowledge of principles arises
            - 2.20.7 = | ~ | primo, solvit dubitationem | The solution: a pre-existing power of knowing
              - 2.20.7 = | ~ | primo, proponit quod oportet aliquid cognoscitivum in nobis praeexistere | A knowing power as pre-existing
              - 2.20.7 2.20.8 | videtur autem | secundo, ostendit quid sit illud | What that power is
                A 2.20.8 = | ~ | Quorum primus est hoc | First grade
                A 2.20.9 = | cum autem insit sensus | Secundum gradum ponit | Second grade
                A 2.20.10 = | multis igitur factis | Tertium gradum ponit | Third grade
              - 2.20.7 2.20.11 | ex sensu quidem | tertio, ostendit quomodo ex praeexistenti cognoscitivo principio fiat in nobis principiorum cognitio | How knowledge of principles comes from sense, memory, and experience
            - 2.20.7 2.20.13 | quod autem dictum est olim | secundo, manifestat solutionem positam | The solution made plainer: the universal from experience of singulars
          - 2.20.7 2.20.15 | quoniam autem eorum qui circa intellectum | secundo, solvit duas primas | Solution to the first two doubts: understanding as the habit of principles
'''


def flat(s):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', s)).strip().lower()


def main():
    paras = json.load(open(HERE.parent / 'in/APo.json', encoding='utf-8'))
    lect = {p['k']: p['lectio'] for p in paras}
    text = {p['k']: flat(p['la']) for p in paras}
    out, stack, kids, args = [], [], {}, {}
    for ln, line in enumerate(SPEC.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        depth = (len(line) - len(line.lstrip(' '))) // 2
        head, *rest = [x.strip() for x in line.strip().split(' | ')]
        flag, said, first = head.split()
        ibi, la, en = rest[:3]
        unsure = rest[3] if len(rest) > 3 else None
        first = said if first == '=' else first
        stack = stack[:depth]
        parent = stack[-1] if stack else 'W'
        if flag == 'A':
            args[parent] = args.get(parent, 0) + 1
            nid = f'{parent}.a{args[parent]}'
        else:
            kids[parent] = kids.get(parent, -1 if parent == 'W' else 0) + 1
            nid = str(kids[parent]) if parent == 'W' else f'{parent}.{kids[parent]}'
        node = {'id': nid, 'parent': parent, 'en': en, 'la': la, 'said': said, 'first': first,
                'ibi': None if ibi == '~' else ibi, 'lectio': lect.get(first), 'broad': flag == 'B'}
        if flag == 'A':
            node['arg'] = True
        if unsure:
            node['unsure'] = unsure
        if said not in text or first not in text:
            print(f'line {ln}: bad key {said} {first}')
        elif flat(la) not in text[said]:
            print(f'line {ln}: la not in {said}: {la[:50]}')
        elif node['ibi'] and flat(ibi) not in text[said]:
            print(f'line {ln}: ibi not in {said}: {ibi}')
        out.append(node)
        stack.append(nid)
    (HERE / 'APo.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(len(out), 'nodes')


if __name__ == '__main__':
    main()
