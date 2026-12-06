"""Build out/Meta-2.json (Aquinas on the Metaphysics, Books IV-VI) from the outline below.

python3 -I out/Meta-2.py   (from sources/aquinas-divisions)

Outline: one node a line, indented two spaces a level (indent gives the parent); fields split by " | ":
  KIND said | first | ibi | la | en [| unsure]
KIND: B broad part, P part, A listed member. ibi "-" = null. Ids are built from the indent:
the one top-level node is M2:0, hung under M1:2.2.2 (Book III's parent in out/Meta-1.json);
children .1, .2 ...; listed members .a1, .a2 ...; lectio is read from `first`.
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT_ID, ROOT_PARENT = 'M2:0', 'M1:2.2.2'

OUTLINE = r"""
B 3.1.1 | 4.1.1 | est scientia quaedam quae speculatur | Secundo incipit determinare veritatem | Determination of the truth of things
  B 4.1.1 | 4.1.1 | - | Primo dicit de quibus est consideratio huius scientiae | What this science considers
    B 4.1.1 | 4.1.1 | - | Primo subiectum stabilit huius scientiae | The subject of this science established: being as being
      P 4.1.1 | 4.1.1 | - | Primo supponit aliquam esse scientiam cuius subiectum sit ens | Supposition of a science whose subject is being
      P 4.1.1 | 4.1.4 | haec autem | Secundo ostendit quod ista non est aliqua particularium scientiarum | This science as not one of the particular sciences
      P 4.1.1 | 4.1.5 | quoniam autem principia | Tertio ostendit quod haec est scientia quae prae manibus habetur | Being as the subject of the science in hand
    B 4.1.1 | 4.1.6 | ens autem multis | Secundo procedit ad solvendum quaestiones motas in libro praecedenti de consideratione huius scientiae | Solution to the questions raised in Book III about what this science considers
      B 4.1.6 | 4.1.6 | - | Primo solvit quaestionem, qua quaerebant, utrum huius scientiae esset consideratio de substantiis et accidentibus simul, et utrum de omnibus substantiis | Solution to the question whether this science considers substances and accidents together, and all substances
        P 4.1.6 | 4.1.6 | - | Primo ostendit quod huius scientiae est considerare tam de substantiis quam de accidentibus | This science as considering both substances and accidents
          P 4.1.7 | 4.1.7 | - | In hac autem ratione primo ponit minorem | The minor premise: being as said in many senses in relation to one first
            A 4.1.9 | 4.1.9 | - | Ponit enim primo unum exemplum | First example
            A 4.1.10 | 4.1.10 | - | Secundo ponit exemplum | Second example
          P 4.1.7 | 4.1.16 | quemadmodum ergo salubrium omnium | Secundo maiorem | The major premise: what is said in relation to one belongs to one science
          P 4.1.7 | 4.1.17 | manifestum igitur | Tertio conclusionem | Conclusion: one science considers beings as beings
        P 4.1.6 | 4.1.18 | ubique vero proprie | Secundo quod principaliter de substantiis | This science as considering substances chiefly
        P 4.1.6 | 4.1.19 | omnis autem generis | Tertio quod de omnibus substantiis | This science as considering all substances
      B 4.1.6 | 4.2.1 | si igitur ens et unum | Secundo solvit quaestionem qua quaerebatur utrum huius scientiae esset considerare de omnibus istis, quae sunt unum et multa, idem et diversum, oppositum, contrarium | Solution to the question whether this science considers the one and many, same and diverse, opposite and contrary
        B 4.2.1 | 4.2.1 | - | Primo ostendit hoc de singulis per proprias rationes | Proof for each of these common things by proper arguments
          P 4.2.1 | 4.2.1 | - | Primo ostendit quod de omnibus hic considerare debet philosophus | The philosopher as considering all these common things
            P 4.2.1 | 4.2.1 | - | Primo ostendit quod ad hanc scientiam pertineat considerare de uno et de speciebus unius | The one and its species as belonging to this science
              P 4.2.1 | 4.2.1 | - | Primo enim ostendit quod huius scientiae est considerare de uno | The one as belonging to this science
                A 4.2.3 | 4.2.3 | idem enim | Quod autem sint idem re, probat duabus rationibus, quarum primam ponit ibi, idem enim | First argument
                A 4.2.7 | 4.2.7 | amplius autem | hic ponit secundam rationem ad idem | Second argument
              P 4.2.1 | 4.2.14 | quare quotcumque unius | Secundo quod eius sit considerare de speciebus unius | The species of the one as belonging to this science
                P 4.2.14 | 4.2.14 | - | Et primo hoc ostendit | Proof that the philosopher considers the parts of the one as of being
                P 4.2.14 | 4.2.16 | et tot partes | Secundo etiam ostendit, quod secundum diversas partes entis et unius, sunt diversae partes philosophiae | The parts of philosophy as answering to the parts of being and of the one
            P 4.2.1 | 4.3.1 | quoniam autem unius est opposita considerare | Secundo quod ad eamdem scientiam pertineat considerare de omnibus oppositis | All opposites as belonging to the same science
              P 4.3.1 | 4.3.1 | - | Primo ostendit, quod eius est considerare de negatione et privatione | Negation and privation as belonging to this science
              P 4.3.1 | 4.3.4 | sed uni | Secundo de contrariis | Contraries as belonging to this science
          P 4.2.1 | 4.3.5 | quare quoniam unum multipliciter | Secundo docet modum considerandi | The mode of considering these common things
        B 4.2.1 | 4.4.1 | et philosophi est de omnibus posse speculari | Secundo de omnibus simul per quasdam rationes communes | Proof for all these common things together by common arguments
          P 4.4.1 | 4.4.1 | - | Et primo ostendit propositum | Proof that the philosopher considers all these common things, with a corollary
            P 4.4.1 | 4.4.1 | - | Ostendit autem primum tribus rationibus | Arguments that the philosopher considers all these common things
              A 4.4.1 | 4.4.1 | - | Prima ratio, talis est | First argument
              A 4.4.1 | 4.4.3 | signum autem | Secunda ibi, signum autem | Second argument
              A 4.4.1 | 4.4.9 | amplius autem | Tertia ibi, amplius autem | Third argument
            P 4.4.1 | 4.4.17 | et propter hoc | Secundo ex dictis infert quoddam corollarium | Corollary: geometry and the other particular sciences do not consider these common things
          P 4.4.1 | 4.4.18 | quod quidem igitur | Secundo conclusionem inducit intentam | Conclusion: one science considers being as being and what belongs to it per se
      B 4.1.6 | 4.5.1 | dicendum est autem utrum unius | Tertio solvit quaestionem, qua quaerebatur utrum huius scientiae esset considerare demonstrationis principia | Solution to the question whether this science considers the principles of demonstration
        B 4.5.1 | 4.5.1 | - | Primo ostendit, quod eius est considerare universaliter de omnibus his principiis | This science as considering all these principles universally
          P 4.5.1 | 4.5.1 | - | Primo movet quaestionem | The question raised
          P 4.5.2 | 4.5.2 | palam autem | Palam autem secundo solvit | Solution: one science, philosophy, considers substance and the axioms alike
          P 4.5.3 | 4.5.3 | omnibus enim | Omnibus enim tertio probat solutionem propositam | Proof of the solution
            P 4.5.3 | 4.5.3 | - | Primo probat propositum | Proof that the first principles belong to the philosopher
              P 4.5.3 | 4.5.3 | - | Primo per rationem | Proof by reason: what all sciences use belongs to being as being
              P 4.5.3 | 4.5.5 | unde nullus | Secundo per signum | Proof by a sign
                P 4.5.5 | 4.5.5 | - | Et primo inducit probationem | The sign: no particular science treats the first principles
                P 4.5.5 | 4.5.6 | sed quoniam est adhuc | Secundo excludit quorumdam errorem | Exclusion of errors about the first principles
                  P 4.5.6 | 4.5.6 | - | Primo excludit errorem eorum, qui de praedictis se intromittebant, cum ad eos non pertineret | Error of natural philosophers who meddled with the first principles
                  P 4.5.6 | 4.5.7 | quicumque autem utuntur | Secundo eorum, qui de eis alio modo volebant tractare quam de eis sit tractandum | Error of those who would treat the first principles in the wrong way
            P 4.5.3 | 4.5.8 | quoniam igitur | Secundo conclusionem principalem inducit | Conclusion: the philosopher considers all substance and the first principles of syllogism
        B 4.5.1 | 4.6.1 | congruit autem | Secundo specialiter de primo eorum | The first of these principles in particular
          B 4.6.1 | 4.6.1 | - | Primo ostendit, quod eius est de ipso considerare | This science as considering the first principle
            P 4.6.1 | 4.6.1 | - | Primo ostendit, quod huius scientiae est considerare de primo demonstrationis principio | Proof that the first principle of demonstration belongs to this science
            P 4.6.1 | 4.6.2 | et firmissimum | Secundo ostendit quid sit illud | What the first principle is
              P 4.6.2 | 4.6.2 | - | Primo dicit quae sunt conditiones certissimi principii | Conditions of the most certain principle
                A 4.6.2 | 4.6.2 | - | Prima est, quod circa hoc non possit aliquis mentiri | First condition
                A 4.6.3 | 4.6.3 | - | Secunda conditio est | Second condition
                A 4.6.4 | 4.6.4 | - | Tertia conditio est | Third condition
              P 4.6.2 | 4.6.5 | quid vero sit | Deinde adaptat eas uni principio | The conditions fitted to one principle: that the same cannot be and not be together
            P 4.6.1 | 4.6.11 | sunt autem quidam | Tertio excludit quosdam errores circa idem principium | Exclusion of errors about the first principle
              P 4.6.11 | 4.6.11 | - | Primo tangit errorem illorum, qui contradicebant praedicto principio | Error of those who contradicted the first principle
              P 4.6.11 | 4.6.12 | dignantur autem | Secundo eorum, qui ipsum demonstrare volebant | Error of those who would demonstrate the first principle
                P 4.6.12 | 4.6.12 | - | Primo ostendit quod non possit demonstrari simpliciter | The first principle as not demonstrable _simpliciter_
                P 4.6.12 | 4.6.13 | est autem demonstrare | Secundo quod aliquo modo potest demonstrari | The first principle as demonstrable in a way: by refutation
          B 4.6.1 | 4.7.1 | principium vero | Secundo de ipso tractare incipit | Treatment of the first principle: disputation against those who deny it
            B 4.7.1 | 4.7.1 | - | Primo disputat contra eos, qui dicunt contradictoria simul esse vera | Disputation against those who say that contradictories are true together
              B 4.7.1 | 4.7.1 | - | Primo disputat contra praedictos errantes in communi | Disputation against this error in common
                P 4.7.1 | 4.7.1 | - | Primo disputat rationem negantium praedictum principium | Arguments against those who deny the first principle
                  P 4.7.1 | 4.7.1 | - | Circa primum ponit septem rationes | First argument: from the signification of a name
                    P 4.7.1 | 4.7.1 | - | Primo ostendit ex quo principio oporteat procedere contra negantes primum principium | The starting point against those who deny the first principle: that a name signifies something
                    P 4.7.1 | 4.7.2 | primum quidem igitur manifestum | Secundo ex illo principio procedit | The argument from that starting point
                      P 4.7.2 | 4.7.2 | - | Et primo singulariter in uno | The argument in one case singly
                      P 4.7.2 | 4.7.3 | amplius si homo | Secundo generaliter in omnibus | The argument in all cases generally
                        P 4.7.3 | 4.7.3 | - | Primo ponit quaedam quae sunt necessaria ad propositum concludendum | Premises needed for the conclusion
                          P 4.7.3 | 4.7.3 | - | Primo ostendit quod nomen unum significat | A name as signifying one thing
                          P 4.7.3 | 4.7.6 | nec sic contingit | Secundo ex hoc ostendit ulterius quod hoc nomen homo, significet id quod est hominem esse, non autem id quod est non esse | “Man” as signifying being man, not not being man
                          P 4.7.3 | 4.7.9 | si autem non significat | Tertio ostendit quod homo significat unum | “Man” as signifying one thing, not the same as “not man”
                        P 4.7.3 | 4.7.10 | necesse itaque | Secundo concludit propositum | Conclusion: contradictories not true together
                        P 4.7.3 | 4.7.12 | nam esse hominem | Tertio probat quoddam quod supposuerat | Proof of a supposition: man and not man as differing in notion
                        P 4.7.3 | 4.7.13 | si autem respondeatur | Quarto excludit quamdam cavillationem | Exclusion of a cavil: answering with affirmation and negation together
                  P 4.7.1 | 4.7.14 | omnino vero destruunt | Secunda ibi, omnino vero destruunt | Second argument: from substantial and accidental predication
                    P 4.7.15 | 4.7.15 | - | Primo ponit conditionalem | The conditional: all predication would be accidental
                    P 4.7.15 | 4.7.19 | si vero omnia secundum accidens | Secundo probat destructionem consequentis | Destruction of the consequent: no infinite process in accidental predication
                  P 4.7.1 | 4.8.1 | amplius si contradictiones | Tertia ibi, amplius si contradictiones | Third argument: from one and diverse
                    P 4.8.1 | 4.8.1 | - | Primo ponit conditionalem et exemplificat | The conditional: all things would be one
                    P 4.8.2 | 4.8.2 | quemadmodum est | Secundo cum dicit quemadmodum est ostendit quod idem inconveniens sequitur ad duas alias positiones | The same absurdity following from two other positions
                      A 4.8.2 | 4.8.2 | - | Primo ad opinionem Protagorae | First position
                      A 4.8.3 | 4.8.3 | - | Secundo ad opinionem Anaxagorae | Second position
                    P 4.8.4 | 4.8.4 | sed dicenda | Tertio cum dicit sed dicenda probat conditionalem primo propositam esse veram | Proof of the conditional
                      P 4.8.4 | 4.8.4 | - | Et primo quantum ad hoc quod omnia affirmative dicta unum essent | All things affirmed as one
                      P 4.8.4 | 4.8.5 | et quia non est necesse | Secundo quantum ad hoc quod affirmationes a suis negationibus non distinguerentur in veritate et falsitate | Affirmations as not distinguished from their negations in truth and falsity
                  P 4.7.1 | 4.8.7 | amplius autem circa omnia | Quarta ibi, amplius autem circa omnia | Fourth argument: from the certainty of knowledge
                  P 4.7.1 | 4.9.1 | amplius igitur quomodo | Quinta ibi, amplius igitur quomodo | Fifth argument: from the notion of truth
                  P 4.7.1 | 4.9.3 | unde et maxime manifestum est | Sexta ibi, unde et maxime manifestum est | Sixth argument: from choice and avoidance
                    P 4.9.3 | 4.9.3 | - | Primo ponit rationem | The sixth argument stated
                    P 4.9.3 | 4.9.7 | si autem non scientes | Secundo excludit quamdam cavillosam responsionem | Exclusion of a captious reply
                  P 4.7.1 | 4.9.8 | amplius quia si maxime | Septima ibi, amplius quia si maxime | Seventh argument: from the degrees of falsity
                P 4.7.1 | 4.9.10 | est autem ab eadem | Secundo ostendit quod opinio Protagorae in idem redit cum praedicta positione | Protagoras's opinion as coming to the same as this position
              B 4.7.1 | 4.10.1 | est autem non idem modus | Secundo ostendit quomodo in speciali sit disputandum contra diversos | How to proceed in particular against diverse holders
                B 4.10.1 | 4.10.1 | - | Primo ostendit quod diversimode est procedendum contra diversos | Need to proceed diversely against diverse holders
                B 4.10.1 | 4.10.3 | venit autem dubitantibus | Secundo incipit procedere alio modo quam supra | Solution to the doubts of those who doubt
                  B 4.10.3 | 4.10.3 | - | Et primo quantum ad illos, qui ponebant contradictoria esse simul vera | Solution to the doubt of those who posited contradictories true together
                    P 4.10.3 | 4.10.3 | - | Primo ponit dubitationem quae movet quosdam ad concedendum contradictoria esse simul vera | The doubt: contraries coming to be from the same thing
                    P 4.10.3 | 4.10.5 | igitur ex his | Secundo solvit | Solution to the doubt
                      A 4.10.5 | 4.10.5 | - | Primo sic, dicens | First solution
                      A 4.10.6 | 4.10.6 | amplius autem | secundam solutionem ponit | Second solution
                  B 4.10.3 | 4.11.1 | similiter autem | Secundo quantum ad illos qui ponebant omnia apparentia esse vera | Removal of the doubts of those who posited that all appearances are true
                    B 4.11.1 | 4.11.1 | - | Primo ponit dubitationes, ex quibus aliqui movebantur ad praedictam positionem ponendam | The doubts that moved some to this position
                      B 4.11.1 | 4.11.1 | - | Primo ponit rationem eorum, ex qua movebantur ad ponendum omne, quod apparet, esse verum | The argument from the diversity of judgments about sensibles
                      B 4.11.1 | 4.12.1 | omnino vero propter existimare | Secundo assignat causam praedictae rationis | The cause of this argument
                        P 4.12.1 | 4.12.1 | - | Et primo ex parte sensus | The cause on the part of sense
                          P 4.12.1 | 4.12.1 | - | Primo ponit causam praedictae positionis ex parte sensus | The cause stated: understanding taken to be sense
                          P 4.12.1 | 4.12.3 | ex his Empedocles | Secundo recitat diversorum opiniones, quae in hanc causam concordaverunt | Opinions of those who agreed in this cause
                          P 4.12.1 | 4.12.9 | quare gravissimum | Tertio invehit contra eos | Invective against these philosophers
                        P 4.12.1 | 4.12.10 | huius autem opinionis causa | Secundo ex parte sensibilium | The cause on the part of sensibles
                          A 4.12.10 | 4.12.10 | - | Dicit ergo primo, quod causa opinionis praedictorum philosophorum fuit | First cause
                          A 4.12.10 | 4.12.12 | amplius autem omnium | quarum secunda ponitur, ibi, amplius autem omnium | Second cause
                    B 4.11.1 | 4.13.1 | nos autem et ad hanc orationem | Secundo removet dubitationes praedictas | Removal of these doubts
                      B 4.13.1 | 4.13.1 | - | Et primo quantum ad hoc quod ponebant de mutabilitate rerum sensibilium | Arguments against the opinion that sensible things are always changing
                        A 4.13.1 | 4.13.1 | - | Circa primum, ponit sex rationes; quarum prima talis est | First argument
                        A 4.13.2 | 4.13.2 | est etiam | secundam rationem ponit | Second argument
                        A 4.13.3 | 4.13.3 | sed haec | tertiam rationem ponit | Third argument
                        A 4.13.5 | 4.13.5 | amplius autem | quartam rationem ponit | Fourth argument
                        A 4.13.6 | 4.13.6 | amplius autem | quintam rationem ponit | Fifth argument
                        A 4.13.7 | 4.13.7 | et etiam | sextam rationem ponit | Sixth argument
                      B 4.13.1 | 4.14.1 | de veritate vero quod non est | Secundo quantum ad hoc quod dicebatur de apparentia sensuum | Refutation of the opinion that every appearance is true, and the conclusion drawn
                        P 4.14.1 | 4.14.1 | - | Primo improbat hanc opinionem | Refutation of the opinion that every appearance is true
                          P 4.14.1 | 4.14.1 | - | Primo disputat contra illos, qui praedictam positionem propter aliquam rationem vel dubitationem posuerunt | Disputation against those who held this opinion from some argument or doubt
                            A 4.14.1 | 4.14.1 | - | Circa primam sic dicit | First argument
                            A 4.14.3 | 4.14.3 | deinde dignum | secundam rationem ponit | Second argument
                            A 4.14.9 | 4.14.9 | amplius autem | tertiam rationem ponit | Third argument
                            A 4.14.10 | 4.14.10 | amplius autem | quartam rationem ponit | Fourth argument
                            A 4.14.12 | 4.14.12 | quorum unusquisque | quintam rationem ponit | Fifth argument
                            A 4.14.13 | 4.14.13 | quamvis et | sextam rationem ponit | Sixth argument
                            A 4.14.14 | 4.14.14 | et ex toto | septimam rationem ponit | Seventh argument
                          P 4.14.1 | 4.15.1 | sunt autem quidam | Secundo contra protervientes | Disputation against those who hold this opinion from obstinacy
                            P 4.15.1 | 4.15.1 | - | Primo ponit qualiter isti moventur ad hanc opinionem ponendam | How the obstinate are moved to this opinion
                            P 4.15.1 | 4.15.4 | qui vero vim in solo verbo | Secundo ostendit qualiter est resistendum | How to resist the obstinate
                              P 4.15.4 | 4.15.4 | - | Primo ostendit quod tales protervientes tendant ducere ad impossibile | The obstinate as leading to the impossible
                              P 4.15.4 | 4.15.5 | verum si non omnia | Secundo qualiter resistendum est eis apparenter | Resisting the obstinate on their own position
                              P 4.15.4 | 4.15.9 | et sicut praedictum est | Tertio qualiter eis obviandum est secundum veritatem | Meeting the obstinate according to the truth
                                A 4.15.9 | 4.15.9 | - | Et hoc duabus rationibus: quarum prima sic dicit | First argument
                                A 4.15.10 | 4.15.10 | amplius si | ponit secundam rationem | Second argument
                        P 4.14.1 | 4.15.11 | igitur quia cunctorum | Secundo inducit conclusionem intentam | Conclusion: the firmest of all opinions, that opposite statements are not true together
                          P 4.15.11 | 4.15.11 | - | Primo ponit ipsam principalem conclusionem | The principal conclusion
                          P 4.15.11 | 4.15.12 | si igitur impossibile | Secundo inducit quoddam corollarium ex ea | Corollary: contraries cannot belong to the same thing together
            B 4.7.1 | 4.16.1 | verum nec inter | Secundo contra illos qui dicunt quod contingit ea simul esse falsa | Disputation against those who posit a middle between contradictories
              B 4.16.1 | 4.16.1 | - | Primo disputat contra ipsam positionem | Disputation against the position of a middle between contradictories
                P 4.16.1 | 4.16.1 | - | Primo ponit rationes contra dictam positionem | Arguments against a middle between contradictories
                  A 4.16.2 | 4.16.2 | - | Et hoc manifestum est primo ex definitione veri vel falsi | First argument
                  A 4.16.3 | 4.16.3 | amplius autem | secundam rationem ponit | Second argument
                  A 4.16.6 | 4.16.6 | amplius omne | tertiam rationem ponit | Third argument
                  A 4.16.7 | 4.16.7 | amplius autem | quartam rationem ponit | Fourth argument
                  A 4.16.9 | 4.16.9 | amplius in | quintam rationem ponit | Fifth argument
                  A 4.16.10 | 4.16.10 | amplius in | sextam rationem ponit | Sixth argument
                  A 4.16.11 | 4.16.11 | amplius quando | septimam rationem ponit | Seventh argument
                P 4.16.1 | 4.16.12 | evenit autem quibusdam | Secundo ostendit causam, quare aliqui moti sunt ad positionem illam ponendam | Why some were moved to this position
                  P 4.16.12 | 4.16.12 | - | Primo enim ostendit quare quidam hanc opinionem posuerunt | The causes of this opinion
                    A 4.16.12 | 4.16.12 | - | quarum prima est | First cause
                    A 4.16.13 | 4.16.13 | - | Secunda est | Second cause
                  P 4.16.12 | 4.16.14 | principium autem ad hos omnes | Secundo modum disputandi contra eos | The way of disputing against such opinions: from definitions
                  P 4.16.12 | 4.16.15 | videtur autem Heracliti | Tertio ad quas opiniones philosophorum praedictae opiniones sequuntur | Opinions of philosophers these positions follow on: Heraclitus's and Anaxagoras's
              B 4.16.1 | 4.17.1 | his autem definitis | Secundo contra quasdam alias quaestiones inopinabiles, hanc et superiorem positionem comitantes | Disputation against other unthinkable positions that go with these
                P 4.17.1 | 4.17.1 | - | Et primo contra quosdam, qui destruunt principia logicae | Disputation against those who destroy the principles of logic: all true, or all false
                  P 4.17.2 | 4.17.2 | - | Primo ponit opiniones falsas circa verum et falsum | The false opinions about true and false
                  P 4.17.2 | 4.17.4 | amplius autem palam | Secundo reprobat eas | Refutation of the opinions that all are true or all false
                    A 4.17.4 | 4.17.4 | - | quarum prima talis | First argument
                    A 4.17.5 | 4.17.5 | sed ad omnes | secundam rationem ponit | Second argument
                    A 4.17.6 | 4.17.6 | amplius si | tertiam rationem ponit | Third argument
                    A 4.17.7 | 4.17.7 | contingit autem | quartam rationem ponit | Fourth argument
                P 4.17.1 | 4.17.9 | palam autem quia neque qui omnia | Secundo contra quosdam, qui destruunt principia physicae | Disputation against those who destroy the principles of nature: all at rest, or all in motion
                  P 4.17.9 | 4.17.9 | - | Primo tangit falsitatem harum opinionum | The falsity of these opinions noted
                  P 4.17.10 | 4.17.10 | nam si quiescunt | secundo ostendit has opiniones esse falsas | Proof that these opinions are false
                    P 4.17.10 | 4.17.10 | - | Et primo ostendit quod opinio sit falsa, quae ponit omnia quiescere | Falsity of the opinion that all things are at rest
                    P 4.17.11 | 4.17.11 | - | Secundo ostendit esse falsam opinionem quae ponit omnia moveri, duabus rationibus | Falsity of the opinion that all things are in motion
                      A 4.17.11 | 4.17.11 | si vero omnia | Quarum primam ponit ibi, si vero omnia | First argument
                      A 4.17.12 | 4.17.12 | amplius autem | secundam rationem ponit | Second argument
                  P 4.17.13 | 4.17.13 | sed nec omnia | tertiam rationem ponit, excludens quamdam falsam opinionem | Exclusion of the opinion that all things are at rest at one time and in motion at another | Aquinas says "tertiam rationem"; taken as the third of the three things announced at 4.17.9
  B 4.1.1 | 5.1.1 | principium dicitur aliud quidem | Secundo dicit de rebus quae sub consideratione huius scientiae cadunt | The things that fall under the consideration of this science
    B 5.1.1 | 5.1.1 | - | ideo prius distinguit intentiones nominum, quae in huius scientiae consideratione cadunt | Distinction of the senses of the names that fall under this science
      B 5.1.1 | 5.1.1 | - | Primo determinat distinctiones nominum quae significant causas | Names that signify causes, and what follows on a cause
        B 5.1.1 | 5.1.1 | - | Primo distinguit nomina significantia causas | Names that signify causes
          B 5.1.1 | 5.1.1 | - | Primo distinguit nomina significantia causas generaliter | Names that signify causes generally
            B 5.1.2 | 5.1.2 | - | Primo distinguit hoc nomen, principium | The name “principle”
              P 5.1.2 | 5.1.3 | - | Primo ponit significationes huius nominis principium | The senses of “principle”
                A 5.1.3 | 5.1.3 | - | Et ideo dicit, quod principium dicitur illud unde aliquis rem primo moveat | First sense
                A 5.1.4 | 5.1.4 | - | ideo ponit secundum modum | Second sense
                A 5.1.7 | 5.1.7 | - | Dicitur ergo primo modo principium illa pars rei, quae primo generatur | Third sense | Aquinas numbers only the second sense; he calls this the first of the senses taken from generation (5.1.6), and the next "alio modo"
                A 5.1.8 | 5.1.8 | - | Alio autem modo dicitur principium, unde incipit rei generatio, quod tamen est extra rem | Fourth sense
                A 5.1.11 | 5.1.11 | - | Et ideo alio modo dicitur principium, unde res primo innotescit | Fifth sense
              P 5.1.2 | 5.1.13 | omnium igitur principiorum | Secundo reducit omnes ad unum commune | Reduction of all the senses of “principle” to one common notion
            B 5.1.2 | 5.2.1 | causa vero dicitur | Secundo hoc nomen, causa | The name “cause”
              P 5.2.1 | 5.2.1 | - | Primo assignat species causarum | The species of causes
                P 5.2.1 | 5.2.1 | - | Circa primum duo facit. Primo enumerat diversas species causarum | The species of causes enumerated, and what follows on the species
                  P 5.2.1 | 5.2.1 | - | Circa primum duo facit. Primo enumerat diversas species causarum. Secundo manifestat | The species of causes enumerated
                    A 5.2.1 | 5.2.1 | - | uno modo dicitur causa id ex quo fit aliquid | First sense
                    A 5.2.2 | 5.2.2 | - | Alio autem modo dicitur causa, species et exemplum | Second sense
                    A 5.2.3 | 5.2.3 | - | Tertio modo dicitur causa unde primum est principium permutationis et quietis | Third sense
                    A 5.2.9 | 5.2.9 | - | Quarto modo dicitur causa finis | Fourth sense
                  P 5.2.1 | 5.2.11 | accidit autem multoties | Secundo manifestat quaedam circa species praedictas | Points that follow on the species of causes
                    A 5.2.11 | 5.2.11 | - | quorum primum est | First point
                    A 5.2.12 | 5.2.12 | et adinvicem | Secundum ponit ibi, et adinvicem | Second point
                    A 5.2.14 | 5.2.14 | amplius autem | Tertium ponit ibi, amplius autem | Third point
                P 5.2.1 | 5.3.1 | omnes vero causae dictae | Secundo reducit eas ad quatuor | Reduction of all causes to the four species
              P 5.2.1 | 5.3.7 | modi vero causarum | Secundo modos causarum | The modes of causes
                A 5.3.9 | 5.3.9 | - | Dicitur enim una prior, et altera posterior | First division
                A 5.3.11 | 5.3.11 | - | Alia divisio est causarum | Second division
                A 5.3.14 | 5.3.14 | - | Tertia distinctio est | Third division
                A 5.3.16 | 5.3.16 | - | Ulterius ponit quartam distinctionem causae | Fourth division
            B 5.1.2 | 5.4.1 | elementum vero dicitur | Tertio hoc nomen, elementum | The name “element”
              P 5.4.1 | 5.4.1 | - | Primo assignat diversos modos elementi | The senses of “element”
                P 5.4.1 | 5.4.1 | - | Primo ostendit quomodo elementum proprie dicatur | Element in the proper sense | Aquinas says the definition is shown "in quatuor" but names three examples
                  A 5.4.5 | 5.4.5 | - | Dicimus enim ipsas literas esse elementa vocis | First example
                  A 5.4.6 | 5.4.6 | - | Secundum exemplum ponit in corporibus naturalibus | Second example
                  A 5.4.7 | 5.4.7 | - | Tertium exemplum ponit in demonstrationibus | Third example
                P 5.4.1 | 5.4.8 | et transferentes elementum | Secundo quomodo dicatur transumptive | Element in a transferred sense
                  A 5.4.9 | 5.4.9 | - | quorum primus est, ut ea quae sunt maxime universalia, dicerent elementa | First sense
                  A 5.4.9 | 5.4.9 | - | Per eamdem vero rationem contingebat eis secundo | Second sense
              P 5.4.1 | 5.4.13 | omnium autem commune | Secundo ostendit quid in omnibus sit commune | What is common to all the senses of “element”
          B 5.1.1 | 5.5.1 | natura vero dicitur | Secundo distinguit quoddam nomen, quod significat quamdam causam in speciali, scilicet hoc nomen natura | The name “nature”, signifying a particular cause
            P 5.5.1 | 5.5.1 | - | Primo distinguit diversos modos, quibus natura dicitur | The senses of “nature”
              P 5.5.1 | 5.5.1 | - | Primo ponit quinque modos principales | The five principal senses of “nature”
                A 5.5.1 | 5.5.1 | - | natura dicitur uno modo generatio generatorum | First sense
                A 5.5.2 | 5.5.2 | - | secutus est modus secundus | Second sense
                A 5.5.3 | 5.5.3 | - | ut natura tertio modo dicatur | Third sense
                A 5.5.9 | 5.5.9 | - | Ex hac autem tertia ratione naturae sequitur quarta | Fourth sense
                A 5.5.12 | 5.5.12 | - | ideo supervenit quintus modus | Fifth sense
              P 5.5.1 | 5.5.14 | natura autem prima materia | Secundo ponit duos alios adiunctos duobus ultimis | Two senses of “nature” joined to the last two
                A 5.5.14 | 5.5.14 | - | quorum primus additur quarto modo | First sense
                A 5.5.15 | 5.5.15 | - | Secundus modus adiacet quinto modo praedicto | Second sense
            P 5.5.1 | 5.5.17 | ex dictis igitur | Secundo reducit omnes ad unum primum | Reduction of all the senses of “nature” to one first
        B 5.1.1 | 5.6.1 | necessarium dicitur sine quo non contingit | Secundo quoddam nomen significans quoddam quod consequitur ad causam, scilicet necessarium | The name “necessary”, signifying what follows on a cause
          P 5.6.1 | 5.6.1 | - | Primo distinguit modos necessarii | The senses of “necessary”
            A 5.6.1 | 5.6.1 | - | Primus est, secundum quod dicitur aliquid necessarium | First sense
            A 5.6.2 | 5.6.2 | et sine | Secundum modum ponit ibi, et sine | Second sense
            A 5.6.3 | 5.6.3 | amplius vim | Tertium modum ponit ibi, amplius vim | Third sense
            A 5.6.6 | 5.6.6 | amplius quod | Quartum modum ponit ibi, amplius quod | Fourth sense
          P 5.6.1 | 5.6.10 | et secundum hoc necessarium | Secundo reducit omnes ad unum primum | Reduction of all the senses of “necessary” to one first
            P 5.6.10 | 5.6.10 | - | Primo ostendit quod omnes modi necessitatis, qui in rebus inveniuntur ad hunc ultimum modum pertinent | All the senses of necessity in things as belonging to the last sense
            P 5.6.10 | 5.6.12 | amplius demonstratio | Secundo ostendit, quod secundum ultimum modum accipitur necessarium in demonstrativis | The necessary in demonstrations as taken in the last sense
            P 5.6.10 | 5.6.13 | horum quidem itaque | Tertio infert quoddam corollarium ex praemissis | Corollary on the first necessary
              A 5.6.13 | 5.6.13 | - | quarum prima est | First conclusion
              A 5.6.14 | 5.6.14 | - | Secunda conclusio | Second conclusion
              A 5.6.15 | 5.6.15 | - | Tertia conclusio est | Third conclusion
      B 5.1.1 | 5.7.1 | unum dicitur aliud secundum accidens | secundo, illorum nominum quae significant subiectum huius scientiae vel partes eius | Names that signify the subject of this science or its parts
        B 5.7.1 | 5.7.1 | - | Primo ponit sive distinguit nomina, quae significant subiectum huius scientiae | Names that signify the subject of this science
          B 5.7.1 | 5.7.1 | - | Et ideo primo distinguit hoc nomen unum | The name “one”
            P 5.7.1 | 5.7.2 | - | Primo distinguit unum in per se et per accidens | Division of one into per se and per accidens: one per accidens
              P 5.7.2 | 5.7.2 | - | Per accidens autem unum docet considerare primo in terminis singularibus | One per accidens in singular terms
              P 5.7.4 | 5.7.4 | - | manifestat consequenter in terminis universalibus quod in singularibus ostenderat | One per accidens in universal terms
            P 5.7.1 | 5.7.7 | secundum se vero unum | Secundo quot modis dicitur unum per se | One per se
              P 5.7.7 | 5.7.8 | - | Primo ostendit quot modis dicitur unum | The senses of “one”
                P 5.7.7 | 5.7.8 | - | Primo distinguit modos unius naturaliter, id est secundum conditiones in rebus inventas | The senses of “one” distinguished naturally, by conditions found in things
                  P 5.7.7 | 5.7.8 | - | Primo distinguit modos unius | The natural senses of “one”
                    P 5.7.7 | 5.7.8 | - | Primo ponit modos unius | The natural senses of “one” set out
                      A 5.7.8 | 5.7.8 | - | Quorum primus est | First sense
                      A 5.7.18 | 5.7.18 | amplius alio | Secundum modum ponit ibi, amplius alio | Second sense
                      A 5.7.20 | 5.7.20 | dicuntur autem | Tertium modum ponit ibi, dicuntur autem | Third sense
                      A 5.7.23 | 5.7.23 | amplius autem | Quartum modum ponit ibi, amplius autem | Fourth sense
                      A 5.7.24 | 5.7.24 | omnino vero | Quintum modum ponit ibi, omnino vero | Fifth sense
                    P 5.7.7 | 5.8.1 | universaliter enim quaecumque | Secundo reducit eos omnes ad unum | Reduction of the natural senses of “one” to one first
                      P 5.8.1 | 5.8.1 | - | Primo ponit reductionem praedictam | The reduction: what is wholly indivisible as most one
                      P 5.8.1 | 5.8.5 | amplius autem | Secundo super modos positos ponit alium modum unitatis | A further sense of unity, taken from division: the whole
                  P 5.7.7 | 5.8.7 | uni vero esse, est principium | Secundo vero ponit quamdam proprietatem consequentem ad unum | A property following on the one: to be a principle of number, as first measure
                P 5.7.7 | 5.8.11 | amplius autem alia | Secundo vero logice, id est secundum intentiones logicales | The senses of “one” distinguished logically: in number, species, genus, and proportion
                  A 5.8.11 | 5.8.11 | - | Numero quidem sunt unum | First sense
                  A 5.8.12 | 5.8.12 | - | Specie autem dicuntur unum | Second sense
                  A 5.8.13 | 5.8.13 | - | Unum vero genere sunt | Third sense
                  A 5.8.14 | 5.8.14 | - | Proportione vero vel analogia sunt unum | Fourth sense
              P 5.7.7 | 5.8.16 | palam autem, et quia multa | Secundo quot modis dicuntur multa | The senses of “many”
                A 5.8.16 | 5.8.16 | - | aliqua dicuntur multa propter hoc, quod non sunt continua | First sense
                A 5.8.17 | 5.8.17 | - | Alia dicuntur multa propter hoc quod materiam habent divisam secundum speciem | Second sense
                A 5.8.18 | 5.8.18 | - | Alia vero dicuntur multa quae habent rationes | Third sense
          B 5.7.1 | 5.9.1 | ens dicitur | Secundo hoc nomen ens | The name “being”
            P 5.9.1 | 5.9.1 | - | Primo distinguit ens in ens per se et per accidens | Division of being into being per se and being per accidens
            P 5.9.1 | 5.9.2 | secundum accidens quidem | Secundo distinguit modos entis per accidens | The senses of being per accidens
              A 5.9.2 | 5.9.2 | - | quorum unus est, quando accidens praedicatur de accidente | First sense
              A 5.9.2 | 5.9.2 | - | Secundus, cum accidens praedicatur de subiecto | Second sense
              A 5.9.2 | 5.9.2 | - | Tertius, cum subiectum praedicatur de accidente | Third sense
            P 5.9.1 | 5.9.5 | secundum se vero | Tertio modos entis per se | The senses of being per se
              P 5.9.5 | 5.9.5 | - | Primo distinguit ens, quod est extra animam, per decem praedicamenta | Being outside the soul, divided by the ten predicaments
              P 5.9.5 | 5.9.11 | amplius autem et esse significat | Secundo ponit alium modum entis, secundum quod est tantum in mente | Being as only in the mind: the truth of a proposition
              P 5.9.5 | 5.9.13 | amplius esse significat et ens | Tertio dividit ens per potentiam et actum | Being divided by potency and act
          B 5.7.1 | 5.10.1 | substantia dicitur | Tertio hoc nomen substantia | The name “substance”
            P 5.10.1 | 5.10.1 | - | Primo ponit diversos modos substantiae | The senses of “substance”
              A 5.10.1 | 5.10.1 | - | quorum primus est secundum quod substantiae particulares dicuntur substantiae | First sense
              A 5.10.2 | 5.10.2 | alio vero | Secundum modum ponit ibi alio vero | Second sense
              A 5.10.3 | 5.10.3 | amplius quaecumque | ponit tertium modum | Third sense
              A 5.10.5 | 5.10.5 | amplius quod | Quartum modum ponit ibi amplius quod | Fourth sense
            P 5.10.1 | 5.10.6 | accidit itaque | Secundo reducit omnes ad duos | Reduction of the senses of “substance” to two
              A 5.10.6 | 5.10.6 | - | quorum unus est secundum quod substantia dicitur id quod ultimo subiicitur in propositionibus | First sense
              A 5.10.7 | 5.10.7 | - | Sed etiam forma et species uniuscuiusque rei, dicitur tale | Second sense
        B 5.7.1 | 5.11.1 | eadem dicuntur | Secundo ea, quae significant partes subiecti | Names that signify the parts of the subject
          B 5.11.1 | 5.11.1 | - | In prima distinguit nomina, quae significant partes unius | Names that signify the parts of the one, and what follows on the one
            B 5.11.1 | 5.11.2 | - | Prima dividitur in duas. In prima distinguit nomina, quae significant partes unius | Names that signify the parts of the one
              P 5.11.2 | 5.11.2 | - | In prima distinguit nomina, quae significant primas partes unius et eius oppositi, scilicet multitudinis | The first parts of the one and of many
                P 5.11.2 | 5.11.2 | - | Primo distinguit hoc nomen idem, et ea quae ei opponuntur | “Same” and its opposites
                  P 5.11.2 | 5.11.2 | - | Primo distinguit hoc nomen idem | The name “same”
                    P 5.11.2 | 5.11.3 | - | Primo ponit modos eiusdem per accidens | The senses of “same” per accidens
                      A 5.11.3 | 5.11.3 | - | Uno modo sicut duo accidentia | First sense
                      A 5.11.3 | 5.11.3 | - | Secundo modo, quando praedicatum dicitur idem subiecto | Second sense
                      A 5.11.3 | 5.11.3 | - | Tertio modo dicuntur idem per accidens | Third sense
                    P 5.11.2 | 5.11.6 | alia vero secundum se | Secundo eiusdem per se | The senses of “same” per se
                      A 5.11.6 | 5.11.6 | - | quorum unus est secundum quod dicuntur unum illa, quorum materia est una | First sense
                      A 5.11.6 | 5.11.6 | - | Alio modo dicuntur unum, quorum substantia est una | Second sense
                  P 5.11.2 | 5.12.1 | diversa vero dicuntur | Secundo hoc nomen diversum | The name “diverse”
                    A 5.12.1 | 5.12.1 | - | Dicuntur enim aliqua diversa specie | First sense
                    A 5.12.1 | 5.12.1 | - | Quaedam vero dicuntur diversa numero | Second sense
                    A 5.12.1 | 5.12.1 | - | Quaedam vero dicuntur diversa secundum rationem substantiae | Third sense
                  P 5.11.2 | 5.12.4 | differentia vero | Tertio hoc nomen differens | The name “different”
                    A 5.12.4 | 5.12.4 | - | quorum primus est | First sense
                    A 5.12.4 | 5.12.4 | - | Secundus modus est prout differens communiter sumitur pro diverso | Second sense
                P 5.11.2 | 5.12.6 | similia dicuntur | Secundo distinguit hoc nomen simile et dissimile oppositum eius | “Like” and its opposite “unlike”
                  P 5.12.6 | 5.12.6 | - | Nam primo assignat quot modis dicitur simile | The name “like”
                    P 5.12.6 | 5.12.6 | - | Primo ostendit quot modis dicitur simile | The senses of “like”
                      A 5.12.7 | 5.12.7 | - | Uno modo, quia patiuntur idem | First sense
                      A 5.12.7 | 5.12.7 | - | Alio modo ex hoc solo, quod patiuntur aliqua plura | Second sense
                      A 5.12.7 | 5.12.7 | - | Tertio modo dicuntur similia quorum una est qualitas | Third sense
                    P 5.12.6 | 5.12.8 | et secundum quae alterari | Secundo quomodo dicatur aliquid maxime simile | What is most like
                  P 5.12.6 | 5.12.9 | opposita vero | Secundo quot modis dicitur dissimile | The name “unlike”
              P 5.11.2 | 5.12.10 | opposita dicuntur | In secunda distinguit nomina, quae significant quasdam secundarias partes | The secondary parts of the one and of many
                P 5.12.10 | 5.12.10 | - | Primo ostendit quot modis dicuntur opposita | The name “opposite”
                  P 5.12.10 | 5.12.10 | - | Primo enim dicit quot modis dicuntur opposita | The four senses of “opposite”
                  P 5.12.11 | 5.12.11 | et ex quibus | Secundo ibi et ex quibus ponit duos modos, secundum quos potest cognosci, quod aliqua sunt opposita | Two ways of knowing that things are opposites
                    A 5.12.11 | 5.12.11 | - | quorum primus est per comparationem ad motum | First way
                    A 5.12.12 | 5.12.12 | - | Secundo modo per comparationem ad subiectum | Second way
                P 5.12.10 | 5.12.13 | contraria dicuntur | Secundo quot modis dicuntur contraria | The name “contrary”
                  P 5.12.13 | 5.12.13 | - | Quorum primum est, quod assignat modos, quibus aliqua principaliter dicuntur contraria | Things said to be contraries principally
                    A 5.12.13 | 5.12.13 | - | inter quos ponit unum primum improprium | First sense
                    A 5.12.14 | 5.12.14 | - | Alium modum ponit proprium | Second sense
                  P 5.12.16 | 5.12.16 | alia vero | Secundum ponit ibi, alia vero | Things said to be contraries secondarily, by relation to the principal contraries
                  P 5.12.18 | 5.12.18 | sed quoniam | Tertium ponit ibi sed quoniam | Why these are said in many ways
                P 5.12.10 | 5.12.19 | diversa vero specie | Tertio quot modis dicuntur diversa specie | The name “diverse in species”
                  A 5.12.19 | 5.12.19 | - | quorum primus est | First sense
                  A 5.12.20 | 5.12.20 | - | Secundus est | Second sense
                  A 5.12.21 | 5.12.21 | - | Tertius modus est | Third sense
                  A 5.12.22 | 5.12.22 | - | Quartus modus est | Fourth sense
                  A 5.12.23 | 5.12.23 | - | Quintus modus est | Fifth sense
            B 5.11.1 | 5.13.1 | priora et posteriora dicuntur | In secunda, nomina, quae significant, aliquod consequens ad rationem unius, scilicet prius et posterius | The names “prior” and “posterior”, following on the notion of one
              P 5.13.1 | 5.13.1 | - | Primo assignat rationem communem prioris et posterioris | The common notion of prior and posterior
              P 5.13.1 | 5.13.2 | ut hoc quidem secundum locum | Secundo distinguit diversos modos prioris et posterioris secundum communem rationem | The senses of “prior” and “posterior”
                P 5.13.2 | 5.13.2 | - | In prima dicit quomodo dicitur aliquid esse prius secundum motum et quantitatem | Prior in motion and quantity
                  P 5.13.2 | 5.13.3 | - | Primo ostendit quomodo aliquid sit prius et posterius secundum quantitatem in rebus continuis | Prior in continuous things
                    A 5.13.3 | 5.13.3 | - | Primus modus attenditur secundum ordinem in loco | First sense
                    A 5.13.5 | 5.13.5 | - | secundus modus attenditur secundum ordinem temporis | Second sense
                    A 5.13.7 | 5.13.7 | - | tertius modus est secundum ordinem in motu | Third sense
                  P 5.13.2 | 5.13.9 | alia secundum ordinem | Secundo, quomodo in rebus discretis | Prior in discrete things: by order
                P 5.13.2 | 5.13.11 | alio vero modo | Secundo ostendit, quomodo aliquid dicitur prius altero in cognitione | Prior in knowledge
                  A 5.13.12 | 5.13.12 | - | quorum primus est secundum quod universalia sunt priora singularibus | First sense
                  A 5.13.13 | 5.13.13 | - | Secundum modum ponit | Second sense
                  A 5.13.14 | 5.13.14 | - | Tertium modum ponit | Third sense
                P 5.13.2 | 5.13.15 | alia vero secundum naturam | Tertio, quomodo dicitur aliquid altero prius in essendo | Prior in being, by nature
                  P 5.13.15 | 5.13.15 | - | Primo ponit tres modos, quibus dicitur aliquid esse prius in essendo | The three senses of “prior in being”
                    A 5.13.15 | 5.13.15 | - | Primo ratione communitatis aut dependentiae | First sense
                    A 5.13.16 | 5.13.16 | - | Secundus modus attenditur | Second sense
                    A 5.13.17 | 5.13.17 | - | Tertius modus attenditur | Third sense
                  P 5.13.15 | 5.13.18 | modo itaque quodam | Secundo reducit eos ad unum | Reduction of all the senses of “prior” to the last, chiefly the first of them
          B 5.11.1 | 5.14.1 | potestas dicitur | In secunda, nomina, quae significant partes entis | Names that signify the parts of being
            B 5.14.1 | 5.14.1 | - | Et primo secundum quod ens dividitur per actum et potentiam | The name “potency”, for being as divided by act and potency
              P 5.14.1 | 5.14.2 | - | in prima ostendit quot modis dicitur potentia | The senses of “potency” and the names that follow on it
                P 5.14.1 | 5.14.2 | - | Primo distinguit hoc nomen, potentia | “Potency” and “possible”
                  P 5.14.1 | 5.14.2 | - | Primo ponit modos potentiae | The senses of “potency”
                    A 5.14.2 | 5.14.2 | - | Quorum primus est, quod potentia dicitur principium motus et mutationis in alio inquantum est aliud | First sense
                    A 5.14.3 | 5.14.3 | alia diverso | Secundum modum ponit ibi, alia diverso | Second sense
                    A 5.14.6 | 5.14.6 | amplius alia | Tertium modum ponit ibi amplius alia | Third sense
                    A 5.14.7 | 5.14.7 | amplius quicumque | Quartum modum ponit ibi amplius quicumque | Fourth sense
                  P 5.14.1 | 5.14.8 | dicta vero potestate | Secundo modos possibilis | The senses of “possible”
                    A 5.14.8 | 5.14.8 | - | Primo autem modo potestatis respondent duo modi possibilis | First sense
                    A 5.14.9 | 5.14.9 | alio si | secundo ponit secundum modum | Second sense
                    A 5.14.12 | 5.14.12 | alio in | in tertium modum ponit hic | Third sense
                    A 5.14.13 | 5.14.13 | amplius autem | quartum modum ponit | Fourth sense
                P 5.14.1 | 5.14.14 | impotentia autem | Secundo hoc nomen, impotentia | “Impotency” and “impossible”
                  P 5.14.14 | 5.14.14 | - | Primo distinguit hoc nomen impotentia | The name “impotency”
                    P 5.14.14 | 5.14.14 | - | Primo enim ostendit communem rationem huius nominis impotentia | The common notion of impotency: privation of potency
                    P 5.14.14 | 5.14.16 | amplius autem | Secundo ostendit quot modis dicatur | The senses of “impotency”, opposed to those of potency
                  P 5.14.14 | 5.14.17 | impossibilia vero | Secundo hoc nomen impossibile | The name “impossible” | Aquinas divides this part in two, the senses and their reduction "ibi, quae vero secundum"; that reduction is the second part of the whole (5.14.1), placed there, so only the three parts of the first are kept here
                    P 5.14.17 | 5.14.17 | - | Primo dicit, quod uno modo dicuntur aliqua impossibilia secundum quod habent impotentiam praedictam | Impossible by an impotency
                    P 5.14.18 | 5.14.18 | alio modo | ponit alium modum, quo dicuntur aliqua impossibilia | Impossible by repugnance of terms
                    P 5.14.19 | 5.14.19 | contrarium vero | Tertio ibi, contrarium vero manifestat quid sit possibile oppositum impossibili secundo modo dicto | The possible opposed to the second impossible
                      A 5.14.20 | 5.14.20 | - | Dicitur enim uno modo possibile quod falsum est | First sense
                      A 5.14.20 | 5.14.20 | - | Alio modo dicitur possibile quod est verum | Second sense
                      A 5.14.20 | 5.14.20 | - | Tertio modo dicitur possibile | Third sense
              P 5.14.1 | 5.14.22 | quae vero secundum potentiam | In secunda reducit omnes ad unum primum | Reduction of all the senses of “potency” to one first: active potency
            B 5.14.1 | 5.15.1 | quantum vero dicitur quod est divisibile | Secundo, prout dividitur ens in decem praedicamenta | Names that signify the predicaments
              B 5.15.1 | 5.15.1 | - | Et primo nomen quantitatis | The name “quantity”
                P 5.15.1 | 5.15.1 | - | Primo ponit rationem quantitatis | The notion of quantity: what is divisible into parts within it
                P 5.15.2 | 5.15.2 | multitudo ergo | Secundo ibi, multitudo ergo ponit species quantitatis | The species of quantity: multitude and magnitude
                P 5.15.3 | 5.15.3 | amplius autem | Tertio ibi, amplius autem distinguit modos quantitatis | The senses of “quantity”
                  P 5.15.3 | 5.15.3 | - | Primo distinguit quantum in id quod est quantum per se | Quantity per se and per accidens
                  P 5.15.4 | 5.15.4 | eorum vero | Secundo ibi, eorum vero distinguit quantum per se | The kinds of quantity per se
                  P 5.15.8 | 5.15.8 | secundum accidens | Tertio ibi, secundum accidens distinguit modos quantitatis per accidens | The senses of quantity per accidens
                    A 5.15.8 | 5.15.8 | - | quorum unus est secundum quod aliqua dicuntur quanta per accidens | First sense
                    A 5.15.9 | 5.15.9 | - | Alio modo dicuntur aliqua quanta per accidens | Second sense
              B 5.15.1 | 5.16.1 | quale autem | Secundo nomen qualitatis | The name “quality”
                P 5.16.1 | 5.16.1 | - | Primo ponit quatuor modos qualitatis | The four senses of “quality”
                  A 5.16.1 | 5.16.1 | - | unus modus qualitatis est secundum quod qualitas dicitur differentia substantiae | First sense
                  A 5.16.3 | 5.16.3 | alio vero | Secundum ponit ibi, alio vero | Second sense
                  A 5.16.7 | 5.16.7 | amplius quaecumque | Tertio ponit ibi, amplius quaecumque | Third sense
                  A 5.16.8 | 5.16.8 | amplius secundum | Quartum ponit ibi, amplius secundum | Fourth sense
                P 5.16.1 | 5.16.10 | fere vero secundum duos modos | Secundo reducit eos ad duos | Reduction of the four senses of “quality” to two
                  A 5.16.10 | 5.16.10 | - | Horum autem unus principalissimus est primus modus | First principal sense
                  A 5.16.12 | 5.16.12 | - | Secundus modus principalis est | Second principal sense
              B 5.15.1 | 5.17.1 | ad aliquid dicuntur | Tertio distinguit modos ad aliquid | The name “relative”
                P 5.17.1 | 5.17.1 | - | Primo ponit modos eorum, quae sunt ad aliquid secundum se | Things relative of themselves
                  P 5.17.1 | 5.17.1 | - | Primo enumerat modos eorum, quae secundum se ad aliquid dicuntur | The senses of “relative of itself” enumerated
                    A 5.17.1 | 5.17.1 | - | quorum primus est secundum numerum et quantitatem | First sense
                    A 5.17.2 | 5.17.2 | - | Secundus modus est | Second sense
                    A 5.17.3 | 5.17.3 | - | Tertius modus est | Third sense
                  P 5.17.1 | 5.17.6 | dicuntur autem prima | Secundo prosequitur de eis | The senses of “relative of itself” pursued
                    P 5.17.6 | 5.17.6 | - | et primo prosequitur primum | Relatives by number
                      P 5.17.6 | 5.17.6 | - | Primo ponit relationes quae consequuntur numerum absolute | Relations that follow on number
                      P 5.17.6 | 5.17.22 | et amplius aequale | Secundo ponit relationes quae consequuntur unitatem absolute | Relations that follow on unity
                    P 5.17.6 | 5.17.23 | activa vero et passiva | Secundo prosequitur secundum | Relatives by action and passion
                      A 5.17.23 | 5.17.23 | - | Uno modo secundum potentiam activam et passivam | First sense
                      A 5.17.23 | 5.17.23 | - | secundo modo secundum actus harum potentiarum | Second sense
                    P 5.17.6 | 5.17.26 | ergo secundum numerum | Tertio tertium | Relatives as measurable to measure
                P 5.17.1 | 5.17.30 | illa vero quia sua genera | Secundo eorum, quae sunt ad aliquid ratione alterius | Things relative by reason of another
                  A 5.17.30 | 5.17.30 | - | Quorum primus est | First sense
                  A 5.17.31 | 5.17.31 | - | Secundus modus est | Second sense
                  A 5.17.32 | 5.17.32 | - | Tertius modus est | Third sense
      B 5.1.1 | 5.18.1 | perfectum vero dicitur | Tertio nominum quae significant passiones entis inquantum est ens | Names that signify the properties of being as being
        B 5.18.1 | 5.18.1 | - | In prima distinguit nomina ea quae pertinent ad perfectionem entis | Names pertaining to the perfection of being: perfection and totality
          B 5.18.1 | 5.18.1 | - | Primo distinguit nomina significantia ea quae pertinent ad perfectionem entis | Names pertaining to perfection
            B 5.18.1 | 5.18.1 | - | Primo distinguit hoc nomen perfectum | The name “perfect”
              P 5.18.1 | 5.18.2 | - | Primo ponit modos, quibus aliqua dicuntur perfecta secundum se | Things perfect of themselves
                P 5.18.1 | 5.18.2 | - | Primo ponit tres modos quibus aliquid secundum se dicitur perfectum | The three senses of “perfect of itself”
                  A 5.18.2 | 5.18.2 | - | perfectum uno modo dicitur | First sense
                  A 5.18.3 | 5.18.3 | - | Alio modo dicitur aliquid perfectum secundum virtutem | Second sense
                  A 5.18.7 | 5.18.7 | amplius quibus | Amplius quibus tertium modum ponit | Third sense
                P 5.18.1 | 5.18.8 | secundum se dicta quidem igitur | Secundo ostendit quomodo secundum hos modos aliqua diversimode perfecta dicuntur | How things are perfect in these senses in diverse ways
                  A 5.18.8 | 5.18.8 | - | Alia quidem universaliter perfecta | First way
                  A 5.18.9 | 5.18.9 | - | Alia dicuntur perfecta in aliquo genere | Second way
              P 5.18.1 | 5.18.11 | alia vero | Secundo modos, quibus aliqua dicuntur perfecta per respectum ad alia | Things perfect by relation to another
            B 5.18.1 | 5.19.1 | terminus dicitur | Secundo distinguit quaedam nomina, quae significant quasdam perfectiones perfecti | Names that signify conditions of the perfect: “term”, “per se”, and “habit”
              P 5.19.1 | 5.19.1 | - | Et ideo primo ponit hoc nomen terminus | The name “term”
                P 5.19.1 | 5.19.1 | - | Primo ponit rationem termini | The notion of a term
                P 5.19.2 | 5.19.2 | et quaecumque | Et quaecumque secundo ponit quatuor modos, quibus dicitur terminus | The senses of “term”
                  A 5.19.2 | 5.19.2 | - | quorum primus est secundum quod in qualibet specie magnitudinis | First sense
                  A 5.19.3 | 5.19.3 | - | Secundus modus est similis primo | Second sense
                  A 5.19.4 | 5.19.4 | - | Tertius modus dicitur terminus | Third sense
                  A 5.19.5 | 5.19.5 | - | Quartus modus est | Fourth sense
                P 5.19.6 | 5.19.6 | quare palam | concludit comparationem termini ad principium | Comparison of term and principle
              P 5.19.1 | 5.19.7 | et secundum quod dicitur | Secundo hoc quod dicitur per se | The name “per se”
                P 5.19.7 | 5.19.7 | - | Primo determinat de hoc, quod dicitur secundum quod | The senses of “that according to which”
                  A 5.19.7 | 5.19.7 | - | quorum primus est, prout species | First sense
                  A 5.19.8 | 5.19.8 | - | Secundus modus est | Second sense
                  A 5.19.9 | 5.19.9 | - | Tertius modus est | Third sense
                  A 5.19.10 | 5.19.10 | - | Quartus modus est | Fourth sense
                P 5.19.7 | 5.19.11 | quare secundum se | Secundo concludit modos eius, quod dicitur secundum se | The senses of “per se”
                  A 5.19.11 | 5.19.11 | - | Quorum primus est, quando definitio | First sense
                  A 5.19.12 | 5.19.12 | - | Secundus modus est | Second sense
                  A 5.19.13 | 5.19.13 | - | Tertius modus est | Third sense
                  A 5.19.14 | 5.19.14 | - | Quartus modus est | Fourth sense
                P 5.19.7 | 5.20.1 | dispositio | Tertio, quia uterque dictorum modorum secundum aliquem modum significat dispositionem, determinat de nomine dispositionis | The name “disposition”
                  A 5.20.1 | 5.20.1 | - | Quorum primus est secundum ordinem partium in loco | First sense
                  A 5.20.2 | 5.20.2 | - | Secundus modus est | Second sense
                  A 5.20.3 | 5.20.3 | - | Tertius modus est | Third sense
              P 5.19.1 | 5.20.5 | habitus vero dicitur | Tertio hoc nomen habitus | The name “habit” and names close to it
                P 5.20.5 | 5.20.5 | - | primo distinguit ipsum nomen habitus | The name “habit”
                  A 5.20.5 | 5.20.5 | - | Quorum primus est aliquid medium inter habentem et habitum | First sense
                  A 5.20.7 | 5.20.7 | - | Secundo modo dicitur habitus dispositio | Second sense
                P 5.20.5 | 5.20.8 | passio dicitur | Secundo quaedam nomina quae habent propinquam considerationem ad hoc nomen | Names close to “habit”: “passion”, “privation”, and “having”
                  P 5.20.8 | 5.20.8 | - | primo de his quae se habent ad ipsum per modum oppositionis | Names opposed to habit: “passion” and “privation”
                    P 5.20.8 | 5.20.8 | - | Unde primo determinat de passione | The name “passion”
                      A 5.20.8 | 5.20.8 | - | Uno modo dicitur qualitas, secundum quam fit alteratio | First sense
                      A 5.20.9 | 5.20.9 | - | Secundus modus est | Second sense
                      A 5.20.10 | 5.20.10 | - | Tertio modo dicuntur passiones | Third sense
                      A 5.20.11 | 5.20.11 | - | quarto modo dicuntur passiones | Fourth sense
                    P 5.20.8 | 5.20.13 | privatio dicitur | Secundo de privatione | The name “privation”
                      P 5.20.13 | 5.20.13 | - | ideo primo distinguit modos privationis ex parte aptitudinis | The senses of “privation” on the part of aptitude
                        A 5.20.13 | 5.20.13 | - | Primus modus est | First sense
                        A 5.20.14 | 5.20.14 | - | Secundus modus attenditur | Second sense
                        A 5.20.15 | 5.20.15 | - | Tertius modus attenditur | Third sense
                        A 5.20.16 | 5.20.16 | - | Quartus modus est | Fourth sense
                      P 5.20.13 | 5.20.17 | et quoties | Secundo ex parte negationis | The senses of “privation” on the part of negation
                        A 5.20.17 | 5.20.17 | - | Dicitur enim inaequale uno modo | First sense
                        A 5.20.18 | 5.20.18 | - | Secundo modo dicuntur | Second sense
                        A 5.20.19 | 5.20.19 | - | Tertio modo significatur | Third sense
                        A 5.20.20 | 5.20.20 | - | Quarto modo dicitur | Fourth sense
                        A 5.20.21 | 5.20.21 | - | Quinto modo dicitur | Fifth sense
                  P 5.20.8 | 5.20.23 | habere multipliciter dicitur | Secundo de eo quod se habet ad ipsum per modum effectus, scilicet de habere | The name “having”, an effect of habit
                    A 5.20.23 | 5.20.23 | - | quorum primus est | First sense
                    A 5.20.24 | 5.20.24 | - | Secundus modus est | Second sense
                    A 5.20.25 | 5.20.25 | - | Tertius modus est | Third sense
                    A 5.20.26 | 5.20.26 | - | Quartus modus est | Fourth sense
          B 5.18.1 | 5.21.1 | ex aliquo esse dicitur | Secundo pertinentia ad totalitatem | Names pertaining to totality
            P 5.21.1 | 5.21.1 | - | Et primo de his quae pertinent ad partem | Names pertaining to part
              P 5.21.1 | 5.21.1 | - | Primo ostendit quot modis dicitur aliquid esse ex aliquo | The senses of “from something”
                P 5.21.1 | 5.21.1 | - | Primo ponit modos, quibus aliquid ex aliquo fieri dicitur proprie et primo | From something properly and first
                  A 5.21.1 | 5.21.1 | - | Quorum primus est | First sense
                  A 5.21.2 | 5.21.2 | - | Secundo modo dicitur aliquid fieri ex alio | Second sense
                  A 5.21.3 | 5.21.3 | - | Tertio modo dicitur fieri ex aliquo | Third sense
                  A 5.21.4 | 5.21.4 | - | Quarto modo dicitur aliquod fieri ex aliquo | Fourth sense
                P 5.21.1 | 5.21.6 | alia vero si secundum partem | Secundo quo modo fit aliquid ex aliquo, sed non primo | From something, but not first: by a part
                P 5.21.1 | 5.21.7 | alia vero | Tertio quo modo fit aliquid ex aliquo non proprie | From something not properly: by order alone
              P 5.21.1 | 5.21.9 | pars dicitur uno quidem modo | Secundo quot modis dicitur pars | The senses of “part”
                A 5.21.9 | 5.21.9 | - | Primo modo pars dicitur | First sense
                A 5.21.10 | 5.21.10 | - | Secundo modo ea dicuntur partes | Second sense
                A 5.21.11 | 5.21.11 | - | Tertio modo dicuntur partes | Third sense
                A 5.21.12 | 5.21.12 | - | Quarto modo dicuntur partes | Fourth sense
            P 5.21.1 | 5.21.14 | totum dicitur | Secundo de his, quae pertinent ad totum | Names pertaining to whole
              P 5.21.14 | 5.21.14 | - | Et primo de toto in communi | Whole in general
                P 5.21.14 | 5.21.14 | - | Primo prosequitur de ipso nomine totius | The name “whole”
                  P 5.21.14 | 5.21.14 | - | Primo ponit rationem communem totius | The common notion of a whole
                  P 5.21.15 | 5.21.15 | hoc autem | Secundo ibi, hoc autem ponit duos modos totius | The two senses of “whole”: universal and integral
                  P 5.21.16 | 5.21.16 | universale quidem | Tertio ibi, universale quidem exponit praedictos modos totius | Exposition of the two senses of “whole”
                    P 5.21.16 | 5.21.16 | - | et primo primum | The universal whole
                    P 5.21.17 | 5.21.17 | continuum vero | Secundo ibi, continuum vero exponit modum secundum totius qui pertinet ad totum integrale | The integral whole
                      P 5.21.17 | 5.21.17 | - | Primo ponit rationem communem huius totius | The common notion of the integral whole
                      P 5.21.20 | 5.21.20 | horum vero | Secundo ibi, horum vero ostendit duas diversitates in isto secundo modo totius | Two diversities in the integral whole
                        A 5.21.20 | 5.21.20 | - | quarum prima est | First diversity
                        A 5.21.21 | 5.21.21 | amplius quanto | secundam diversitatem ponit | Second diversity
                P 5.21.14 | 5.21.25 | colobon autem dicitur | Secundo de eius opposito, scilicet de colobon | The name “colobon” (mutilated), the opposite of whole
                  P 5.21.25 | 5.21.26 | - | Et primo quid requiratur ex parte totius | What the mutilated requires on the part of the whole
                    A 5.21.26 | 5.21.26 | - | Primum est, ut illud totum sit quantum | First requirement
                    A 5.21.27 | 5.21.27 | - | Secundum est | Second requirement
                    A 5.21.28 | 5.21.28 | - | Tertium est | Third requirement
                    A 5.21.29 | 5.21.29 | - | Quartum est | Fourth requirement
                    A 5.21.30 | 5.21.30 | - | Quintum est | Fifth requirement
                    A 5.21.31 | 5.21.31 | - | Sextum est | Sixth requirement
                    A 5.21.32 | 5.21.32 | - | Septimum est | Seventh requirement
                  P 5.21.25 | 5.21.33 | adhuc autem neque quaelibet | secundo quid requiratur ex parte partis deficientis | What the mutilated requires on the part of the missing part
                    A 5.21.33 | 5.21.33 | - | Oportet enim primo | First condition
                    A 5.21.34 | 5.21.34 | - | Secundo, ut pars subtracta | Second condition
                    A 5.21.35 | 5.21.35 | - | Tertio vero | Third condition
              P 5.21.14 | 5.22.1 | genus dicitur | Secundo de toto quodam, scilicet de genere | The name “genus”, a kind of whole
                P 5.22.1 | 5.22.1 | - | Et primo ostendit quot modis dicitur genus | The senses of “genus”
                  A 5.22.1 | 5.22.1 | - | Primo generatio continua | First sense
                  A 5.22.2 | 5.22.2 | - | Secundo modo dicitur genus | Second sense
                  A 5.22.3 | 5.22.3 | - | Tertio modo dicitur genus | Third sense
                  A 5.22.4 | 5.22.4 | - | Quarto modo genus dicitur | Fourth sense
                P 5.22.1 | 5.22.6 | diversa vero genere | Secundo quot modis dicuntur aliqua diversa | The senses of “diverse in genus”
                  A 5.22.6 | 5.22.6 | - | Primo igitur modo dicuntur aliqua genere diversa | First sense
                  A 5.22.8 | 5.22.8 | - | Alio modo dicuntur diversa genere | Second sense
        B 5.18.1 | 5.22.10 | falsum dicitur uno modo | In secunda distinguit nomina quae pertinent ad entis defectum | Names pertaining to the defect of being: “false” and “accident”
          P 5.22.10 | 5.22.10 | - | Et primo hoc nomen falsum | The name “false”
            P 5.22.10 | 5.22.10 | - | Primo ostendit quomodo dicatur falsum in rebus | The false in things
              A 5.22.10 | 5.22.10 | - | falsum dicitur uno modo in rebus | First sense
              A 5.22.11 | 5.22.11 | - | Secundo modo dicitur falsum in rebus | Second sense
            P 5.22.10 | 5.22.12 | ratio vero falsa | Secundo quomodo in definitionibus | The false in definitions
            P 5.22.10 | 5.22.17 | sed et homo falsus | Tertio quomodo sit falsum in hominibus | The false in men
              P 5.22.17 | 5.22.17 | - | Primo ponit duos modos, quibus homo dicitur falsus | The two senses of “a false man”
                A 5.22.17 | 5.22.17 | - | quorum primus est, quod homo dicitur falsus | First sense
                A 5.22.18 | 5.22.18 | - | Secundus modus est prout homo dicitur falsus | Second sense
              P 5.22.19 | 5.22.19 | quare in | Secundo ibi, quare in excludit ex praemissis duas falsas opiniones | Exclusion of two false opinions about the false man
                A 5.22.19 | 5.22.19 | - | de quarum prima concludit ex praemissis | First opinion
                A 5.22.20 | 5.22.20 | amplius volentem | secundam falsam opinionem excludit | Second opinion
          P 5.22.10 | 5.22.21 | - | Secundo hoc nomen accidens | The name “accident”
            A 5.22.21 | 5.22.21 | - | quorum primus est, quod accidens dicitur id quod inest alicui | First sense
            A 5.22.24 | 5.22.24 | - | Secundo modo dicitur accidens | Second sense
    B 5.1.1 | 6.1.1 | principia et causae | Secundo incipit determinare de rebus, quae sub consideratione huius scientiae cadunt | Determination of the things that fall under this science
      B 6.1.1 | 6.1.1 | - | In prima ostendit per quem modum haec scientia debet determinare de ente | The way this science treats being
        B 6.1.1 | 6.1.1 | - | In prima ostendit modum tractandi de entibus, qui competit huic scientiae per differentiam ad alias scientias | The way of treating beings proper to this science, by difference from the other sciences
          P 6.1.1 | 6.1.2 | - | In prima parte ostendit differentiam huius scientiae ad alias, per hoc, quod considerat principia entis inquantum est ens | Difference from the other sciences in considering the principles of being as being
            P 6.1.2 | 6.1.2 | - | Primo ostendit quomodo haec scientia convenit cum aliis in consideratione principiorum | Agreement of this science with the others in considering principles
            P 6.1.4 | 6.1.4 | sed et omnes | Secundum ibi, sed et omnes ostendit differentiam aliarum scientiarum ad istam quantum ad considerationem principiorum et causarum | Difference of the other sciences from this one in considering principles and causes
          P 6.1.1 | 6.1.9 | quoniam vero physica | Secundo, quantum ad modum tractandi de huiusmodi principiis | Difference from the other sciences in the way of treating these principles
            P 6.1.9 | 6.1.9 | - | primo ostendit differentiam scientiae naturalis a scientiis practicis | Difference of natural science from the practical sciences
            P 6.1.9 | 6.1.13 | oportet autem quod quid erat esse | Secundo differentiam eius a scientiis speculativis, in quo ostenditur modus proprius considerationis huius scientiae | Difference of natural science from the other speculative sciences
              P 6.1.13 | 6.1.13 | - | Primo ostendit differentiam praedictam | The difference in the way of defining
                P 6.1.13 | 6.1.13 | - | Primo ostendit modum proprium definiendi naturalis philosophiae | The way of defining proper to natural philosophy: with sensible matter
                P 6.1.17 | 6.1.17 | sed est et mathematica | Secundo ibi, sed est et mathematica ostendit modum proprium mathematicae | The way proper to mathematics: things immobile and separate in notion
                P 6.1.19 | 6.1.19 | si vero est | Tertio ibi, si vero est ostendit modum proprium scientiae huius | The way proper to this science: things separate and immobile
              P 6.1.13 | 6.1.23 | quare | Secundo concludit numerum scientiarum theoricarum | The number of the theoretical sciences
                P 6.1.23 | 6.1.23 | - | Primo concludit ex praemissis, quod tres sunt partes philosophiae theoricae | Three parts of theoretical philosophy: mathematics, physics, and theology
                P 6.1.24 | 6.1.24 | non enim | secundo assignat duas rationes quare haec scientia dicatur theologia | Reasons for calling this science theology
                  A 6.1.24 | 6.1.24 | - | Quarum prima est | First reason
                  A 6.1.25 | 6.1.25 | et honorabilissimam | secundam rationem ponit | Second reason
                P 6.1.26 | 6.1.26 | dubitabit autem | tertio movetur quaedam quaestio circa praedeterminata | Question whether first philosophy is universal
                  P 6.1.26 | 6.1.26 | - | et primo movet eam | The question raised
                  P 6.1.27 | 6.1.27 | si igitur | secundo solvit | Solution to the question
        B 6.1.1 | 6.2.1 | sed quoniam ens simpliciter | In secunda removet a consideratione huius scientiae ens aliquibus modis dictum | Removal from this science of being in the senses it does not chiefly intend
          B 6.2.1 | 6.2.1 | - | Primo repetit modos quibus aliquid dicitur ens | The senses of being recalled
            A 6.2.1 | 6.2.1 | - | Uno modo dicitur aliquid ens secundum accidens | First sense
            A 6.2.1 | 6.2.1 | - | Alio modo dicitur ens, idem quod verum propositionis | Second sense
            A 6.2.1 | 6.2.1 | - | Tertio modo dicitur ens quod continet sub se figuras praedicamentorum | Third sense
            A 6.2.1 | 6.2.1 | - | Quarto modo praeter praedictos omnes | Fourth sense
          B 6.2.1 | 6.2.2 | quoniam itaque multipliciter dicitur ens | Secundo determinat naturam entis secundum duos modos de quibus principaliter non intendit | The nature of being in the two senses not chiefly intended
            B 6.2.2 | 6.2.2 | - | Et primo de ente per accidens | Being per accidens
              P 6.2.2 | 6.2.2 | - | Primo ostendit quod de ente per accidens non potest esse aliqua scientia | Proof that there is no science of being per accidens
                P 6.2.3 | 6.2.3 | - | Primo per signum | Proof by a sign: no science treats being per accidens
                P 6.2.6 | 6.2.6 | et hoc | Secundo ibi, et hoc probat idem per rationem | Proof by reason: being per accidens as being in name only
                  P 6.2.7 | 6.2.7 | - | quod autem ens per accidens sit quasi solo nomine ens, probat dupliciter | Proof that being per accidens is being as if in name only | A single part holding the two listed proofs, so they are not taken for proofs of the parent
                    A 6.2.7 | 6.2.7 | unde Plato | Primo per auctoritatem Platonis | First proof
                    A 6.2.7 | 6.2.9 | palam autem | Secunda ibi, palam autem | Second proof
              P 6.2.2 | 6.2.10 | attamen dicendum est | Secundo determinat ea quae sunt consideranda circa ens per accidens | What is to be considered about being per accidens
                P 6.2.10 | 6.2.10 | - | Primo determinat ea, quae sunt consideranda circa ens per accidens | The cause and nature of being per accidens, and why no science treats it
                  P 6.2.11 | 6.2.11 | - | Primo dicit, quod est dicendum de ente per accidens inquantum contingit de ipso tractare, tria | The three things to be said of being per accidens
                  P 6.2.12 | 6.2.12 | quoniam igitur | prosequitur tria praedicta | The three things pursued
                    P 6.2.12 | 6.2.12 | - | Et primo quae sit causa entis per accidens | The cause of being per accidens: what is for the most part
                    P 6.2.14 | 6.2.14 | quod enim | Secundo ibi, quod enim ostendit naturam entis per accidens | The nature of being per accidens: what is neither always nor for the most part
                    P 6.2.19 | 6.2.19 | quod autem | ostendit tertium praemissorum | Why there is no science of being per accidens
                P 6.2.10 | 6.3.1 | quod autem sint principia et esse | Secundo excludit quamdam opinionem, per quam removetur ens per accidens | Exclusion of the opinion that removes being per accidens: that all things come about of necessity
                  P 6.3.1 | 6.3.1 | - | Primo enim destruit praedictam opinionem | Refutation of the opinion that all things come about of necessity
                  P 6.3.1 | 6.3.11 | palam ergo quia usque ad aliquod | Secundo infert quamdam conclusionem ex praedictis | Conclusion: the causes of what is per accidens go back to a principle with no further cause
                  P 6.3.1 | 6.3.12 | sed ad principium quale | Tertio movet quamdam quaestionem quae ex praedictis occasionatur | Question of the kind of cause to which that principle belongs
            B 6.2.2 | 6.4.1 | quod autem ut verum | Secundo de ente quod est idem quod verum | Being as true | Aquinas divides this part in two at 6.4.1; its second part, "ibi, quoniam autem complexio", is the third part of 6.2.1's division, placed there; only the three parts of the first are kept here
              P 6.4.1 | 6.4.1 | - | Primo ostendit qualiter huiusmodi ens dicatur | How being as true is said: in composition and division
              P 6.4.1 | 6.4.5 | quomodo autem quod simul | Secundo respondet cuidam quaestioni | Answer to the question how the intellect understands together or apart
              P 6.4.1 | 6.4.8 | non est autem verum et falsum in rebus | Tertio manifestat quoddam quod dixerat | True and false as not in things but in the mind
          B 6.2.1 | 6.4.19 | quoniam autem complexio | Tertio ostendit quod de his modis entis principaliter non intendit | Exclusion of being per accidens and being as true from the chief consideration of this science
