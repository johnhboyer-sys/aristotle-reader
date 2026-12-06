"""Builds out/EN-2.json (Aquinas on the Ethics, Books IV-VI) from the indented outline below.

Line: <indent, 2 spaces a level><flag> en | la | said | first | ibi | unsure
flag B = broad part, P = part, A = listed member (arg). first blank = said; ibi blank = null.
The three top-level lines hang on nodes of out/EN-1.json (TOPS gives their ids and parents); ids below them
extend those paths, prefixed "E2:"; listed members get a1, a2, ...
Run from the folder: python3 -I out/EN-2.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
TOPS = [  # (id, parent in EN-1), in the order the top-level lines appear
    ('E2:2.2.2.1.1.2.1.2', 'E1:2.2.2.1.1.2.1'),  # Book IV, after courage and temperance
    ('E2:2.2.2.1.1.2.2', 'E1:2.2.2.1.1.2'),      # Book V, after the virtues about the interior passions
    ('E2:2.2.2.1.2', 'E1:2.2.2.1'),              # Book VI, after the moral virtues
]

OUTLINE = r"""
B The virtues about the secondary passions, which regard man's external goods | Secundo determinat de virtutibus moralibus quae sunt circa quasdam secundarias passiones, respicientes exteriora hominis bona | 3.14.1 | 4.1.1 | dicamus autem deinceps | 4.1.1 widens the part to "other means, which regard certain secondary goods or evils", so shame, a passion, falls under it too
  B The praiseworthy means that are virtues | Et primo determinat de medietatibus laudabilibus, quae sunt virtutes | 4.1.1 | 4.1.1
    B The virtues regarding external things | Primo determinat de virtutibus respicientibus res exteriores | 4.1.1 | 4.1.1
      B The virtues regarding external goods | Primo determinat de virtutibus quae respiciunt exteriora bona | 4.1.1 | 4.1.1
        B The virtues regarding riches | Primo determinat de virtutibus respicientibus divitias | 4.1.1 | 4.1.1
          B Liberality | Primo determinat de liberalitate | 4.1.1 | 4.1.1
            B The matter of liberality and of the opposed vices | Primo inquirit materiam liberalitatis et oppositorum vitiorum | 4.1.1 | 4.1.1
              P Liberality as about money | Primo ostendit, quod liberalitas est circa pecunias | 4.1.1 | 4.1.1
                P The intention: liberality after temperance | primo dicit de quo est intentio | 4.1.1 | 4.1.2
                P Money as the matter of liberality | Secundo ostendit materiam liberalitatis | 4.1.1 | 4.1.3 | videtur enim esse
                P What is meant by money | Tertio exponit quod dixerat | 4.1.1 | 4.1.5 | pecunias autem
              P The opposed vices as about the same matter | Secundo ostendit quod circa eandem materiam sunt opposita vitia | 4.1.1 | 4.1.6 | est autem et prodigalitas
                P The opposed vices about money in common | Primo proponit in communi, quod intendit | 4.1.6 | 4.1.6
                P Illiberality as about money | ostendit specialiter de illiberalitate | 4.1.7 | 4.1.7 | illiberalitatem quidem
                P Prodigality as about money | ostendit quomodo prodigalitas se habeat circa pecunias | 4.1.8 | 4.1.8 | prodigalitatem autem
            B The acts of liberality and of the opposed vices about money | Secundo determinat actus eorum circa propriam materiam | 4.1.1 | 4.1.10 | quorum autem est aliqua utilitas
              B The liberal man | primo determinat de liberali | 4.1.10 | 4.1.10
                B The act of liberality | Primo determinat de actu liberalitatis | 4.1.10 | 4.1.10
                  B The chief act of liberality | Primo ostendit quis sit praecipuus actus liberalitatis | 4.1.10 | 4.1.10
                    P The act of liberality as the good use of money | Primo ostendit quod actus liberalitatis est bonus usus pecuniae | 4.1.10 | 4.1.10
                    P The use of money: spending and giving | ostendit quis sit usus pecuniae | 4.1.11 | 4.1.11 | usus autem
                    P Conclusion: giving as more proper to the liberal man than taking | infert quamdam conclusionem ex dictis | 4.1.12 | 4.1.12 | propter quod
                      P The conclusion stated | Et primo ponit eam | 4.1.12 | 4.1.12
                      P Confirmation of the conclusion | confirmat inductam conclusionem quinque rationibus | 4.1.13 | 4.1.13 | virtutis enim magis
                        A First argument | Quarum prima talis est | 4.1.13 | 4.1.13
                        A Second argument | Secundam rationem ponit | 4.1.14 | 4.1.14 | et gratia danti
                        A Third argument | Tertiam rationem ponit | 4.1.15 | 4.1.15 | et facilius autem
                        A Fourth argument | Quartam rationem ponit | 4.1.16 | 4.1.16 | sed et liberales dicuntur
                        A Fifth argument | Quintam rationem ponit | 4.1.17 | 4.1.17 | amantur autem maxime
                  B The quality of the acts of liberality | secundo ostendit qualis esse debeat | 4.1.10 | 4.2.1 | quae autem secundum virtutem
                    P The quality of the chief act, giving | Et primo ostendit qualis sit praecipuus actus eius | 4.2.1 | 4.2.1
                      P The liberal gift | Primo ostendit qualis debeat esse liberalitatis datio quae est praecipuus actus eius | 4.2.1 | 4.2.1
                        P The liberal gift as clothed with due circumstances | Primo ostendit, quod datio liberalis debeat debitis circumstantiis esse vestita | 4.2.1 | 4.2.1
                        P The liberal gift as pleasant | ostendit quod datio liberalis debet esse delectabilis | 4.2.2 | 4.2.2 | et haec delectabiliter
                      P Other gifts as not belonging to liberality | Secundo ostendit quod aliae dationes non pertinent ad liberalitatem | 4.2.1 | 4.2.3 | qui autem dat quibus non oportet
                        P Gifts lacking due circumstances | Et primo de dationibus quibus desunt debitae circumstantiae | 4.2.3 | 4.2.3
                        P Gifts given with sorrow | ostendit idem de dationibus quae sunt cum tristitia | 4.2.4 | 4.2.4 | neque qui triste
                    P The quality of the secondary acts: taking and keeping | Secundo quales sint actus eius secundarii | 4.2.1 | 4.2.5 | neque accipiet
                      P What the liberal man avoids in taking | Primo ostendit quid vitet liberalis in accipiendo | 4.2.5 | 4.2.5
                      P What the liberal man observes in taking | Secundo ostendit quid observet | 4.2.5 | 4.2.6 | unde autem oportet
                B Properties of liberality | Secundo ponit quasdam proprietates ipsius | 4.1.10 | 4.2.7 | liberalis autem est vehementer
                  P First property: the liberal man as exceeding in giving | Quarum prima est | 4.2.7 | 4.2.7 | | Aquinas counts four properties but divides the fourth, so all four are made parts
                  P Second property: liberality as measured by the giver's substance | Secundam proprietatem ponit | 4.2.8 | 4.2.8 | secundum substantiam autem
                  P Third property: those who inherit wealth as more liberal | Tertiam proprietatem ponit | 4.2.9 | 4.2.9 | liberaliores autem
                  P Fourth property: the liberal man as not easily rich | Quartam proprietatem ponit | 4.2.10 | 4.2.10 | ditari autem non facile
                    P The property stated | Primo ponit proprietatem | 4.2.10 | 4.2.10
                    P The property shown by a sign | manifestat quod dixerat per quoddam signum | 4.2.11 | 4.2.11 | propter quod
                    P Exclusion of a false opinion: the liberal man as careless of his goods | excludit falsam opinionem | 4.2.12 | 4.2.12 | non tamen dabit
              B The prodigal man | Secundo de prodigo | 4.1.10 | 4.3.1 | qui autem superabundat
                B The wholly prodigal man | Et primo determinat de eo, qui est totaliter prodigus | 4.3.1 | 4.3.1
                  P The prodigal man absolutely | Primo determinat de eo prodigo absolute | 4.3.1 | 4.3.1
                    P That in respect of which the prodigal man exceeds: his substance | Primo ostendit respectu cuius prodigus superabundet | 4.3.1 | 4.3.1
                    P The act of the prodigal man | Secundo ostendit qualis sit prodigi actus | 4.3.1 | 4.3.2 | liberalitate utique
                      P The act of the liberal man recalled | primo resumit ea quae dicta sunt de actu liberalis | 4.3.2 | 4.3.2
                        P The liberal man as to giving and its pleasure | Primo resumit qualiter liberalis se habeat circa ea quae principaliter ad eum pertinent | 4.3.2 | 4.3.2
                        P The liberal man as to the secondary matters of liberality | Secundo qualiter se habeat in his circa quae est secundario liberalitas | 4.3.2 | 4.3.3 | et accipiet unde oportet
                          P The liberal man as to taking | Et primo quomodo se habeat circa acceptionem | 4.3.3 | 4.3.3
                          P The liberal man as to sorrow at the loss of money | Secundo quomodo se habeat circa tristitiam | 4.3.3 | 4.3.4 | si autem praeter optimum et bene
                            P Sorrow at disordered giving | Primo ostendit quomodo tristetur de inordinata datione | 4.3.4 | 4.3.4
                            P Sorrow at money taken away | ostendit quomodo tristetur circa ablationem pecuniarum | 4.3.5 | 4.3.5 | sed etiam bene communicativus
                            P Sorrow at money wrongly kept | ostendit qualiter tristetur circa indebitam retentionem pecuniae | 4.3.6 | 4.3.6 | et magis gravatus
                      P The act of the prodigal man shown from the act of the liberal man | Secundo ostendit qualis sit actus prodigi | 4.3.2 | 4.3.7 | prodigus autem
                  B Prodigality compared with illiberality | secundo comparat prodigum illiberali | 4.3.1 | 4.3.8 | dictum est autem a nobis
                    P The opposition of prodigality and illiberality | Et primo quantum ad oppositionem | 4.3.8 | 4.3.8
                    P Illiberality as the graver sin | Secundo quantum ad quantitatem peccati | 4.3.8 | 4.4.1 | quae quidem igitur
                      A First argument | Quarum prima sumitur ex mutabilitate prodigalitatis | 4.4.1 | 4.4.1
                      A Second argument | Secundam rationem ponit | 4.4.3 | 4.4.3 | et ad medium potest venire
                      A Third argument | ponit tertiam rationem, quae sumitur ex effectu prodigalitatis | 4.4.5 | 4.4.5 | secundum hunc autem modum
                B The man partly prodigal and partly illiberal | Secundo de eo qui est partim prodigus et partim illiberalis | 4.3.1 | 4.4.6 | sed multi prodigorum
                  P How some prodigals have something of illiberality | Primo ostendit quomodo aliqui prodigi aliquid illiberalitatis habent | 4.4.6 | 4.4.6
                    P Such prodigals as bad in taking | Primo ostendit quomodo quidam prodigi male se habent in accipiendo | 4.4.6 | 4.4.6
                      P Statement that many prodigals take whence they ought not | Primo proponit quod intendit | 4.4.6 | 4.4.6
                      P Reasons why many prodigals take whence they ought not | assignat duas rationes | 4.4.7 | 4.4.7 | acceptivi autem
                        A First reason | Quarum prima talis est | 4.4.7 | 4.4.7
                        A Second reason | Secunda ratio est | 4.4.8 | 4.4.8
                    P Such prodigals as bad in giving | Secundo quomodo male se habent in dando | 4.4.6 | 4.4.9 | propter quod neque liberales
                  P Conclusions about prodigals who are partly illiberal | Secundo infert quasdam conclusiones ex dictis | 4.4.6 | 4.4.10 | propter quod intemperati
                    A First conclusion | Quarum prima est | 4.4.10 | 4.4.10
                    A Second conclusion | Secundam conclusionem ponit | 4.4.11 | 4.4.11 | prodigus quidem igitur
              B The illiberal man | Tertio de illiberali | 4.1.10 | 4.5.1 | illiberalitas autem
                P A condition of illiberality: incurable | Primo proponit quamdam conditionem illiberalitatis | 4.5.1 | 4.5.1
                  A First reason | Quarum prima est quia vita humana | 4.5.1 | 4.5.1
                  A Second reason | Secunda ratio est | 4.5.2 | 4.5.2
                P The modes or species of illiberality | Secundo distinguit illiberalitatis modos seu species | 4.5.1 | 4.5.3 | extendit autem in multum
                  P Illiberality as found in two things: excess in taking, defect in giving | Primo ostendit, quod illiberalitas attenditur secundum duo | 4.5.3 | 4.5.3
                  P The species of illiberality by defect in giving | Secundo ponit species, quae accipiuntur secundum defectum in dando | 4.5.3 | 4.5.4 | qui quidem enim in talibus
                  P The species of illiberality by excess in taking | Tertio ponit species, quae accipiuntur secundum superfluam acceptionem | 4.5.3 | 4.5.7 | hi autem rursus secundum acceptionem
                    P Those who take shamefully | Et primo quantum ad eos qui turpiter accipiunt | 4.5.7 | 4.5.7
                    P Those who take unjustly | Secundo quantum ad eos qui accipiunt iniuste | 4.5.7 | 4.5.8 | aleator quidem
                P Illiberality compared with its opposite | tertio comparat illiberalitatem ad suum oppositum | 4.5.1 | 4.5.9 | congrue utique illiberalitati
          B Magnificence | Secundo de magnificentia | 4.1.1 | 4.6.1 | videbitur autem consequens esse
            B The matter of magnificence and of the opposed vices | In prima inquirit materiam magnificentiae et oppositorum vitiorum | 4.6.1 | 4.6.1
              P The matter of magnificence | Primo ostendit, quae sit materia magnificentiae | 4.6.1 | 4.6.1
                P The matter common to magnificence and liberality: money | Primo proponit materiam communem magnificentiae et liberalitati | 4.6.1 | 4.6.1
                P The difference between magnificence and liberality as to matter | Secundo ostendit differentiam inter utrumque | 4.6.1 | 4.6.2 | non quemadmodum autem liberalitas
                  P Statement of the difference | Primo proponit differentiam | 4.6.2 | 4.6.2
                    A First difference | Quarum prima est, quod liberalitas se extendit | 4.6.2 | 4.6.2
                    A Second difference | Secunda differentia est | 4.6.2 | 4.6.2
                  P Explanation of greatness of expense | Secundo manifestat quod dixerat | 4.6.2 | 4.6.3 | magnitudo autem
                P Proof that greatness of expense belongs to magnificence | Tertio probat propositum | 4.6.1 | 4.6.4 | qui autem in parvis
              P The vices opposed to magnificence: meanness and vulgarity | Secundo ostendit, quae sint vitia ei opposita | 4.6.1 | 4.6.5 | talis autem habitus
            B The operation of magnificence and of the opposed vices about their matter | In secunda ostendit qualiter magnificentia et opposita vitia, circa propriam materiam operantur | 4.6.1 | 4.6.6 | magnificus autem scienti assimilatur
              B The magnificent man | Et primo determinat de magnificentia | 4.6.6 | 4.6.6
                B Properties of the magnificent man as to the mode of spending | Primo ponit quasdam proprietates magnifici, pertinentes ad modum expendendi | 4.6.6 | 4.6.6
                  A First property | Quarum prima est, quod magnificus assimilatur scienti | 4.6.6 | 4.6.6
                  A Second property | Secundam proprietatem ponit | 4.6.8 | 4.6.8 | consumet autem
                  A Third property | Tertiam proprietatem ponit | 4.6.9 | 4.6.9 | et adhuc delectabiliter
                  A Fourth property | Quartam proprietatem ponit | 4.6.10 | 4.6.10 | et qualiter optimum
                  A Fifth property | Quintam proprietatem ponit | 4.6.11 | 4.6.11 | necessarium autem
                  A Sixth property | Sextam proprietatem ponit | 4.6.12 | 4.6.12 | et ab aequali sumptu
                B The things on which the magnificent man spends | Secundo ostendit, in quibus magnificus expendat | 4.6.6 | 4.7.1 | est autem sumptuum
                  P The kinds of things on which the magnificent man spends | Primo ostendit in quibus expendit magnificus | 4.7.1 | 4.7.1
                    P The things on which the magnificent man chiefly spends | primo ostendit in quibus principaliter magnificus expendat | 4.7.1 | 4.7.1
                      P The chief things: the most honorable expenses | Primo ostendit, quae sunt principalia, in quibus magnificus expendit | 4.7.1 | 4.7.1
                        A First kind: divine things | Primum genus est eorum quae pertinent ad res divinas | 4.7.1 | 4.7.1
                        A Second kind: things for the public good | Secundum autem genus honorabilium sumptuum | 4.7.2 | 4.7.2
                      P The persons whom magnificent expenses befit | secundo ostendit ad quos pertineat in talibus expendere | 4.7.1 | 4.7.3 | in omnibus autem quemadmodum dictum est
                        P The persons whom magnificent expenses befit, in general | Primo ostendit in generali quibus competat tales sumptus facere | 4.7.3 | 4.7.3
                        P The persons whom magnificent expenses do not befit: the poor | secundo concludit in speciali, quibus non competat | 4.7.3 | 4.7.4 | propter quod inops quidem
                        P The persons whom magnificent expenses befit, in particular | tertio ostendit in speciali quibus competat | 4.7.3 | 4.7.5 | decet autem et eos
                      P Summary on the chief expenses | Tertio epilogat quod dictum est | 4.7.1 | 4.7.7 | maxime quidem igitur
                    P The things on which the magnificent man spends secondarily: private things | Secundo, in quibus expendat secundario | 4.7.1 | 4.7.8 | propriorum autem
                      A First degree | Quorum primus est | 4.7.8 | 4.7.8
                      A Second degree | Secundum gradum ponit | 4.7.9 | 4.7.9 | et (si) circa aliquid
                      A Third degree | Tertium gradum ponit | 4.7.10 | 4.7.10 | magnifici autem
                  P The proportion of expense to the work | secundo ostendit quomodo servat proportionem sumptuum ad ea in quibus expendat | 4.7.1 | 4.7.12 | et in singulis decens
              B The vices opposed to magnificence | Secundo de vitiis oppositis | 4.6.6 | 4.7.14 | superabundans autem et bannausus
                P The vice of excess: vulgarity | Et primo de superabundantia | 4.7.14 | 4.7.14
                P The vice of defect: meanness | Secundo de defectu | 4.7.14 | 4.7.15 | parvificus autem
                  A First property | Quarum prima est quod, cum faciat magnas expensas pro modico | 4.7.15 | 4.7.15
                  A Second property | Secunda proprietas est | 4.7.15 | 4.7.15
                  A Third property | Tertia est quod semper intendit | 4.7.15 | 4.7.15
                  A Fourth property | Quarta est quod expendit cum tristitia | 4.7.15 | 4.7.15
                  A Fifth property | Quinta est quod omnia reputat | 4.7.15 | 4.7.15
                P Both vices in common: vices, but not disgraceful | Tertio determinat communiter de utroque | 4.7.14 | 4.7.16 | sunt quidem
        B The virtues regarding honors | Secundo de his quae respiciunt honores | 4.1.1 | 4.8.1 | magnanimitas autem
          B Magnanimity, about great honors | Et primo de magnanimitate quae est circa magnos honores | 4.8.1 | 4.8.1
            B The matter of magnanimity and of the opposed vices | Primo investigat materiam magnanimitatis et oppositorum vitiorum | 4.8.1 | 4.8.1
              P Statement: magnanimity as about great things | Primo proponit quod intendit | 4.8.1 | 4.8.1
              P Explanation of the matter of magnanimity | Secundo manifestat propositum | 4.8.1 | 4.8.2 | videtur magnanimus esse
                P The matter of magnanimity in general: great things | Primo manifestat materiam magnanimitatis in generali | 4.8.2 | 4.8.2
                  P Magnanimity as about great things | primo ostendit quod magnanimitas est circa magna | 4.8.2 | 4.8.2
                    P The magnanimous man as one who thinks himself worthy of great things, being worthy | Primo proponit quod intendit | 4.8.2 | 4.8.2
                    P Worthiness of great things as required of the magnanimous man | ostendit quod ad magnanimum requiratur quod sit dignus magnis | 4.8.3 | 4.8.3 | qui enim non secundum dignitatem
                    P Thinking himself worthy of great things as required of the magnanimous man | ostendit quod magnanimus dignificet seipsum magnis | 4.8.4 | 4.8.4 | qui enim parvis dignus
                  P The opposed vices as about great things | Secundo ostendit quomodo circa eadem fiunt vitia opposita | 4.8.2 | 4.8.5 | qui autem magnis seipsum dignum facit
                    P The vice of excess about great things: vanity | primo quomodo se habet circa magna vitium quod est in excessu | 4.8.5 | 4.8.5
                    P The vice of defect about great things: pusillanimity | secundo quomodo ad hoc se habeat vitium quod est in defectu | 4.8.5 | 4.8.6 | qui autem minoribus quam dignus
                  P Magnanimity as a mean | tertio ostendit quomodo virtus in medio consistit | 4.8.2 | 4.8.7 | est autem magnanimus
                P The matter of magnanimity in particular: honors | Secundo in speciali | 4.8.2 | 4.8.8 | si autem utique magnis
                  P Magnanimity as about honors | Primo ostendit quod magnanimitas est circa honores | 4.8.8 | 4.8.8
                    P Proof by reason that magnanimity is about honors | Primo quidem per rationem | 4.8.8 | 4.8.8
                    P Proof from experience that magnanimity is about honors | manifestat propositum per experimentum | 4.8.9 | 4.8.9 | et sine ratione autem
                  P The opposed vices as about honors | secundo ostendit quomodo circa hoc se habeant vitia opposita | 4.8.8 | 4.8.10 | pusillanimis autem
                  P Magnanimity compared with the other virtues | Tertio ostendit quomodo magnanimitas se habeat ad alias virtutes | 4.8.8 | 4.8.11 | magnanimus autem siquidem
                    P Magnanimity as not without the other virtues | Primo ostendit quod magnanimitas non est sine aliis virtutibus | 4.8.11 | 4.8.11
                      P Proof by a common reason that magnanimity is not without the other virtues | Primo ostendit per rationem communem quod magnanimitas non est sine aliis virtutibus | 4.8.11 | 4.8.11
                        P The magnanimous man as best, and so having all the virtues | primo ostendit quod magnanimitas non est sine aliis virtutibus | 4.8.11 | 4.8.11
                        P What makes magnanimity a special virtue | secundo ostendit quid faciat magnanimitatem esse specialem virtutem | 4.8.11 | 4.8.12 | videtur autem esse
                        P Exclusion of the error that the magnanimous man may do injustice | tertio excludit quemdam errorem | 4.8.11 | 4.8.13 | et nequaquam utique congruit
                      P Proof from what appears in the single virtues | Secundo ostendit idem per ea quae in singulis apparent | 4.8.11 | 4.8.14 | secundum singula autem
                    P Conclusions on magnanimity and the other virtues | Secundo infert quasdam conclusiones ex dictis | 4.8.11 | 4.8.15 | videtur quidem igitur
                      A First conclusion | Quarum prima est quod magnanimitas | 4.8.15 | 4.8.15
                      A Second conclusion | Secunda conclusio est | 4.8.15 | 4.8.15
            B The acts and properties of magnanimity and of the opposed vices | Secundo determinat actus et proprietates eorum | 4.8.1 | 4.9.1 | maxime quidem igitur circa honores
              B The magnanimous man | Et primo determinat de magnanimitate | 4.9.1 | 4.9.1
                B The operation of the magnanimous man about his matter | Primo ostendit qualiter magnanimus operetur circa propriam materiam | 4.9.1 | 4.9.1
                  P The magnanimous man as to honors | Primo ostendit quomodo se habeat circa honores | 4.9.1 | 4.9.1
                    P The matter of magnanimity recalled | Primo resumit quod supra dictum est de materia magnanimitatis | 4.9.1 | 4.9.1
                    P How the magnanimous man bears himself about honors | ostendit qualiter se habeat circa huiusmodi materiam | 4.9.2 | 4.9.2 | et in magnis et studiosis
                      P The magnanimous man as to great honors | Et primo ostendit qualiter se habeat circa magnos honores | 4.9.2 | 4.9.2
                      P The magnanimous man as to small honors | ostendit quomodo se habeat circa parvos honores | 4.9.3 | 4.9.3 | eum autem qui a contingentibus
                      P The magnanimous man as to dishonor | ostendit quomodo se habeat circa inhonorationes | 4.9.4 | 4.9.4 | similiter autem
                  P The magnanimous man as to riches and the other goods of fortune | Secundo quomodo se habeat circa alia | 4.9.1 | 4.9.5 | sed adhuc, et circa divitias
                    P How the magnanimous man acts about the goods of fortune | Primo ostendit quomodo magnanimus circa talia operetur | 4.9.5 | 4.9.5
                    P How the goods of fortune contribute to magnanimity | Secundo ostendit quomodo talia conferant ad magnanimitatem | 4.9.5 | 4.9.7 | videntur autem et bonae fortunae
                      P The goods of fortune as increasing magnanimity when joined with virtue | Primo ostendit, quod conferunt ad magnanimitatem augentes eam quando sunt cum virtute | 4.9.7 | 4.9.7
                      P The goods of fortune as unable to make one magnanimous without virtue | secundo ostendit, quod sine virtute non possunt magnanimum facere | 4.9.7 | 4.9.8 | qui autem sine virtute
                B Properties of the magnanimous man | Secundo determinat proprietates magnanimi | 4.9.1 | 4.10.1 | non est autem microkindinos
                  P Properties by comparison with the matters of the virtues | Primo ponit proprietates magnanimi quae accipiuntur per comparationem ad materias virtutum | 4.10.1 | 4.10.1
                    P Properties by comparison with external things | Primo proponit proprietates magnanimi, quae accipiuntur per comparationem ad res exteriores | 4.10.1 | 4.10.1
                      P Properties as to external dangers, the matter of courage | Primo ponit proprietates magnanimi per comparationem ad exteriora pericula | 4.10.1 | 4.10.2
                        A First property | quarum prima est, quod magnanimus non est microcindinos | 4.10.2 | 4.10.2
                        A Second property | Secundam proprietatem ponit | 4.10.3 | 4.10.3 | et cum periclitetur
                      P Properties as to benefits, the matter of liberality | Secundo per comparationem ad exteriora beneficia | 4.10.1 | 4.10.4 | et potens benefacere
                        A First property | Quarum prima est, quod magnanimus est potens benefacere | 4.10.4 | 4.10.4
                        A Second property | Secundam proprietatem ponit | 4.10.5 | 4.10.5 | et retributivus plurium
                        A Third property | Tertiam proprietatem ponit | 4.10.6 | 4.10.6 | videntur autem et in memoria
                        A Fourth property | Quartam proprietatem ponit | 4.10.7 | 4.10.7 | et haec quidem
                        A Fifth property | Quintam proprietatem ponit | 4.10.8 | 4.10.8 | magnanimi autem
                      P The property as to honors, the matter of magnanimity | tertio per comparationem ad honores | 4.10.1 | 4.10.9 | et ad eos quidem qui in dignitate
                        P The property stated: great toward the great, moderate toward the middling | Primo ponit proprietatem | 4.10.9 | 4.10.9
                        P Reasons for the property | inducit duas rationes eius quod dixerat | 4.10.10 | 4.10.10 | hos quidem enim
                          A First reason | Quarum prima est quia omnis virtus | 4.10.10 | 4.10.10
                          A Second reason | Secunda ratio est quia | 4.10.11 | 4.10.11
                        P An example: strength not shown against the weak | ponit exemplum | 4.10.12 | 4.10.12 | quemadmodum ad imbecilles
                    P Properties by comparison with human acts | Secundo per comparationem ad humanos actus | 4.10.1 | 4.10.13 | et otiosum esse et tardum
                      P Properties as to himself: slow, and doing few but great things | Et primo quantum ad seipsum | 4.10.13 | 4.10.13
                      P Properties as to others | Secundo per respectum ad alios | 4.10.13 | 4.10.14 | necessarium autem manifestum
                        P Properties as to truth | Et primo quantum ad veritatem | 4.10.14 | 4.10.14
                          A First property | Quarum prima respicit interiorem affectum | 4.10.14 | 4.10.14
                          A Second property | Secundam proprietatem ponit | 4.10.15 | 4.10.15 | et curare
                          A Third property | Tertiam proprietatem ponit | 4.10.16 | 4.10.16 | et dicere et operari
                          A Fourth property | Quartam proprietatem ponit | 4.10.17 | 4.10.17 | et veridicus
                        P The property as to pleasure in living with others | Secundo quantum ad delectationem | 4.10.14 | 4.10.18 | et ad alium non posse vivere
                  P Properties from the disposition of the magnanimous man himself | Secundo ponit proprietates, quae accipiuntur secundum dispositionem ipsius magnanimi | 4.10.1 | 4.10.19 | neque admirativus
                    P Properties in the heart | Et primo ponit quasdam, quae consistunt in corde | 4.10.19 | 4.10.19
                      A First property | Quarum prima est, quod magnanimus non est promptus ad admirandum | 4.10.19 | 4.10.19
                      A Second property | Secundam proprietatem ponit | 4.10.20 | 4.10.20 | neque memor mali
                    P Properties in speech | Secundo quasdam, quae consistunt in locutione | 4.10.19 | 4.10.21 | neque humaniloquus
                      A First property | Quarum prima est, quod non multum loquitur de hominibus | 4.10.21 | 4.10.21
                      A Second property | Secundam proprietatem ponit | 4.10.22 | 4.10.22 | et de necessariis
                    P Properties in outward conduct | Tertio ponit illas, quae consistunt in exteriori conversatione | 4.10.19 | 4.10.23 | et potens possedisse
                      P The property as to external possessions | Et primo quantum ad exteriores possessiones | 4.10.23 | 4.10.23
                      P The property as to bodily movement | ponit proprietatem magnanimi quantum ad motus corporales | 4.10.24 | 4.10.24 | sed et motus lentus
              B The vices opposed to magnanimity | Secundo de oppositis vitiis | 4.9.1 | 4.11.1 | deficiens autem pusillanimus
                P What is common to both vices | primo determinat id quod est commune utrique vitio | 4.11.1 | 4.11.1
                P Each vice in itself | Secundo determinat de utroque secundum se | 4.11.1 | 4.11.2 | pusillanimus quidem enim
                  P The vice of defect: pusillanimity | Et primo de vitio quod est secundum defectum | 4.11.2 | 4.11.2
                    P The proper act of the pusillanimous man | Primo proponit proprium actum pusillanimi | 4.11.2 | 4.11.2
                    P The cause of pusillanimity | ostendit causam pusillanimitatis | 4.11.3 | 4.11.3 | et videbitur malum habere
                    P The effect of pusillanimity | ponit effectum pusillanimitatis | 4.11.4 | 4.11.4 | talis autem opinio
                  P The vice of excess: presumption | secundo de vitio quod est secundum excessum | 4.11.2 | 4.11.5 | chaymi autem
                    P The cause of presumption | Primo enim proponit causam huius vitii | 4.11.5 | 4.11.5
                    P The act of presumption: outward self-display | ponit actum huius vitii | 4.11.6 | 4.11.6 | et veste ornantur
                P The two vices compared: pusillanimity as more opposed to magnanimity | Tertio comparat unum alteri | 4.11.1 | 4.11.7 | opponitur autem magnanimitati
                  A First reason | Quarum prima est, quia in secundo habitum est | 4.11.7 | 4.11.7
                  A Second reason | Alia ratio est | 4.11.7 | 4.11.7
          B The unnamed virtue about moderate honors | Secundo de quadam virtute innominata quae est circa moderatos honores | 4.8.1 | 4.12.1 | videtur autem et circa hunc esse virtus quaedam
            P Statement that there is a virtue about moderate honors | Primo proponit esse aliquam talem virtutem | 4.12.1 | 4.12.1
            P Proof that there is a virtue about moderate honors | secundo probat quod dixerat | 4.12.1 | 4.12.2 | quemadmodum autem in acceptione
              P Proof by likeness to liberality | Et primo per rationem a simili sumptam | 4.12.2 | 4.12.2
              P Proof from the common use of speech | Secundo per communem usum loquendi | 4.12.2 | 4.12.3 | philotimum enim
                P The common use of speech about the lover of honor | Primo proponit communem usum loquendi | 4.12.3 | 4.12.3
                P Argument from that use of speech | Secundo ex eo argumentatur ad propositum | 4.12.3 | 4.12.4 | manifestum autem
            P The mean and the extremes in the virtue about moderate honors | tertio ostendit quomodo considerentur medium et extremum in hac virtute | 4.12.1 | 4.12.5 | innominata autem existente
              P The doubt about the mean and the extremes | Primo ostendit dubietatem, quae circa hoc contingit | 4.12.5 | 4.12.5
                P The doubt stated | Primo proponit dubietatem | 4.12.5 | 4.12.5
                P The truth about the mean and the extremes | ostendit qualiter in hac materia se habeat veritas circa medium et extrema | 4.12.6 | 4.12.6 | in quibus autem
                P The reason for the doubt | ostendit rationem praedictae dubietatis | 4.12.7 | 4.12.7 | laudatur igitur
              P What follows from the doubt: the extremes seem opposed only to each other | Secundo ostendit, quid ex illa dubietate sequatur | 4.12.5 | 4.12.8 | opponi autem
      B Meekness, regarding external evils | Secundo de virtute mansuetudinis, quae respicit exteriora mala | 4.1.1 | 4.13.1 | mansuetudo autem est quaedam medietas
        P Meekness and the opposed vices | Primo determinat de mansuetudine et vitiis oppositis | 4.13.1 | 4.13.1
          P The mean and the extremes about anger | Primo ostendit quomodo circa iram inveniuntur medium et extrema | 4.13.1 | 4.13.1
          P Determination of the mean and the extremes about anger | secundo de eis determinat | 4.13.1 | 4.13.2 | passio quidem enim
            P Meekness | Et primo de mansuetudine | 4.13.2 | 4.13.2
              P What belongs to meekness as a virtue | Primo ostendit quid conveniat mansuetudini secundum quod ponitur virtus | 4.13.2 | 4.13.2
              P What belongs to meekness by the property of its name | Secundo quid conveniat ei secundum nominis proprietatem | 4.13.2 | 4.13.3 | peccare autem videtur
            P The vices opposed to meekness | Secundo de vitiis oppositis | 4.13.2 | 4.13.4 | defectus autem
              P The vice of defect in anger | Et primo de vitio defectus | 4.13.4 | 4.13.4
                P Proof against the Stoics that defect of anger is sometimes blameworthy | ostendit quod defectus irae quandoque est vituperabilis triplici ratione | 4.13.5 | 4.13.5
                  A First argument | quarum primam ponit | 4.13.5 | 4.13.5 | non irasci enim
                  A Second argument | Secundam rationem ponit | 4.13.6 | 4.13.6 | et non iratus
                  A Third argument | Tertiam rationem ponit | 4.13.7 | 4.13.7 | iniuriantem autem
              P The vice of excess in anger | Secundo de vitio superabundantiae | 4.13.4 | 4.13.8 | superabundantia autem
                P The excess of anger as happening in many ways | Primo ostendit quod hoc vitium multipliciter contingit | 4.13.8 | 4.13.8
                P The species of excess in anger | Secundo determinat de speciebus ipsius | 4.13.8 | 4.13.10 | qui quidem iracundi
                  A First species: the quick-tempered | Circa quarum primam dicit | 4.13.10 | 4.13.10
                  A Second species: the bitter | Secundam speciem ponit | 4.13.11 | 4.13.11 | amari autem
                  A Third species: the hard-tempered | Tertiam speciem ponit | 4.13.12 | 4.13.12 | difficiles autem
              P The two vices compared: excess as more opposed to meekness | Tertio comparat haec duo vitia adinvicem | 4.13.4 | 4.13.13 | mansuetudini autem magis
                A First argument | Primo quidem quia in pluribus accidit | 4.13.13 | 4.13.13
                A Second argument | Secundo quia illi qui superabundant in ira | 4.13.13 | 4.13.13
        P Reply to an unspoken question: with whom and how one ought to be angry | Secundo respondet tacitae quaestioni | 4.13.1 | 4.13.14 | quod autem in prioribus dictum est
          P What cannot be determined with certainty | primo ostendit quid circa hoc non possit determinari per certitudinem | 4.13.14 | 4.13.14
          P What is plain in the matter | Secundo quid sit in hoc manifestum | 4.13.14 | 4.13.15 | sed quod quidem tale
    B The virtues regarding human acts | Secundo de virtutibus pertinentibus ad actus humanos | 4.1.1 | 4.14.1 | in colloquiis autem et convivere
      B The virtues regarding serious human acts | Et primo in seriis | 4.14.1 | 4.14.1
        B The virtue about pleasures and sorrows in serious acts: friendliness | Primo ergo determinat de virtute quae est circa delectationes et tristitias in seriosis actibus hominum | 4.14.1 | 4.14.1
          P The mean and the extremes about pleasures and sorrows in human acts | Primo ostendit circa delectationes et tristitias humanorum actuum esse medium et extrema | 4.14.1 | 4.14.1
            P The vice of excess in pleasing: the obsequious | Primo proponit vitium pertinens ad superabundantiam delectationis | 4.14.1 | 4.14.1
            P The vice of defect: the quarrelsome | ponit vitium quod pertinet ad defectum in talibus | 4.14.2 | 4.14.2 | qui autem contrario his
            P Conclusion: a praiseworthy mean habit | concludit esse quendam medium habitum laudabilem | 4.14.3 | 4.14.3 | quoniam quidem igitur
          P Determination of the mean and the extremes | Secundo determinat de eis | 4.14.1 | 4.14.4 | nomen autem non redditur
            P The mean habit | Et primo de medio | 4.14.4 | 4.14.4
              P The name of the mean habit | Primo determinat de nomine medii habitus | 4.14.4 | 4.14.4
                P The mean habit as unnamed | Primo proponit medium habitum esse innominatum | 4.14.4 | 4.14.4
                P The mean habit named by likeness to friendship | nominat ipsum per similitudinem amicitiae | 4.14.5 | 4.14.5 | assimulatur autem
                P The difference of friendliness from true friendship | ostendit differentiam huius virtutis ad veram amicitiam | 4.14.6 | 4.14.6 | differt autem ab amicitia
                  P The difference stated: without love | Primo ponit differentiam | 4.14.6 | 4.14.6
                  P Exclusion of a false understanding | Secundo excludit falsum intellectum | 4.14.6 | 4.14.7 | verumtamen et in singulis
              P Properties of the mean habit | secundo de eius proprietatibus | 4.14.4 | 4.14.8 | universaliter quidem igitur
                A First property | quarum prima sumitur ex modo colloquendi | 4.14.8 | 4.14.8
                A Second property | Secundam ponit | 4.14.9 | 4.14.9 | referens autem
                A Third property | Tertiam proprietatem ponit | 4.14.10 | 4.14.10 | horum autem
                A Fourth property | Quartam proprietatem ponit | 4.14.11 | 4.14.11 | differenter autem colloquitur
                A Fifth property | Quintam proprietatem ponit | 4.14.12 | 4.14.12 | et per se quidem
            P The extreme habits | secundo de extremis | 4.14.4 | 4.14.13 | condelectantis autem
              P The vice of excess in pleasing: the obsequious and the flatterer | Primo determinat de vitio quod pertinet ad superabundantiam delectationis | 4.14.13 | 4.14.13
              P The opposed vice: the quarrelsome | determinat de opposito vitio | 4.14.14 | 4.14.14 | qui autem omnes contristat
              P The two vices compared | comparat praedicta duo vitia adinvicem | 4.14.15 | 4.14.15 | opponi autem videntur
        B The virtue about truth in serious acts | secundo de virtute quae est circa veritatem | 4.14.1 | 4.15.1 | circa eadem autem fere est
          P The intention: the mean opposed to boasting | Primo dicit de quo est intentio | 4.15.1 | 4.15.1
            P A mean virtue opposed to boasting | Primo proponit quamdam virtutem mediam esse oppositam iactantiae | 4.15.1 | 4.15.1
            P Why the virtue about truth must be treated | Secundo ostendit, quod de hac virtute est tractandum | 4.15.1 | 4.15.2 | non malum autem
              A First reason | Circa quarum primam dicit | 4.15.2 | 4.15.2
              A Second reason | Secundam rationem ponit | 4.15.3 | 4.15.3 | et medietates
            P The difference of the virtue about truth from friendliness | Tertio ostendit differentiam huius virtutis ad praecedentem | 4.15.1 | 4.15.4 | in convivere utique
          P Determination of the virtue about truth and of the opposed vices | secundo determinat propositum | 4.15.1 | 4.15.5 | videtur utique iactator
            P The virtue and the contrary vices set out | Et primo ponit virtutem et vitia contraria | 4.15.5 | 4.15.5
              P What belongs to the mean and the extremes about truth | Primo ostendit quid pertineat ad medium et extrema in hac materia | 4.15.5 | 4.15.5
              P The marks set down as belonging to the three habits | Secundo ostendit qualiter ea, quae dicta sunt, pertineant ad medium habitum et extremos | 4.15.5 | 4.15.6 | est autem horum singula
              P The mean habit as praiseworthy, the extremes as vicious | tertio ostendit medium habitum esse laudabilem, extremos autem esse vitiosos | 4.15.5 | 4.15.7 | per se autem
            P Determination of the truthful man and of the opposed vices | Secundo determinat de eis | 4.15.5 | 4.15.8 | de utrisque autem dicemus
              P The truthful man | Et primo de virtute | 4.15.8 | 4.15.8
                P Which truthful man is meant | Primo determinat de quo veraci sit agendum | 4.15.8 | 4.15.8
                P What chiefly belongs to the truthful man | Secundo ostendit quid ad eum principaliter pertineat | 4.15.8 | 4.15.9 | videbitur utique talis
                P The extreme toward which the truthful man leans: understatement | Tertio ostendit ad quod extremum magis declinet | 4.15.8 | 4.15.10 | in minus autem
              P The vices opposed to truthfulness | Secundo de vitiis oppositis | 4.15.8 | 4.15.11 | maiora autem existentibus
                P The vice of excess: boasting | Primo determinat de vitio quod pertinet ad superabundantiam | 4.15.11 | 4.15.11
                  P The ways boasting is committed | Primo ostendit quot modis committatur vitium iactantiae quod excedit in plus | 4.15.11 | 4.15.12
                  P That by which boasting is chiefly judged: choice | Secundo ostendit secundum quid praecipue vitium iactantiae attendatur | 4.15.11 | 4.15.13 | non in potentia autem
                  P The things about which men chiefly boast | tertio ostendit in quibus vitium iactantiae praecipue committatur | 4.15.11 | 4.15.14 | qui quidem igitur gloriae gratia iactant
                P The vice of defect: irony | Secundo de vitio quod pertinet ad defectum | 4.15.11 | 4.15.16 | eyrones autem
                  P Irony compared with boasting | Primo comparat hoc vitium iactantiae | 4.15.16 | 4.15.16
                  P The diverse ways of irony | Secundo ostendit diversitatem huius vitii | 4.15.16 | 4.15.17 | maxime autem et isti
                P The opposition of the vices to the virtue | Tertio determinat de oppositione vitiorum ad virtutem | 4.15.11 | 4.15.19 | opponi autem videtur
      B The virtue regarding play: wittiness | Secundo in ludicris | 4.14.1 | 4.16.1 | existente autem requie
        P Virtue and vice as possible about play | primo ostendit quod circa ludos, potest esse virtus et vitium | 4.16.1 | 4.16.1
        P The virtue about play and the opposed vices | Secundo determinat de virtute quae circa ludos existit et de vitiis oppositis | 4.16.1 | 4.16.3 | qui quidem in derisione
          P What each of the habits about play is | Et primo ostendit quid sit circa unumquodque eorum | 4.16.3 | 4.16.3
            P The mean and the extremes in play | Primo ostendit quid sit medium et extremum in ludo | 4.16.3 | 4.16.3
              P The vice of excess: buffoonery | Primo ostendit quid pertineat ad superabundantiam | 4.16.3 | 4.16.3
              P The vice of defect: boorishness | ostendit quid sit vitium per defectum | 4.16.4 | 4.16.4 | qui autem neque ipsi
              P The mean in play | ostendit quid sit medium in ludo | 4.16.5 | 4.16.5 | moderate autem ludentes
            P These habits as belonging to diversity of character | Secundo ostendit quod hoc pertineat ad diversitatem morum | 4.16.3 | 4.16.6 | moris enim
            P An extreme sometimes taken for the mean | Tertio ostendit quod quandoque extremum accipitur pro medio | 4.16.3 | 4.16.7 | redundante autem risu
          P What properly belongs to each habit about play | Secundo ostendit quid unicuique eorum conveniat | 4.16.3 | 4.16.8 | medio autem habitui
            P What belongs to the mean: the witty man | Et primo ostendit quid proprie pertineat ad medium virtutis | 4.16.8 | 4.16.8
              P The witty man as to play in general | Primo ostendit qualiter se habeat eutrapelus universaliter circa ludum | 4.16.8 | 4.16.8
                P Statement: fitting play as belonging to the mean habit | Primo proponit, quod ad medium habitum pertinet, convenientibus ludis uti | 4.16.8 | 4.16.8
                P Reason for the statement | probat et inducit rationem ad hoc quod dixerat | 4.16.9 | 4.16.9 | est enim quaedam
                P A sign: the jests of the educated and the uneducated | inducit quoddam signum ad supradicta | 4.16.10 | 4.16.10 | videbit autem utique aliquis
              P The witty man as to jesting reproach | Secundo qualiter se habeat specialiter circa convicia iocosa | 4.16.8 | 4.16.11 | et utrum igitur
                P The question whether one reproaches well in play | Primo movet quaestionem | 4.16.11 | 4.16.11
                P Reply to the question as to the second member | respondet quaestioni quantum ad secundum membrum | 4.16.12 | 4.16.12 | vel et tale quidem
                P Something determined as to the first member: the reproaches spoken | ostendit aliquid esse determinatum quantum ad primum membrum | 4.16.13 | 4.16.13 | non utique omne
            P What belongs to the extreme of excess: the buffoon | Secundo quid ad extremum superabundantiae | 4.16.8 | 4.16.15 | bomolochus autem
            P What belongs to the extreme of defect: the boor | tertio quid pertineat ad extremum defectus | 4.16.8 | 4.16.16 | agrios autem
        P The difference of wittiness from the two preceding virtues | Tertio ostendit differentiam huius virtutis ad supradictas | 4.16.1 | 4.16.17 | tres igitur quae dictae sunt
  B The mean that is a passion, not a virtue: shame | Secundo de his quae non sunt virtutes, sed passiones | 4.1.1 | 4.17.1 | de verecundia autem
    P Shame as not a virtue | Et primo ostendit verecundiam non esse virtutem | 4.17.1 | 4.17.1
      P The genus of shame | Primo inquirit genus verecundiae | 4.17.1 | 4.17.1
        P Statement: shame as more like a passion than a habit | Primo proponit quod intendit | 4.17.1 | 4.17.1
        P Proof that shame is a passion | probat propositum dupliciter | 4.17.2 | 4.17.2 | determinatur igitur
          P Proof from the definition of shame | Primo quidem per definitionem verecundiae | 4.17.2 | 4.17.2
          P Proof from the effect of shame | probat idem per effectum verecundiae | 4.17.3 | 4.17.3 | perficitur autem circa pericula
      P The subject of shame | Secundo ostendit subiectum ipsius | 4.17.1 | 4.17.5 | non omni utique aetati
        P The age to which shame belongs | Et primo ostendit cui aetati conveniat | 4.17.5 | 4.17.5
          P Statement: shame as belonging to youth, not to every age | Primo proponit quod intendit | 4.17.5 | 4.17.5
          P Proof that shame befits youth | probat quod iuvenili aetati congruat verecundia | 4.17.6 | 4.17.6 | existimamus enim
          P Shame as not befitting old age | ostendit quod alii aetati, scilicet senili, non congruit verecundia | 4.17.7 | 4.17.7 | senem autem nullus
        P The condition of men to which shame belongs | Secundo ostendit cui conditioni | 4.17.5 | 4.17.8 | neque enim studiosi
          P Shame as not belonging to the virtuous man | Primo ostendit quod non competat virtuoso | 4.17.8 | 4.17.8
          P Exclusion of objections to shame's not belonging to the virtuous man | Secundo excludit quasdam cavillationes contra propositum | 4.17.8 | 4.17.9 | si enim sunt haec quidem
            P First objection: shame about what is base only in opinion | Quarum prima est | 4.17.9 | 4.17.9 | | Aquinas counts three objections but divides the reply to the second, so all three are made parts
            P Second objection: shame on the supposition that the virtuous man did base things | Secundam obviationem ponit | 4.17.11 | 4.17.11 | sic autem ad turpia habere
              P Shame as only about voluntary faults, which the virtuous man does not commit | Primo quidem quia verecundia, proprie loquendo, non respicit nisi voluntarios defectus | 4.17.12 | 4.17.12
              P What is good only on a supposition as not proper to the virtuous | Secundo excludit praedictam obviationem | 4.17.13 | 4.17.13 | erit autem utique
            P Third objection: shamelessness being bad, shame as virtuous | Tertiam obviationem ponit | 4.17.14 | 4.17.14 | si autem inverecundia
    P Continence as like shame: praiseworthy, but not a virtue | secundo inducit simile de continentia | 4.17.1 | 4.17.17 | non est autem neque continentia
B The virtue about external operations: justice | Secundo de iustitia quae est circa operationes exteriores | 3.14.1 | 5.1.1 | de iustitia autem et iniustitia
  B Justice properly so called | In prima determinat de iustitia proprie dicta | 5.1.1 | 5.1.1
    B The virtue of justice | Primo determinat de virtute iustitiae | 5.1.1 | 5.1.1
      P The intention: justice and injustice | Primo dicit de quo est intentio | 5.1.1 | 5.1.1
        P What is to be considered about justice | Primo dicit de quo intendat, quia de iustitia et iniustitia | 5.1.1 | 5.1.1
          A First: the operations about which justice is | Quorum primum, tangit | 5.1.2 | 5.1.2
          A Second: what kind of mean justice is | Secundum autem tangit | 5.1.2 | 5.1.2
          A Third: between what things the mean is | Tertium autem tangit | 5.1.2 | 5.1.2
        P The mode of treating justice | ostendit secundum quem modum tractanda sunt praedicta | 5.1.3 | 5.1.3 | intentio autem
      B The treatment of justice | Secundo exequitur propositum | 5.1.1 | 5.1.4 | videmus utique
        B Particular justice distinguished from legal justice | Primo distinguit iustitiam particularem a iustitia legali | 5.1.4 | 5.1.4
          B Division of justice into legal and particular | Primo dividit iustitiam in legalem et particularem | 5.1.4 | 5.1.4
            P What the names justice and injustice signify | Primo ostendit quid significetur nomine iustitiae vel iniustitiae | 5.1.4 | 5.1.4
              P Description of justice and injustice | Primo notificat iustitiam et iniustitiam | 5.1.4 | 5.1.4
              P The description shown to be fitting | Secundo ostendit notificationem esse convenientem | 5.1.4 | 5.1.6 | neque enim eundem habet
              P Corollary: one opposite known from the other | Tertio infert corollarium ex dictis | 5.1.4 | 5.1.8 | multoties quidem igitur
            P The distinction of justice and injustice | Secundo distinguit utrumque | 5.1.4 | 5.1.9 | consequitur autem
              P The division set down | Et primo ponit divisionem | 5.1.9 | 5.1.9
                P The manifold sense of injustice as showing that of justice | Primo ostendit, quod multiplicitas iniustitiae manifestat multiplicitatem iustitiae | 5.1.9 | 5.1.9
                P The kind of manifold sense: a hidden equivocation | ostendit qualis sit horum multiplicitas | 5.1.10 | 5.1.10 | videtur autem multipliciter
                P The number of senses: the lawless, the grasping, the unequal | ostendit quot modis praedicta dicantur | 5.1.11 | 5.1.11 | sumatur autem iniustus
              P The members of the division explained | secundo manifestat membra divisionis | 5.1.9 | 5.1.13 | quia autem avarus
                P The grasping man as unjust | Et primo ostendit qualiter avarus dicatur iniustus | 5.1.13 | 5.1.13
                P The unequal man as unjust | manifestat quomodo inaequalis dicatur iniustus | 5.1.14 | 5.1.14 | iniustus autem
                P The lawless man as unjust | manifestat quomodo iniustus dicitur illegalis | 5.1.15 | 5.1.15 | et illegalis
          B Legal justice | Secundo ostendit quae et qualis sit iustitia legalis | 5.1.4 | 5.2.1 | quia autem illegalis
            P The legal just, the object of legal justice | Et primo determinat de ipso iusto legali, quod est obiectum legalis iustitiae | 5.2.1 | 5.2.1
              P The legal just as determined by law | Primo ostendit, quod iustum legale determinatur secundum legem | 5.2.1 | 5.2.1
              P What things law determines | Secundo ostendit qualia sunt illa, quae lege determinantur | 5.2.1 | 5.2.3 | leges autem dicunt
                P The end for which law determines: the common good | primo ostendit respectu cuius finis aliquid lege statuatur | 5.2.3 | 5.2.3
                P The things about which law determines: the acts of all the virtues | secundo ostendit de quibus aliquid statuatur lege | 5.2.3 | 5.2.5 | praecipit autem lex
            P Legal justice itself | Secundo determinat de ipsa legali iustitia | 5.2.1 | 5.2.7 | ipsa quidem igitur
              P The condition of legal justice: perfect virtue in relation to another | Primo ostendit conditionem legalis iustitiae | 5.2.7 | 5.2.7
              P Legal justice compared with the other virtues | Secundo ostendit qualiter legalis iustitia se habeat ad alias virtutes | 5.2.7 | 5.2.8 | in iustitia autem
                P Statement: legal justice as comprising every virtue, and most perfect | Primo proponit quod intendit | 5.2.8 | 5.2.8
                P Explanation of the statement | Secundo manifestat propositum | 5.2.8 | 5.2.9 | perfecta autem est
                  P Legal justice as most perfect virtue | Et primo quod iustitia legalis sit virtus maxime perfecta | 5.2.9 | 5.2.9
                  P Legal justice as comprising every virtue | Secundo quod comprehendat omnem virtutem | 5.2.9 | 5.2.12 | haec quidem igitur iustitia
                P A doubt: how legal justice differs from virtue | Tertio determinat quiddam quod poterat esse dubium ex praedictis | 5.2.8 | 5.2.13 | quid autem differt virtus
          B Particular justice as something besides legal justice | Tertio ostendit, quod praeter iustitiam legalem est quaedam particularis iustitia | 5.1.4 | 5.3.1 | quaerimus autem eam
            P Statement: particular justice, a part of virtue, is sought | Primo proponit quod intendit | 5.3.1 | 5.3.1
            P Proof of the statement | Secundo ostendit propositum | 5.3.1 | 5.3.2 | signum autem
              P Proof that there is a justice that is a particular virtue | primo ostendit quod praeter iustitiam legalem quae est omnis virtus est quaedam iustitia quae est particularis virtus | 5.3.2 | 5.3.2
                A First argument | Quarum prima sumitur secundum separationem iniustitiae ab aliis malitiis | 5.3.2 | 5.3.2
                A Second argument | Secundam rationem ponit | 5.3.4 | 5.3.4 | adhuc si hic quidem
                A Third argument | Tertiam rationem ponit | 5.3.5 | 5.3.5 | adhuc circa alias quidem
              P Why particular justice shares the name with legal justice | secundo assignat rationem quare communicat in nomine cum iustitia legali | 5.3.2 | 5.3.6 | univoca quoniam diffinitio
                P The agreement of particular with legal justice | Primo enim assignat rationem huius ex convenientia particularis iustitiae cum legali | 5.3.6 | 5.3.6
                P The difference of particular from legal justice | Secundo ostendit differentiam inter ea | 5.3.6 | 5.3.7 | sed haec quidem
            P Summary, and what remains to be said | tertio epilogat quae dicta sunt et ostendit quae restant dicenda | 5.3.1 | 5.3.8 | quoniam quidem igitur sunt iustitiae plures
              P Summary in general | Et primo proponit hoc in generali | 5.3.8 | 5.3.8
              P Summary in particular | Secundo resumit in speciali | 5.3.8 | 5.3.9 | determinatum est utique
                P The division of the just and the unjust recalled | Et primo resumit id quod dictum est de divisione iusti et iniusti | 5.3.9 | 5.3.9
                P The twofold justice, according to the twofold just | resumit quod secundum duplex iustum est duplex iustitia | 5.3.10 | 5.3.10 | secundum quidem igitur
                P Which justice is to be treated | ostendit de qua harum sit agendum | 5.3.11 | 5.3.11 | itaque de ea
                  P Particular justice as to be treated | Primo dicit quod agendum est infra de iustitia particulari | 5.3.11 | 5.3.11
                  P Legal justice as not to be treated here | ostendit quod non est hic agendum de iustitia legali | 5.3.12 | 5.3.12 | secundum quidem igitur
                  P A doubt: whether the good man and the good citizen are the same | movet quandam dubitationem | 5.3.13 | 5.3.13 | factiva autem totius
        B Particular justice | Secundo determinat de iustitia particulari, de qua principaliter intendit | 5.1.4 | 5.4.1 | eius autem quae secundum partem
          B Particular justice in common, by comparison with its proper object | In prima determinat de iustitia particulari in communi per comparationem ad proprium obiectum | 5.4.1 | 5.4.1
            B Division of particular justice | Primo dividit iustitiam particularem | 5.4.1 | 5.4.1
              P Distributive justice | Primo proponit unam speciem particularis iustitiae | 5.4.1 | 5.4.1
              P Commutative justice | ponit secundam speciem particularis iustitiae | 5.4.2 | 5.4.2 | una autem
              P Subdivision of commutative justice by the difference of exchanges | subdividit iustitiam commutativam secundum differentiam commutationum | 5.4.3 | 5.4.3 | huius autem partes
                P Voluntary and involuntary exchanges | Primo enim dicit, quod iustitiae commutativae sunt duae partes | 5.4.3 | 5.4.3
                P Subdivision of involuntary exchanges: secret and violent | subdividit alterum membrum commutationum | 5.4.4 | 5.4.4 | involuntariarum autem
            B The mean in particular justice | Secundo ostendit qualiter in ea accipiatur medium | 5.4.1 | 5.4.6 | quia autem et iniustus inaequalis
              B The just as a mean | Primo ostendit quomodo iustum sit medium | 5.4.6 | 5.4.6
                B How the just mean is determined in each justice | Primo ostendit quomodo determinetur iustum in medio existens secundum utramque iustitiam | 5.4.6 | 5.4.6
                  B The just mean in distributive justice | Primo ostendit, quomodo accipiatur iustum in medio, secundum iustitiam distributivam | 5.4.6 | 5.4.6
                    B Proof that the mean of distributive justice lies in a proportionality | Primo probat, quod medium iustitiae distributivae accipiatur secundum quamdam proportionalitatem | 5.4.6 | 5.4.6
                      P Proof from the nature of justice | Primo ostendit propositum ex ipsa ratione iustitiae | 5.4.6 | 5.4.7
                        P The just as a mean | Primo ostendit ex ipsa ratione iustitiae, quod iustum sit quoddam medium | 5.4.6 | 5.4.7
                        P The just as a mean according to a proportionality | Secundo ostendit quod sit medium, secundum aliquam proportionalitatem | 5.4.6 | 5.4.8 | est autem aequale
                      P Proof from the nature of worth | Secundo ex ratione dignitatis | 5.4.6 | 5.4.10 | adhuc ex eo
                    B The proportionality of distributive justice | Secundo ostendit qualis sit illa proportionalitas | 5.4.6 | 5.5.1 | est ergo iustum proportionale
                      P The just according to a proportionality | Primo ostendit quomodo iustum accipiatur secundum quamdam proportionalitatem | 5.5.1 | 5.5.1
                        P Things premised about proportionality in common | Primo praemittit quaedam de proportionalitate in communi | 5.5.1 | 5.5.1
                          A First premise: proportionality in every kind of number | Quorum primum, est quod non inconvenienter iustum dicitur esse secundum proportionalitatem | 5.5.1 | 5.5.1
                          A Second premise: proportionality in at least four terms | Secundum ponit | 5.5.3 | 5.5.3 | et in quatuor minimis
                        P The distributive just as consisting in a proportionality | Secundo ostendit quomodo iustum distributivum in proportionalitate quadam consistit | 5.5.1 | 5.5.4 | est autem et iustum in quatuor
                        P The kind of proportionality of the distributive just | Tertio ostendit qualis sit proportionalitas secundum quam attenditur iustum in distributiva iustitia | 5.5.1 | 5.5.7 | vocant autem talem
                          P The proportionality as geometrical | Primo dicit quod praedicta proportionalitas quae attenditur secundum aequalitatem proportionum, a mathematicis vocatur geometrica | 5.5.7 | 5.5.7
                          P The proportionality as not continuous | dicit quod ista proportionalitas quae attenditur in iustitia distributiva non potest esse continua | 5.5.8 | 5.5.8 | est autem non continua
                      P The unjust as outside that proportionality | Secundo ostendit quomodo iniustum praeter illam proportionalitatem accipiatur | 5.5.1 | 5.5.9 | iustum quidem igitur
                  B The just mean in commutative justice | secundo quomodo accipiatur secundum iustitiam commutativam | 5.4.6 | 5.6.1 | reliqua autem una
                    P Commutative justice as a species besides distributive | Primo ostendit esse quamdam speciem iustitiae praeter distributivam | 5.6.1 | 5.6.1
                    B The difference of commutative from distributive justice | Secundo ostendit differentiam huius ad illam | 5.6.1 | 5.6.2 | hoc autem iustum
                      P Statement: the commutative just as of another species | Primo proponit quod intendit | 5.6.2 | 5.6.2
                      P The difference assigned | assignat differentiam | 5.6.3 | 5.6.3 | distributivum quidem enim
                        P What belongs to distributive justice: geometrical proportionality | Et primo resumit quid pertineat ad distributivam iustitiam | 5.6.3 | 5.6.3
                        P What belongs to commutative justice: arithmetical proportionality | Secundo ostendit quid pertineat ad iustitiam commutativam | 5.6.3 | 5.6.4 | in commutationibus autem
                          P The commutative just as equal by arithmetical proportionality | Primo ostendit quid pertineat ad iustitiam commutativam | 5.6.4 | 5.6.4
                          P Explanation by an example | Secundo manifestat per exemplum | 5.6.4 | 5.6.6 | etenim cum hic quidem vulneretur
                            P The example of personal injury | Et primo proponit exemplum | 5.6.6 | 5.6.6
                            P A doubt removed about the names gain and loss | Secundo removet quoddam dubium | 5.6.6 | 5.6.7 | dicitur enim ut simpliciter
                          P Corollaries from what has been said | Tertio infert quaedam corollaria ex dictis | 5.6.4 | 5.6.8 | quare pluris quidem et minoris
                            A First conclusion, on the part of the just | Primam quidem ex parte ipsius iusti | 5.6.8 | 5.6.8
                            A Second conclusion, on the part of the judge | secundam ex parte iudicis | 5.6.8 | 5.6.9 | propter quod
                    B How the mean is taken in commutative justice | Tertio ostendit qualiter accipiatur medium in hac iustitiae specie | 5.6.1 | 5.7.1 | et quemadmodum linea
                      P The mean of commutative justice shown | Primo ostendit propositum | 5.7.1 | 5.7.1
                        P The mean about the same things | Primo ostendit quomodo inveniatur medium commutativae iustitiae circa easdem res | 5.7.1 | 5.7.1
                          P An example: the divided line | Primo inducit exemplum ad ostendendum qualiter accipiatur medium in commutativa iustitia | 5.7.1 | 5.7.1
                            P The example set out | Primo proponit exemplum ad propositum ostendendum | 5.7.1 | 5.7.2
                            P The example as fitting, from the manner of speaking | Secundo ostendit convenientiam exempli ex ipso modo loquendi | 5.7.1 | 5.7.3 | propter quod, et nominatur
                          P Explanation of the example | Secundo manifestat quod dixerat | 5.7.1 | 5.7.4 | si enim duobus aequalibus
                            P The explanation given | Et primo manifestat quod dictum est | 5.7.4 | 5.7.4
                            P The explanation set out in terms | Secundo exponit in terminis | 5.7.4 | 5.7.6 | aequales in quibus
                        P The mean about the things of diverse arts | Secundo, quomodo inveniatur circa res diversarum artium | 5.7.1 | 5.7.7 | est autem et in aliis artibus
                      P The origin of the names loss and gain | Secundo manifestat originem horum nominum damnum et lucrum quibus usus fuerat | 5.7.1 | 5.7.8 | venerunt autem et nomina haec
                B Exclusion of the opinion that the just is nothing but reciprocation | Secundo excludit errorem | 5.4.6 | 5.8.1 | videtur autem aliquibus
                  P The erroneous opinion: the just as reciprocation | Primo proponit sententiam erroneam | 5.8.1 | 5.8.1
                  B Refutation of the opinion that the just is reciprocation | Secundo improbat eam | 5.8.1 | 5.8.2 | et contrapassum autem
                    P Refutation as to distributive justice | Primo quidem quantum ad distributivam iustitiam | 5.8.2 | 5.8.2
                    P Refutation as to commutative justice | improbat praedictam positionem quantum ad iustitiam commutativam | 5.8.3 | 5.8.3 | neque in directivum
                      P What the holders of the opinion meant of commutative justice | Et primo proponit quod de hac iustitia intendebant | 5.8.3 | 5.8.3
                      P Refutation of reciprocation as the commutative just | improbat quod dictum est, duabus rationibus | 5.8.4 | 5.8.4 | multis enim in locis
                        A First argument | Circa quarum primam dicit | 5.8.4 | 5.8.4
                        A Second argument | Secundam rationem ponit | 5.8.6 | 5.8.6 | adhuc involuntarium
                  B Where and how reciprocation is just | Tertio ostendit in quibus et qualibus habeat veritatem | 5.8.1 | 5.8.7 | sed in communicationibus quidem
                    P Reciprocation in exchanges as according to proportionality | Primo ostendit, quod contrapassum oportet fieri in commutationibus secundum proportionalitatem | 5.8.7 | 5.8.7
                      P Statement of reciprocation according to proportionality | Primo proponit quod intendit | 5.8.7 | 5.8.7
                      P Proof: by proportional return citizens stay together | Secundo probat propositum | 5.8.7 | 5.8.9 | per contrafacere, enim
                    P The form of the proportionality: cross-conjunction | Secundo manifestat formam huius proportionalitatis | 5.8.7 | 5.8.11 | facit enim retributionem
                      P The form in the builder and the shoemaker | Et primo proponit ipsam in coriario et aedificatore | 5.8.11 | 5.8.11
                      P The same form in the other arts | secundo ostendit idem esse in aliis artibus | 5.8.11 | 5.8.13 | est autem hoc
                    B How the form of proportionality can be kept | Tertio ostendit quomodo talis forma observari possit | 5.8.7 | 5.9.1 | propter quod omnia comparabilia
                      P How the form is kept | Et primo ostendit propositum | 5.9.1 | 5.9.1
                        P The need to measure all things by one measure | Primo ostendit, quod ad praedictam formam proportionalitatis observandum necesse est omnia commensurare | 5.9.1 | 5.9.1
                          P That by which all things are measured: money | Primo proponit quid sit illud per quod omnia commensurantur | 5.9.1 | 5.9.2
                          P How measuring by money is done in exchanges | Secundo ostendit quomodo talis commensuratio in commutationibus fiat | 5.9.1 | 5.9.3 | quanta quaedam utique
                          P The reason for measuring by money: need | Tertio assignat rationem praedictae commensurationis | 5.9.1 | 5.9.4 | oportet enim uno aliquo
                        P Just reciprocation in exchanges by measuring with money | secundo ostendit quomodo per huiusmodi commensurationem fiat iuste contrapassum in commutationibus | 5.9.1 | 5.9.6 | erit utique contrapassum
                          P Just reciprocation shown | Et primo manifestat propositum | 5.9.6 | 5.9.6
                          P Just reciprocation set out in terms | Secundo ponit in terminis | 5.9.6 | 5.9.7 | agricola a
                      P Clarification of what has been said | Secundo manifestat quaedam, quae dicta sunt | 5.9.1 | 5.9.8 | quoniam autem indigentia
                        P How things are measured | Et primo manifestat quomodo res mensurentur | 5.9.8 | 5.9.8
                          P Need as the measure in truth | Primo ostendit quod necessitas sit mensura secundum rei veritatem | 5.9.8 | 5.9.8
                          P Money as the measure by law | Secundo quomodo denarius sit mensura secundum legis positionem | 5.9.8 | 5.9.9 | pro futura autem
                        P How things so measured are exchanged | secundo quomodo commensuratae commutentur | 5.9.8 | 5.9.11 | propter quod oportet
                          P The exchange of things measured by money | Primo ostendit qualiter fit commutatio rerum quae denariis mensurantur | 5.9.11 | 5.9.11
                          P The way money measures | Secundo ostendit secundum quam rationem denarii mensurent | 5.9.11 | 5.9.12 | secundum veritatem quidem
                          P The exchange set out in terms | Tertio ponit quod dictum est in terminis | 5.9.11 | 5.9.13 | domus in quo a
              B Justice as a mean | Secundo, quomodo iustitia sit medium | 5.4.6 | 5.10.1 | determinatis autem his
                P Statement of how justice is a mean | Primo proponit quod intendit | 5.10.1 | 5.10.1
                  P The operation of justice as a mean between doing and suffering injustice | primo proponit quomodo operatio iustitiae sit medium | 5.10.1 | 5.10.1
                  P Justice itself as a mean, not between two vices | Secundo, quomodo ipsa iustitia sit medium | 5.10.1 | 5.10.2 | iustitia autem medietas
                P Proof that justice is not a mean between two vices | Secundo probat propositum | 5.10.1 | 5.10.3 | et quidem iustitia
                  P What justice and injustice are | Primo assumit quid sit iustitia | 5.10.3 | 5.10.3
                    P What justice is | primo proponit quid sit iustitia | 5.10.3 | 5.10.3
                    P What injustice is | Secundo quid sit iniustitia | 5.10.3 | 5.10.5 | iniustitia autem
                  P Things added to conclude the proof | Secundo adiungit quaedam ad concludendum propositum | 5.10.3 | 5.10.6 | iniustificationis autem
                P Summary on justice and injustice | tertio epilogat quae dicta sunt | 5.10.1 | 5.10.8 | de iustitia quidem igitur
          B Particular justice applied to the subject: how one doing injustice becomes unjust | in secunda applicando ad subiectum | 5.4.1 | 5.11.1 | quia autem est iniustum facientem
            B Determination of the truth | Primo determinat veritatem | 5.11.1 | 5.11.1
              P The question: by what unjust acts one is unjust | Primo movet quaestionem | 5.11.1 | 5.11.1
                P The question intended | Primo movet quaestionem intentam | 5.11.1 | 5.11.1
                P Another question determined before | Secundo ostendit quamdam aliam quaestionem prius esse determinatam | 5.11.1 | 5.11.3 | qualiter quidem igitur habet
              B Things needed for the solution | Secundo interponit quaedam, quae sunt necessaria ad quaestionis solutionem | 5.11.1 | 5.11.4 | oportet autem non latere
                B The just _simpliciter_: the political just | Et primo quid sit simpliciter iustum | 5.11.4 | 5.11.4
                  P The intention: the political just as the just _simpliciter_ | Primo dicit de quo est intentio | 5.11.4 | 5.11.4
                  B The treatment of the political just | Secundo exequitur propositum | 5.11.4 | 5.11.5 | hoc autem est
                    B What the political just is | Et primo ostendit quid sit iustum politicum | 5.11.5 | 5.11.5
                      P Statement of what the political just is | Primo proponit quod intendit, scilicet quid sit iustum politicum | 5.11.5 | 5.11.5
                        P The political just: among the free and equal in a self-sufficient community | Primo ostendit quid sit iustum politicum | 5.11.5 | 5.11.5
                        P Other justs differing from the political just | Secundo concludit, quod sunt quaedam alia iusta ab hoc differentia | 5.11.5 | 5.11.7 | quare quantis
                      P Explanation of the statement | Secundo manifestat propositum | 5.11.5 | 5.11.8 | est enim iustum, quibus
                        P Explanation as to the political just, the just _simpliciter_ | Et primo quantum ad iustum politicum, quod est iustum simpliciter | 5.11.8 | 5.11.8
                          P The political just as among the free and equal | Primo manifestat quod dictum est, scilicet quod iustum politicum sit in liberis et aequalibus | 5.11.8 | 5.11.8
                          P Corollaries | Secundo infert quaedam corollaria ex dictis | 5.11.8 | 5.11.10 | propter quod non sinimus
                            A First corollary | Et primo dicit quod quia iniustum est | 5.11.10 | 5.11.10
                            A Second corollary | Secundum corollarium ponit | 5.11.11 | 5.11.11 | quia autem nihil ipsi
                            A Third corollary | Tertium corollarium ponit | 5.11.12 | 5.11.12 | merces ergo
                        P Explanation as to the just of master and father, the just in a qualified sense | Secundo quantum ad iustum dominativum vel paternum, quod est iustum secundum quid | 5.11.8 | 5.11.13 | dominativum autem iustum
                          P The just of master and father | Et primo quantum ad iustum dominativum et paternum | 5.11.13 | 5.11.13
                            P Statement: the just of master and father as not the same as the political just | Primo proponit quod intendit | 5.11.13 | 5.11.13
                            P The just of master and father as not the just _simpliciter_ | ostendit quod dictum est, quantum ad hoc, quod dominativum vel paternum iustum non est simpliciter iustum | 5.11.14 | 5.11.14 | non enim est iniustitia
                            P The just of master and father as not the political just | ostendit, quod dominativum et paternum iustum, etiam si esset simpliciter iustum, non esset politicum iustum | 5.11.15 | 5.11.15 | neque iustum politicum
                          P The just of husband and wife | Secundo quantum ad iustum quod est viri ad uxorem | 5.11.13 | 5.11.16 | propter quod magis
                    B Division of the political just | Secundo dividit ipsum | 5.11.5 | 5.12.1 | politici autem iusti
                      P Division of the political just into species | Et primo dividit iustum politicum in species | 5.12.1 | 5.12.1
                        P The division set down: natural and legal | Primo proponit divisionem | 5.12.1 | 5.12.1
                        P Explanation of the division | Secundo exponit eam | 5.12.1 | 5.12.3 | naturale quidem
                          P The natural just | Et primo manifestat iustum naturale dupliciter | 5.12.3 | 5.12.3
                          P The legal just | manifestat iustum legale | 5.12.5 | 5.12.5 | legale autem
                            A First difference | Quarum prima est | 5.12.5 | 5.12.5
                            A Second difference | Alia vero differentia iusti legalis est | 5.12.6 | 5.12.6
                            A Third difference | Tertia differentia iusti legalis est | 5.12.7 | 5.12.7
                        P Exclusion of the error that all just things are legal | Tertio excludit errorem contra divisionem praedictam | 5.12.1 | 5.12.10 | videtur autem quibusdam
                          P The error and its reason: the natural is unchangeable, but all just things change | Primo proponit errorem cum sua ratione | 5.12.10 | 5.12.10
                          P Solution: the natural among men is changeable | Secundo solvit | 5.12.10 | 5.12.11 | hoc autem non est
                          P A question arising from the solution: which just things are natural | Tertio movet quamdam quaestionem ex solutione ortam | 5.12.10 | 5.12.12
                            P The question stated | primo proponit quaestionem | 5.12.12 | 5.12.12
                            P Solution to the question | secundo solvit | 5.12.12 | 5.12.13 | manifestum et in aliis
                              P How natural just things are changeable | Primo ostendit qualiter iusta naturalia sint mobilia | 5.12.13 | 5.12.13
                              P How legal just things are changeable | Secundo qualiter iusta legalia | 5.12.13 | 5.12.15 | quae autem secundum compositionem
                      P Division of the just into particulars | Secundo tangit divisionem huius iusti in individua | 5.12.1 | 5.12.16 | iustorum autem, et legalium
                P What an act of injustice and an act of justice are | Secundo quid sit iustificatio | 5.11.4 | 5.12.17 | differt autem iniustificatio
                  P What an act of injustice is | Et primo quid sit iniustificatio | 5.12.17 | 5.12.17
                  P What an act of justice is | Secundo quid sit iustificatio | 5.12.17 | 5.12.18 | similiter autem et iustificatio
              B Solution to the question by what acts one is just or unjust | Tertio solvit quaestionem | 5.11.1 | 5.13.1 | existentibus autem iustis
                P Solution shown | Primo ostendit propositum | 5.13.1 | 5.13.1
                  P When there is the just or unjust without an act of justice or injustice | Primo ostendit quando sit iustum vel iniustum sine hoc quod sit iustificatio vel iniustificatio | 5.13.1 | 5.13.1
                    P Statement: what is done unwillingly as just or unjust only by accident | Primo ostendit propositum | 5.13.1 | 5.13.1
                    P What the voluntary and the involuntary are | secundo manifestat quiddam quod dixerat | 5.13.1 | 5.13.3 | dico autem voluntarium quidem
                      P The voluntary and the involuntary explained | Primo manifestat propositum | 5.13.3 | 5.13.3
                      P The explanation as holding of just and unjust things alike | Secundo ostendit quod praedicta manifestatio competit tam circa iusta quam circa iniusta | 5.13.3 | 5.13.5 | est autem similiter
                  P When there is an act of injustice without the agent being unjust | Secundo ostendit quando est iustificatio vel iniustificatio sine hoc quod ille qui operatur sit iustus vel iniustus | 5.13.1 | 5.13.6 | voluntariorum autem
                    P A division premised: voluntary acts done with and without choice | Primo praemittit quamdam divisionem necessariam ad propositum ostendendum | 5.13.6 | 5.13.6
                    P The three ways of doing harm | Secundo ostendit propositum | 5.13.6 | 5.13.7 | tribus utique existentibus
                      P The unjust without an act of injustice: harm from ignorance | Et primo resumit quando sit iniustum absque iniustificatione | 5.13.7 | 5.13.7
                      P An act of injustice without the agent being unjust: harm from passion | Secundo quando est iniustificatio sine hoc quod ille qui operatur sit iniustus vel malus | 5.13.7 | 5.13.10 | quando autem sciens quidem
                      P An act of injustice with the agent unjust: harm from choice | tertio ostendit quando est iniustificatio cum iniustitia et malitia eius qui operatur | 5.13.7 | 5.13.11 | quando autem ex electione
                    P Explanation of what has been said | tertio manifestat quaedam quae dicta sunt | 5.13.6 | 5.13.12 | propter quod bene
                      P What is done from passion | manifestat primo secundum, scilicet de his quae fiunt ex passione | 5.13.12 | 5.13.12
                        A First argument | Quarum prima talis est | 5.13.12 | 5.13.12
                        A Second argument | Secundam rationem ponit | 5.13.13 | 5.13.13 | adhuc neque de fieri
                      P What is done from choice | Secundo tertium, scilicet de his quae fiunt ex electione | 5.13.12 | 5.13.14 | si autem ex electione
                P A division of involuntary acts: pardonable and not | Secundo inducit quamdam divisionem ad manifestationem praedictorum | 5.13.1 | 5.13.15 | involuntariorum (autem) haec quidem
            B Doubts about what has been determined | Secundo movet quasdam dubitationes circa praedeterminata | 5.11.1 | 5.14.1 | dubitabit autem utique aliquis
              B Doubts moved and solved | Primo movet dubitationes et solvit eas | 5.14.1 | 5.14.1
                B The first doubt: whether one suffers injustice willingly | Prima pars dividitur in duas, secundum duas quaestiones quas determinat | 5.14.1 | 5.14.1 | | Aquinas counts these two questions but divides each, so they are made parts, not listed members
                  P The question proposed | Primo proponit quaestionem | 5.14.1 | 5.14.1
                    P The matter of the question | Primo proponit materiam quaestionis | 5.14.1 | 5.14.1
                    P The question formed | Secundo format quaestionem | 5.14.1 | 5.14.2 | utrum enim ut vere est
                      P Whether one can suffer injustice willingly | Primo proponit unam quaestionem | 5.14.2 | 5.14.2
                      P Whether all suffering of injustice is alike | movet aliam quaestionem | 5.14.3 | 5.14.3 | et utrum omne
                  P The question pursued | Secundo prosequitur eam | 5.14.1 | 5.14.4 | iustum operari enim
                    P Argument that suffering injustice is either all voluntary or all involuntary | Primo argumentatur ad hoc quod omne iniustum pati sit voluntarium vel omne sit involuntarium | 5.14.4 | 5.14.4
                    P Argument that not all suffering of injustice is voluntary | Secundo argumentatur ad hoc, quod non omne iniustum pati sit voluntarium | 5.14.4 | 5.14.5 | inconveniens autem utique videbitur
                      P The argument | Primo argumentatur ad propositum | 5.14.5 | 5.14.5
                      P A question: whether one who suffers the unjust by accident suffers injustice | movet circa hoc quamdam quaestionem | 5.14.6 | 5.14.6 | quia et hoc
                      P Solution to the question: suffering, like doing, by accident | solvit motam quaestionem | 5.14.7 | 5.14.7 | vel quemadmodum
                    P Argument that not all suffering of injustice is involuntary | Tertio argumentatur ad hoc, quod non omne iniustum pati sit involuntarium | 5.14.4 | 5.14.8 | si autem (est) simpliciter
                      P The arguments | Et primo argumentatur ad propositum | 5.14.8 | 5.14.8
                        P First argument: from the definition of doing injustice | Circa primum ponit duas rationes | 5.14.8 | 5.14.8 | | Aquinas counts two arguments but divides the first in three, so both are made parts
                          P The definition of doing injustice: harming willingly | Primo proponit quandam definitionem eius quod est iniustum facere | 5.14.8 | 5.14.8
                          P Argument from the definition: the incontinent man harms himself willingly | argumentatur ex praemissa definitione | 5.14.9 | 5.14.9 | incontinens autem
                          P An incidental question: whether one can do injustice to himself | movet quamdam quaestionem incidentem | 5.14.10 | 5.14.10 | est autem et hoc
                        P Second argument: from one who is willingly harmed by another | Secundam rationem ponit | 5.14.11 | 5.14.11 | adhuc volens
                      P Solution | Secundo solvit | 5.14.8 | 5.14.12 | vel non recta definitio
                        P The definition of doing injustice corrected | Primo corrigit definitionem supra positam eius quod est iniustum facere | 5.14.12 | 5.14.12
                        P Solution to the first argument | solvit primam rationem | 5.14.13 | 5.14.13 | nullus enim vult
                        P Solution to the second argument | solvit secundam rationem | 5.14.14 | 5.14.14 | qui autem quae ipsius
                B The second doubt: who does injustice in distributions, giver or receiver | Secunda pars incipit | 5.14.1 | 5.15.1 | adhuc autem quae praeeligimus
                  P The question proposed | Et primo proponit ipsam | 5.15.1 | 5.15.1
                  P The question pursued | secundo prosequitur eam | 5.15.1 | 5.15.2 | si enim contingit
                    P Objection for the false side: the receiver as doing injustice | Primo obiicit ad partem falsam | 5.15.2 | 5.15.2
                    P Solution to the objection | Secundo solvit | 5.15.2 | 5.15.3 | vel neque hoc
                      A First solution | Quarum prima est | 5.15.3 | 5.15.3
                      A Second solution | Secundam solutionem ponit | 5.15.4 | 5.15.4 | adhuc solvitur
                    P Determination of the truth: the one who distributes beyond worth does injustice | Tertio determinat veritatem | 5.15.2 | 5.15.5 | manifestum autem
                      P The truth stated | determinat veritatem dicens | 5.15.5 | 5.15.5
                      P Proof of the truth | probat propositum tribus rationibus | 5.15.6 | 5.15.6 | non enim
                        A First argument | Quarum prima est quod non dicitur | 5.15.6 | 5.15.6
                        A Second argument | Secundam rationem ponit | 5.15.7 | 5.15.7 | adhuc si multipliciter
                        A Third argument | Tertiam rationem ponit | 5.15.8 | 5.15.8 | adhuc siquidem ignorans
              B Exclusion of certain errors about just and unjust things | Secundo excludit quorumdam errores circa praedicta | 5.14.1 | 5.15.10 | homines autem in seipsis
                P False opinions on the part of the one doing just or unjust things | Primo excludit quasdam falsas opiniones ex parte facientis iustum vel iniustum | 5.15.10 | 5.15.10
                  A First opinion: that being unjust is easy | Quarum prima est circa facilitatem | 5.15.10 | 5.15.10
                  A Second opinion: that knowing just and unjust things is easy | excludit falsam opinionem circa cognitionem iustorum et iniustorum | 5.15.11 | 5.15.11 | similiter autem
                  A Third opinion: that the just man can easily do unjust things | excludit falsam opinionem circa facilitatem eius quod est iustum operari iniusta | 5.15.12 | 5.15.12 | propter ipsum autem hoc
                P Those among whom just things are found | Secundo ostendit in quibus consistant iusta et iniusta | 5.15.10 | 5.15.13 | sunt autem iusta
    B Equity, the directive of legal justice | Secundo determinat de quadam virtute, scilicet epiichia, quae est communis iustitiae directiva | 5.1.1 | 5.16.1 | de epiikya vero
      P The intention: equity and the equitable | Et primo dicit de quo est intentio | 5.16.1 | 5.16.1
      P The treatment of equity | Secundo prosequitur propositum | 5.16.1 | 5.16.2 | neque autem ut idem
        P The object of equity: the equitable | Primo determinat de obiecto epiichiae | 5.16.2 | 5.16.2
          P The doubt: whether the equitable is the same as the just | Primo movet dubitationem | 5.16.2 | 5.16.2
          P Solution to the doubt whether the equitable is the same as the just | Secundo solvit | 5.16.2 | 5.16.4 | habent autem omnia
            P The truth stated: the equitable as better than the legal just, under the natural just | Primo proponit veritatem | 5.16.4 | 5.16.4
            P The reasons for the truth | Secundo rationem assignat | 5.16.4 | 5.16.5 | facit autem dubitationem
              P The reason for the doubt: the equitable as a direction of the legal just | Primo assignat rationem dubitationis | 5.16.5 | 5.16.5
              P The reason for the truth: why the legal just needs direction | Secundo assignat rationem veritatis propositae | 5.16.5 | 5.16.6 | causa autem
                P The defect of the legal just: law given universally | Primo proponit iusti legalis defectum | 5.16.6 | 5.16.6
                P The defect as not taking away the rightness of law | Secundo ostendit quod talis defectus non excludit eius rectitudinem | 5.16.6 | 5.16.8 | et est nihil minus
                P Conclusion: the need of direction | Tertio concludit directionis necessitatem | 5.16.6 | 5.16.9 | cum igitur dicat lex
              P Conclusion of the intended truth | Tertio concludit veritatem intentam | 5.16.5 | 5.16.10 | propter quod iustum quidem
        P The subject of equity: the equitable man | Secundo de subiecto eius | 5.16.2 | 5.16.12 | manifestum autem ex hoc
        P The habit of equity itself | tertio de ipso habitu | 5.16.2 | 5.16.13 | et habitus iste
  B Metaphorical justice | In secunda determinat de iustitia metaphorica | 5.1.1 | 5.17.1 | utrum autem contingit sibiipsi iniustum facere
    P Injustice to oneself as impossible, properly speaking | ideo ostendit quod nullus potest, proprie loquendo, sibiipsi facere iniustum | 5.17.1 | 5.17.1 | | Aquinas gives no "Primo" here; the part is read from "ideo ostendit", answered by "Secundo ostendit quomodo hoc contingit secundum metaphoram"
      P Proof that no one can do or suffer injustice from himself | primo ostendit quod nullus potest sibi ipsi facere iniustum vel pati iniustum a se ipso | 5.17.1 | 5.17.1
        P The question as determinable from what has been said | Primo proponit quod huiusmodi quaestio ex supradictis determinari potest | 5.17.1 | 5.17.1
        P Arguments that one can do injustice to himself | secundo ponit quaedam per quae videtur quod aliquis sibiipsi possit facere iniustum | 5.17.1 | 5.17.2 | quaedam quidem enim
          A First argument | Quarum prima talis est | 5.17.2 | 5.17.2
          A Second argument | Secundam rationem ponit | 5.17.3 | 5.17.3 | adhuc autem
        P Determination of the truth | tertio determinat veritatem | 5.17.1 | 5.17.4 | sed cui
          P The solution, and its confirmation | Et primo ponit solutionem et confirmat eam | 5.17.4 | 5.17.4
            P Solution as to legal justice: the suicide wrongs the city, not himself | Primo solvit dubitationem supra motam quantum ad iustitiam legalem | 5.17.4 | 5.17.4
              P The solution stated | Primo proponit solutionem | 5.17.4 | 5.17.4
              P Confirmation of the solution | confirmat solutionem positam | 5.17.5 | 5.17.5 | volens enim
                P Confirmation that the suicide does no injustice to himself | Et primo quantum ad hoc quod non facit iniustum sibi | 5.17.5 | 5.17.5
                P Confirmation by a sign that the suicide does injustice to the city | confirmat solutionem quantum ad hoc quod facit iniustum civitati | 5.17.6 | 5.17.6 | propter quod
            P Solution as to particular justice | Secundo quantum ad iustitiam particularem | 5.17.4 | 5.17.7 | adhuc secundum quod iniustus
              P Statement: no one does himself particular injustice | Et primo proponit quod intendit | 5.17.7 | 5.17.7
              P Proof of the statement | probat propositum quatuor rationibus | 5.17.8 | 5.17.8 | simul enim eidem
                A First argument | Quarum prima est | 5.17.8 | 5.17.8
                A Second argument | Secundam rationem ponit | 5.17.9 | 5.17.9 | adhuc voluntarium
                A Third argument | Tertiam rationem ponit | 5.17.10 | 5.17.10 | adhuc erit utique
                A Fourth argument | Quartam rationem ponit | 5.17.11 | 5.17.11 | cum his autem
          P The chief root of the solution: no one suffers injustice willingly | secundo ponit radicem principalem solutionis | 5.17.4 | 5.17.12 | totaliter autem solvitur
      P Doing injustice compared with suffering injustice | secundo ostendit quid sit peius, utrum facere iniustum vel pati iniustum | 5.17.1 | 5.17.13 | manifestum autem et quoniam ambo
        P Both as evil | Primo ostendit quod utrumque eorum est malum | 5.17.13 | 5.17.13
        P Doing injustice as worse _per se_ | Secundo, quod iniustum facere per se est peius | 5.17.13 | 5.17.14 | sed tamen deterius
        P Suffering injustice as worse by accident | tertio ostendit quod per accidens potest esse e converso | 5.17.13 | 5.17.15 | secundum accidens autem
    P Justice in the metaphorical sense: among the parts of a man | Secundo ostendit quomodo hoc contingit secundum metaphoram | 5.17.1 | 5.17.16