"""


def flat(s):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', s)).strip().lower()


def main():
    paras = json.load(open(HERE.parent / 'in/Meta.json', encoding='utf-8'))
    lec = {p['k']: p['lectio'] for p in paras}
    text = {p['k']: flat(p['la']) for p in paras}
    out, stack, counts, bad = [], [], {}, []
    for line in OUTLINE.strip('\n').split('\n'):
        depth = (len(line) - len(line.lstrip(' '))) // 2
        kind, rest = line.strip().split(' ', 1)
        f = [x.strip() for x in rest.split(' | ')]
        said, first, ibi, la, en = f[:5]
        unsure = f[5] if len(f) > 5 else None
        del stack[depth:]
        if not stack:
            nid, parent = ROOT_ID, ROOT_PARENT
        else:
            parent = stack[-1]
            if kind == 'A':
                k = counts.get((parent, 'a'), 0) + 1
                counts[(parent, 'a')] = k
                nid = f'{parent}.a{k}'
            else:
                n = counts.get(parent, 0) + 1
                counts[parent] = n
                nid = f'{parent}.{n}'
        if said not in text or first not in lec:
            bad.append(f'{nid}: bad key {said} / {first}')
        else:
            if flat(la) not in text[said]:
                bad.append(f'{nid}: la not in {said}: {la!r}')
            if ibi != '-' and flat(ibi) not in text[said]:
                bad.append(f'{nid}: ibi not in {said}: {ibi!r}')
        node = {'id': nid, 'parent': parent, 'en': en, 'la': la, 'said': said, 'first': first,
                'ibi': None if ibi == '-' else ibi, 'lectio': lec.get(first), 'broad': kind == 'B'}
        if kind == 'A':
            node['arg'] = True
        if unsure:
            node['unsure'] = unsure
        out.append(node)
        stack.append(nid)
    if bad:
        print('\n'.join(bad))
        sys.exit(1)
    (HERE / 'Meta-2.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(len(out), 'nodes')


if __name__ == '__main__':
    main()