B The intellectual virtues | In secunda de intellectualibus, in sexto libro | 2.1.1 | 6.1.1 | quia autem existimus prius dicentes
  P The intention: right reason | Et primo prooemialiter dicit de quo est intentio | 6.1.1 | 6.1.1
    P Right reason as to be spoken of | Primo dicit quod dicendum est de ratione recta | 6.1.1 | 6.1.1
    P What is to be said of right reason | Secundo ostendit quid de ea dicendum sit | 6.1.1 | 6.1.2 | in omnibus enim dictis habitibus
      P What is had of right reason from what has been said | Primo ostendit quid de ratione recta haberi possit per ea quae supra dicta sunt | 6.1.2 | 6.1.2
      P That what has been said of right reason does not suffice | secundo ostendit quod hoc non sufficit | 6.1.2 | 6.1.3 | est autem dicere quidem
      P What more must be said: what right reason is and its definition | Tertio concludit quid oporteat amplius dicere | 6.1.2 | 6.1.4 | propter quod oportet
    P Connection with what preceded: the virtues of the soul | tertio continuat se ad praecedentia | 6.1.1 | 6.1.5 | animae autem virtutes
  B The treatment of the intellectual virtues | Secundo determinat propositum | 6.1.1 | 6.1.6 | prius quidem igitur dictum est
    B What must be said of the soul: the parts of the rational soul | Et primo determinat quae dicenda sunt de anima | 6.1.6 | 6.1.6
      P The division of the parts of the soul recalled | primo resumit divisionem partium animae supra positam in fine primi | 6.1.6 | 6.1.6
      P Subdivision of the part having reason | Secundo subdividit alterum membrum | 6.1.6 | 6.1.7 | nunc autem de rationem habente
        P The division set down: the part about necessary things and the part about contingent things | Primo proponit divisionem | 6.1.7 | 6.1.7
        P Proof of the division | Secundo probat | 6.1.7 | 6.1.8 | ad ea enim quae genere altera
        P Names given to the members: the scientific and the calculative | Tertio imponit nomina membris divisionis | 6.1.7 | 6.1.10 | dicatur autem
    B The intellectual virtues themselves | Secundo prosequitur de virtutibus intellectualibus | 6.1.6 | 6.2.1 | sumendum ergo utriusque horum
      B The single intellectual virtues | Et primo determinat de singulis intellectualium virtutum | 6.2.1 | 6.2.1
        B How the intellectual virtues are to be found | Primo investigat rationes accipiendi virtutes intellectuales | 6.2.1 | 6.2.1
          P The common notion of virtue: what makes its work good | Primo proponit communem rationem virtutis | 6.2.1 | 6.2.2
          P The good work of the part having reason | Secundo inquirit quid sit bonum opus animae rationem habentis, quantum ad utramque partem | 6.2.1 | 6.2.3 | tria autem sunt in anima
            P The principles of man's proper acts | Primo ostendit, quae sint principia propriorum actuum hominis | 6.2.3 | 6.2.3
              P Three seeming principles: sense, intellect, and appetite | Primo proponit tria, quae videntur esse principia humanorum actuum | 6.2.3 | 6.2.3
              P Sense excluded as a principle of action | secundo excludit unum eorum | 6.2.3 | 6.2.4 | horum autem sensus
              P How intellect and appetite can agree | Tertio ostendit, quomodo duo reliqua adinvicem concordare possunt | 6.2.3 | 6.2.5 | est autem, quod in mente
                P The acts of intellect and appetite as proportioned | Et primo ostendit quomodo eorum actus sunt sibi proportionales | 6.2.5 | 6.2.5
                P The agreement of intellect and appetite in the moral virtues | concludit quomodo in moralibus virtutibus praedicti actus intellectus et appetitus sibi concordant | 6.2.6 | 6.2.6 | quare quia moralis
            P The proper work of reason | secundo inquirit quid sit proprium opus rationis | 6.2.3 | 6.2.7 | speculativae autem mentis
              P Each part of reason as related to truth | Et primo ostendit quomodo utraque pars se habeat ad veritatem | 6.2.7 | 6.2.7
              P Each part of reason as related to action | secundo quomodo utraque pars se habeat ad actum | 6.2.7 | 6.2.10 | actus quidem igitur
                P The mind as principle of action, through choice | Primo ostendit quod mens est principium actus | 6.2.10 | 6.2.10
                P Which mind is the principle of action: the practical | secundo quae mens | 6.2.10 | 6.2.12 | mens autem ipsa
                  P The practical mind, not the speculative, as principle of action | Et primo ostendit propositum | 6.2.12 | 6.2.12
                  P Corollary: choice as appetitive intellect or intellective appetite | Secundo infert quoddam corollarium ex dictis | 6.2.12 | 6.2.14 | propter quod, vel appetitivus
                P The things of which mind is the principle of action: future contingents | Tertio ostendit circa qualia mens sit principium actus | 6.2.10 | 6.2.15 | non est autem eligibile
            P Conclusion: knowledge of truth as the work of both parts of the intellect | Tertio infert conclusionem intentam | 6.2.3 | 6.2.17 | utrarumque utique
          P Conclusion: the virtues of both parts as the habits by which they speak truth | Tertio concludit quae vel quales sint virtutes utriusque partis | 6.2.1 | 6.2.18 | secundum quos igitur
        B Determination of the intellectual virtues | Secundo incipit de eis agere | 6.2.1 | 6.3.1 | incipientes igitur superius
          B The principal intellectual virtues | Et primo determinat de virtutibus intellectualibus principalibus | 6.3.1 | 6.3.1
            P Enumeration of the intellectual virtues: art, science, prudence, wisdom, understanding | Primo enumerat intellectuales virtutes | 6.3.1 | 6.3.1
            B Determination of each principal intellectual virtue | Secundo determinat de singulis earum | 6.3.1 | 6.3.3 | scientia quidem igitur quid est
              B Each principal intellectual virtue in itself | Et primo determinat de singulis earum | 6.3.3 | 6.3.3
                B The virtues perfecting the intellect about what comes from principles | Primo determinat de virtutibus intellectualibus perficientibus intellectum circa ea quae sunt ex principiis | 6.3.3 | 6.3.3
                  B Science, about necessary things | Primo determinat de scientia quae perficit intellectum circa necessaria | 6.3.3 | 6.3.3
                    P Science made known from its matter: the necessary | Primo notificat scientiam ex parte materiae | 6.3.3 | 6.3.4
                    P Science made known from its cause: demonstration | Secundo ex parte causae | 6.3.3 | 6.3.6 | adhuc docibilis omnis
                  B The habits about contingent things | Secundo de habitibus perficientibus intellectum circa contingentia | 6.3.3 | 6.3.9 | contingentis autem aliter habere
                    P Two habits about contingent things: art about the makeable, prudence about the doable | Primo ostendit duos esse habitus circa contingentia | 6.3.9 | 6.3.9
                    B Art | Secundo determinat de uno eorum, scilicet de arte | 6.3.9 | 6.3.12 | quia autem aedificativa
                      P Art in itself | Et primo de ipsa arte secundum se | 6.3.12 | 6.3.12
                        P What art is: a habit of making with true reason | Primo ostendit quid sit ars | 6.3.12 | 6.3.12
                        P The matter of art | Secundo quae sit artis materia | 6.3.12 | 6.3.13 | est autem ars omnis
                          P The matter of art set down: generation | primo ponit artis materiam | 6.3.13 | 6.3.13
                          P The things from which art differs in matter | secundo ostendit a quibus differat secundum suam materiam | 6.3.13 | 6.3.15 | neque enim de his
                            P Art and the divine and mathematical sciences | Primo quidem ad scientias divinas et mathematicas | 6.3.15 | 6.3.15
                            P Art and natural science | ostendit differentiam ad scientiam naturalem | 6.3.16 | 6.3.16 | neque de his
                            P Art and prudence | ostendit differentiam artis ad prudentiam | 6.3.17 | 6.3.17 | quia autem
                          P That with which art agrees in matter: fortune | tertio ostendit cum quo conveniat in materia | 6.3.13 | 6.3.18 | et secundum modum quemdam
                      P Art compared with its opposite, lack of art | secundo de arte per comparationem ad oppositum eius | 6.3.12 | 6.3.19 | ars quidem igitur
                    B Prudence | Tertio determinat de altero, scilicet de prudentia | 6.3.9 | 6.4.1 | de prudentia autem sic utique
                      P What prudence is | Et primo ostendit quid sit prudentia | 6.4.1 | 6.4.1
                        P Prudence defined | Primo ostendit quid sit prudentia; secundo | 6.4.1 | 6.4.1
                          P Who the prudent man is | Primo ostendit quis sit prudens | 6.4.1 | 6.4.1
                            P The way of proceeding: from those called prudent | Primo determinat modum agendi | 6.4.1 | 6.4.1
                            P The prudent as those who counsel well about the whole of life | ostendit qui sint prudentes | 6.4.2 | 6.4.2 | videtur autem prudentis esse
                            P A sign: men prudent in some determinate matter | manifestat quod dictum est per signum | 6.4.3 | 6.4.3 | signum autem
                          P The definition of prudence | Secundo, quid sit prudentia | 6.4.1 | 6.4.4 | consiliatur autem nullus
                            P The definition set down | Et primo ponit definitionem prudentiae | 6.4.4 | 6.4.4
                              P Prudence as differing from science and art | Primo ostendit ex praedictis differentiam prudentiae ad alios habitus supra positos | 6.4.4 | 6.4.4
                              P The definition concluded: a habit of acting with true reason about human goods and evils | Secundo concludit definitionem prudentiae | 6.4.4 | 6.4.6 | relinquitur ergo
                              P The reason for part of the definition | Tertio assignat rationem cuiusdam quod dixerat | 6.4.4 | 6.4.7 | factionis quidem enim
                            P The definition shown by signs | Secundo manifestat eam per signa | 6.4.4 | 6.4.8 | propter quod Periclea
                              A First sign | Quorum primum est | 6.4.8 | 6.4.8
                              A Second sign | Secundum signum ponit | 6.4.9 | 6.4.9 | hinc et temperantiam
                        P The difference of prudence from art as to the nature of virtue | secundo ostendit differentiam eius ab arte, quantum ad rationem virtutis | 6.4.1 | 6.4.12 | sed tamen artis quidem
                          A First difference | Quarum prima est | 6.4.12 | 6.4.12
                          A Second difference | Secundam differentiam ponit | 6.4.13 | 6.4.13 | et in arte quidem
                      P The subject of prudence: the opinative part | Secundo ostendit quid sit subiectum eius | 6.4.1 | 6.4.14 | duabus autem entibus
                B The habits perfecting the intellect about first principles | Secundo determinat de habitibus intellectualibus perficientibus intellectum circa prima principia | 6.3.3 | 6.5.1 | quia scientia de universalibus
                  P Understanding, about the principles of demonstration | Et primo quidem determinat de intellectu, qui est circa principia demonstrationis | 6.5.1 | 6.5.1
                  P Wisdom, about the principles of beings | Secundo determinat de sapientia quae est circa principia entium | 6.5.1 | 6.5.6 | sapientiam autem in artibus
                    P What wisdom is | Et primo ostendit quid sit sapientia | 6.5.6 | 6.5.6
                      P Wisdom in a particular sense: the summit of an art | Primo ostendit quid dicatur sapientia particulariter sumpta | 6.5.6 | 6.5.6
                      P Wisdom _simpliciter_ | secundo ex hoc quid sit sapientia simpliciter | 6.5.6 | 6.5.7 | esse autem quosdam
                    P Corollary: wisdom as understanding and science | Secundo infert quoddam correlarium ex dictis | 6.5.6 | 6.5.8 | oportet ergo sapientem
              B The chief of the intellectual virtues | secundo ostendit quae sit principalior inter eas | 6.3.3 | 6.6.1 | et quemadmodum caput habens
                B The chief _simpliciter_: wisdom | Et primo ostendit, quae sit praecipua simpliciter | 6.6.1 | 6.6.1
                  P Wisdom as chief _simpliciter_ among all | Primo ostendit, quod sapientia sit simpliciter praecipua inter omnes | 6.6.1 | 6.6.1
                    P Statement: wisdom as the science of the most honorable things | Primo proponit quod intendit | 6.6.1 | 6.6.1
                    P Exclusion of the contrary error, that political science or prudence is chief | Secundo excludit errorem contrarium | 6.6.1 | 6.6.2 | inconveniens enim
                      P The error excluded | Primo excludit hunc errorem | 6.6.2 | 6.6.2
                        A First argument | Circa quarum primam dicit | 6.6.3 | 6.6.3
                        A Second argument | Secundam rationem ponit | 6.6.4 | 6.6.4 | si utique sanum
                      P An objection removed: man as the best of animals | Secundo removet quamdam obiectionem | 6.6.2 | 6.6.6 | si autem, quoniam optimum
                    P Conclusion: wisdom as science and understanding of the most honorable things | Tertio concludit veritatem | 6.6.1 | 6.6.7 | ex dictis utique manifestum
                  P Corollary: Anaxagoras and Thales called wise but not prudent | Secundo infert quoddam corollarium ex dictis, manifestans per signum quoddam ea quae dicta sunt | 6.6.1 | 6.6.8 | propter quod Anaxagoram
                    P The corollary stated | Primo inducit corollarium | 6.6.8 | 6.6.8
                    P Why prudence is about things to be done | Secundo manifestat quandam partem ipsius | 6.6.8 | 6.6.11 | neque enim prudentia
                B The chief in human affairs | Secundo, quae sit praecipua in genere agibilium humanorum | 6.6.1 | 6.7.1 | erit autem utique quaedam et hic
                  P The chief in human affairs shown | Et primo ostendit propositum | 6.7.1 | 6.7.1
                    P Statement: an architectonic knowledge in human affairs | Primo proponit quod intendit | 6.7.1 | 6.7.1
                    P The kinds of knowledge of human affairs distinguished | Secundo manifestat propositum | 6.7.1 | 6.7.2 | est autem (et) politica
                      P Political science and prudence distinguished: the same habit, differing in notion | Et primo distinguit politicam et prudentiam | 6.7.2 | 6.7.2
                      P Political science: legislative and executive | Secundo determinat de politica | 6.7.2 | 6.7.3 | eius autem quae circa civitatem
                      P Prudence | tertio determinat de prudentia | 6.7.2 | 6.7.5 | videtur autem et prudentia
                        P Prudence most of all about oneself | Et primo ostendit quae dicatur prudentia | 6.7.5 | 6.7.5
                        P Corollary: the species of prudence | Secundo infert quoddam corollarium ex dictis | 6.7.5 | 6.7.8 | species quidem igitur
                    P Exclusion of the error that only the man who looks to his own affairs is prudent | tertio excludit quendam errorem | 6.7.1 | 6.7.9 | et videtur quae circa seipsum
                      P The error stated | Et primo ponit ipsum | 6.7.9 | 6.7.9
                      P Proof offered for the error | Secundo inducit probationem eius | 6.7.9 | 6.7.10 | propter quod et Euripides
                        P Proof from Euripides's saying | Et primo quidem per dictum Euripidis poetae | 6.7.10 | 6.7.10
                        P Proof by reason | inducit ad idem rationem | 6.7.11 | 6.7.11 | superfluos enim
                      P Refutation of the error | Tertio solvit improbans errorem | 6.7.9 | 6.7.12 | quamvis forte
                  P Prudence as about singulars as well as universals | Secundo manifestat quiddam quod supra dixerat | 6.7.1 | 6.7.14 | signum autem est eius
                    P Proof that prudence is about singulars | Primo ostendit propositum | 6.7.14 | 6.7.14
                      P First argument: the young become mathematicians but not prudent | Circa primum ponit duas rationes | 6.7.14 | 6.7.14 | | Aquinas counts two arguments but divides the first, so both are made parts
                        P The sign stated | primo manifestat propositum per signum quoddam | 6.7.14 | 6.7.14
                        P A question: why a boy can be a mathematician but not wise or a natural philosopher | Secundo circa hoc quamdam quaestionem inducit | 6.7.14 | 6.7.15 | quia et hoc utique aliquis
                      P Second argument: from error in counsel about universal or singular | Secundam rationem ponit | 6.7.18 | 6.7.18 | adhuc peccatum
                    P Prudence compared with science and understanding | Secundo ex hoc comparat prudentiam scientiae et intellectui | 6.7.14 | 6.7.19 | quoniam autem prudentia
                      P Prudence compared with science | primo quidem scientiae | 6.7.19 | 6.7.19
                      P Prudence compared with understanding | Secundo autem intellectui | 6.7.19 | 6.7.20 | susceptibiles quidem igitur
                        P The agreement of prudence with understanding: about extremes | Et primo ostendit convenientiam | 6.7.20 | 6.7.20
                        P The difference of prudence from understanding | Secundo differentiam | 6.7.20 | 6.7.22 | quaerere autem
          B The virtues joined to prudence | Secundo de virtutibus quibusdam adiunctis uni earum, scilicet prudentiae | 6.3.1 | 6.8.1 | oportet autem assumere
            B Each virtue joined to prudence in itself | Et primo determinat de singulis earum secundum se | 6.8.1 | 6.8.1
              B Good counsel (eubulia) | primo determinat de eubulia | 6.8.1 | 6.8.1
                P The genus of good counsel: a rightness | Primo inquirit genus eubuliae, ostendens, quod sit quaedam rectitudo | 6.8.1 | 6.8.1
                  P The intention: what good counsel is | primo (dicit) de quo est intentio | 6.8.1 | 6.8.1
                  P The inquiry into the genus of good counsel | Secundo exequitur | 6.8.1 | 6.8.2 | scientia quidem
                    P The genera in which good counsel is not | Et primo ostendit in quo genere non sit | 6.8.2 | 6.8.2
                      P Good counsel as not science | Primo ostendit quod eubulia non sit scientia | 6.8.2 | 6.8.2
                      P Good counsel as not good guessing | secundo quod non sit Eustochia | 6.8.2 | 6.8.3 | sed tamen neque Eustochia
                        A First argument | Quarum prima talis est | 6.8.3 | 6.8.3
                        A Second argument | Secundam rationem ponit | 6.8.4 | 6.8.4 | adhuc sollertia
                      P Good counsel as not opinion | tertio quod non sit opinio | 6.8.2 | 6.8.5 | neque utique opinio
                    P The genus of good counsel concluded: a rightness | secundo concludit genus eius | 6.8.2 | 6.8.6 | sed quia qui quidem
                P Of what good counsel is the rightness | Secundo ostendit cuius sit rectitudo | 6.8.1 | 6.8.7 | neque scientiae autem
                  P Of what good counsel is not the rightness | Et primo ostendit cuius non sit rectitudo | 6.8.7 | 6.8.7
                    P Statement: not the rightness of science or of opinion | Primo proponit quod intendit | 6.8.7 | 6.8.7
                    P Proof of the statement | ostendit propositum | 6.8.8 | 6.8.8 | scientiae quidem
                      P Not the rightness of science | Et primo quantum ad scientiam | 6.8.8 | 6.8.8
                      P Not the rightness of opinion | ostendit propositum quantum ad opinionem | 6.8.9 | 6.8.9 | opinionis autem
                        A First argument | Quarum prima talis est | 6.8.9 | 6.8.9
                        A Second argument | Secundam rationem ponit | 6.8.10 | 6.8.10 | similiter autem
                  P Of what good counsel is the rightness: of counsel | Secundo cuius sit | 6.8.7 | 6.8.11 | sed rectitudo quaedam
                P What kind of rightness good counsel is | Tertio ostendit qualis rectitudo sit | 6.8.1 | 6.8.12 | quia autem rectitudo
                  A First condition | Dicit ergo primo quod rectitudo multipliciter dicitur | 6.8.12 | 6.8.12
                  A Second condition | Secundam conditionem ponit | 6.8.14 | 6.8.14 | sed est et hoc
                  A Third condition | Tertiam condicionem ponit | 6.8.16 | 6.8.16 | adhuc est multum tempus
                  A Fourth condition | Quartam conditionem ponit | 6.8.17 | 6.8.17 | adhuc est simpliciter
              B Understanding in judging (synesis) | secundo de synesi | 6.8.1 | 6.9.1 | est autem et synesis
                P Synesis compared with science and opinion | Primo comparat synesim scientiae et opinioni | 6.9.1 | 6.9.1
                  P Synesis as not the same as all science or opinion | Primo ostendit quod non omnis scientia vel opinio est synesis | 6.9.1 | 6.9.1
                  P Synesis as no one science | Secundo ostendit quod nulla scientia est synesis | 6.9.1 | 6.9.2 | neque aliqua una
                P Synesis compared with prudence | Secundo prudentiae | 6.9.1 | 6.9.3 | propter quod
                  P The agreement of synesis and prudence: about the same things | Et primo concludit ex praemissis convenientiam utriusque | 6.9.3 | 6.9.3
                  P The difference of synesis and prudence | ostendit differentiam utriusque | 6.9.4 | 6.9.4 | non est autem idem
                    P Synesis as not prudence: judging, not commanding | Et primo ostendit quod synesis non est prudentia | 6.9.4 | 6.9.4
                    P Synesis as not the acquiring of prudence | Secundo quod non sit prudentiae generatio | 6.9.4 | 6.9.7 | est autem non habere prudentiam
              B Right judgment of the equitable (gnome) | tertio de gnome | 6.8.1 | 6.9.9 | vocata autem gnome | a short part (6.9.9-10) made broad only to stand parallel with good counsel and synesis
            B The virtues joined to prudence compared with one another and with prudence | Secundo comparat eas adinvicem et ad prudentiam | 6.8.1 | 6.9.11 | sunt omnes habitus
              P The agreement of the joined virtues: tending to the same | Primo ponit convenientiam inter hos habitus | 6.9.11 | 6.9.11
              P Proof of the agreement | Secundo probat | 6.9.11 | 6.9.12 | et in eo quidem
                P Proof by reason | Et primo per rationem | 6.9.12 | 6.9.12
                  P Synesis and gnome as about singular extremes, like prudence | Primo ostendit synesim et gnomen esse circa extrema et singularia, sicut et prudentia | 6.9.12 | 6.9.12
                  P Understanding as also about extremes | Secundo ostendit idem de intellectu | 6.9.12 | 6.9.13 | et intellectus
                P Proof by a sign: synesis, gnome, and understanding as seeming to be from nature | Secundo per signum | 6.9.12 | 6.9.16 | propter quod et naturalia
              P Corollaries | tertio infert quaedam correlaria ex dictis | 6.9.11 | 6.9.19 | propter quod et principium
                A First corollary | Quorum primum est | 6.9.19 | 6.9.19
                A Second corollary | Secundum corollarium ponit | 6.9.20 | 6.9.20 | quare oportet
      B Doubts about the usefulness of the intellectual virtues | Secundo movet quamdam dubitationem de utilitate ipsarum | 6.2.1 | 6.10.1 | dubitabit autem utique aliquis
        B The doubts proposed | Primo proponit dubitationes | 6.10.1 | 6.10.1
          P The doubt about the usefulness of wisdom and prudence | Primo movet dubitationem de utilitate sapientiae et prudentiae | 6.10.1 | 6.10.1
            P The doubt stated | Primo proponit dubitationem | 6.10.1 | 6.10.1
            P The doubt pursued | prosequitur dubitationem | 6.10.2 | 6.10.2 | sapientia quidem enim
              P The doubt as to wisdom: useful for nothing | Et primo quantum ad sapientiam | 6.10.2 | 6.10.2
              P The doubt as to prudence: not necessary | prosequitur dubitationem quantum ad prudentiam | 6.10.3 | 6.10.3 | prudentia autem
                P Argument that prudence is not necessary to man | Et primo inducit in rationem quod prudentia non sit necessaria homini | 6.10.3 | 6.10.3
                P Exclusion of the reply that prudence is needed to become virtuous | Secundo excludit quamdam responsionem | 6.10.3 | 6.10.5 | si autem non horum
                  A First argument | Quarum prima est quia | 6.10.6 | 6.10.6
                  A Second argument | Secundam rationem ponit | 6.10.7 | 6.10.7 | adhuc autem
          P The doubt about the comparison of wisdom and prudence | Secundo de comparatione harum duarum ad invicem | 6.10.1 | 6.10.8 | ad haec autem inconveniens
        B Solution to the doubts | Secundo solvit eas | 6.10.1 | 6.10.10 | primum quidem igitur dicimus
          B Solution to the doubt about the usefulness of wisdom and prudence | Et primo solvit dubitationem de utilitate sapientiae et prudentiae | 6.10.10 | 6.10.10
            P Solution common to wisdom and prudence | Primo solvit dubitationem communiter quantum ad sapientiam et prudentiam | 6.10.10 | 6.10.10
              A First solution | Quarum prima ostendit | 6.10.10 | 6.10.10
              A Second solution | Secundo solvit per interemptionem | 6.10.11 | 6.10.11 | deinde
            B Solution proper to prudence | Secundo specialiter quantum ad prudentiam | 6.10.10 | 6.10.12 | adhuc opus
              P Prudence as needed for virtuous works | Et primo quantum ad hoc quod obiiciebatur, quod prudentia nihil facit ad opera virtutis | 6.10.12 | 6.10.12
              B Prudence as needed for being virtuous | Secundo quantum ad hoc quod obiiciebatur, quod prudentia non est necessaria ad hoc quod homo sit virtuosus | 6.10.12 | 6.10.14 | de eo autem quod est
                P Prudence as not without moral virtue | Primo ostendit quod prudentia non possit esse sine virtute morali | 6.10.14 | 6.10.14
                  P Another operative principle besides moral virtue as required | Primo ostendit quod ad hoc quod aliquis sit virtuosus, requiritur non solum virtus moralis, sed etiam quoddam aliud operativum principium | 6.10.14 | 6.10.14
                  P What that principle is: cleverness | Secundo ostendit quid sit illud | 6.10.14 | 6.10.16 | dicendum autem
                  P Prudence as adding moral virtue to cleverness | Tertio ostendit quod prudentia super illud principium addit adiunctionem virtutis moralis | 6.10.14 | 6.10.17 | est autem prudentia
                B Moral virtue as not without prudence | Secundo ostendit quod virtus moralis non possit esse sine prudentia | 6.10.14 | 6.11.1 | intendendum utique rursus
                  P Proof that moral virtue is not without prudence | Primo ostendit propositum | 6.11.1 | 6.11.1
                    P Proof by reason: natural virtue and virtue properly so called | Primo ostendit propositum per rationem | 6.11.1 | 6.11.1
                    P Proof from the sayings of others | Secundo per dicta aliquorum | 6.11.1 | 6.11.7 | propter quod aiunt omnes
                      P Socrates's saying | Et primo per dictum Socratis | 6.11.7 | 6.11.7
                        P Socrates's saying stated: all virtues as prudences | Primo proponit dictum Socratis | 6.11.7 | 6.11.7
                        P Where Socrates fell short | ostendit in quo deficiebant | 6.11.8 | 6.11.8 | et Socrates
                      P The saying of the moderns | Secundo per dictum eorum, qui suo tempore erant | 6.11.7 | 6.11.9 | signum autem
                        P The moderns' saying: virtue as according to right reason | Et primo ponit dictum eorum | 6.11.9 | 6.11.9
                        P Where the moderns fell short: virtue as with right reason, not only according to it | Secundo ostendit in quo deficiant | 6.11.9 | 6.11.10 | oportet autem
                  P An incidental doubt solved: whether the virtues can be had apart | Secundo ex hoc solvit quamdam dubitationem incidentem | 6.11.1 | 6.11.12 | sed et ratio sic dissolvetur
                    P The doubt | Et primo movet dubitationem | 6.11.12 | 6.11.12
                    P Solution to the doubt: true of natural virtues, not of moral | Secundo solvit | 6.11.12 | 6.11.13 | hoc enim secundum quidem
                  P Conclusion of the principal intention | Tertio concludit principale intentum | 6.11.1 | 6.11.15 | manifestum autem quamvis
          P Solution to the doubt about the comparison of wisdom and prudence: prudence not ruling wisdom | Secundo de comparatione utriusque | 6.10.10 | 6.11.16 | sed tamen neque principalis
            A First example | Quorum primum est | 6.11.16 | 6.11.16
            A Second example | Secundum exemplum est | 6.11.17 | 6.11.17
"""


def build():
    paras = json.load(open(HERE / 'in/EN.json', encoding='utf-8'))
    lect = {p['k']: p['lectio'] for p in paras}
    out, stack, count, tops = [], [], {}, iter(TOPS)
    for line in OUTLINE.strip('\n').split('\n'):
        if not line.strip():
            continue
        depth = (len(line) - len(line.lstrip(' '))) // 2
        flag, rest = line.strip().split(' ', 1)
        f = [x.strip() for x in rest.split('|')]
        f += [''] * (6 - len(f))
        en, la, said, first, ibi, unsure = f[:6]
        first = first or said
        del stack[depth:]
        if not stack:
            nid, parent = next(tops)
        else:
            parent = stack[-1]
            if flag == 'A':
                n = count.get((parent, 'a'), 0) + 1
                count[(parent, 'a')] = n
                nid = f'{parent}.a{n}'
            else:
                n = count.get(parent, 0) + 1
                count[parent] = n
                nid = f'{parent}.{n}'
        node = {'id': nid, 'parent': parent, 'en': en, 'la': la, 'said': said, 'first': first,
                'ibi': ibi or None, 'lectio': lect[first], 'broad': flag == 'B'}
        if flag == 'A':
            node['arg'] = True
        if unsure:
            node['unsure'] = unsure
        out.append(node)
        stack.append(nid)
    (HERE / 'out/EN-2.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(len(out), 'nodes')


if __name__ == '__main__':
    build()
