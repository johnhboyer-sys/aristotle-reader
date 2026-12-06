"""Builds out/EN-1.json (Aquinas on the Ethics, Books I-III) from the indented outline below.

Line: <indent, 2 spaces a level><flag> en | la | said | first | ibi | unsure
flag B = broad part, P = part, A = listed member (arg). first blank = said; ibi blank = null.
Ids are paths, prefixed "E1:"; top-level nodes are numbered from 0; listed members get a1, a2, ...
Run from the folder: python3 -I out/EN-1.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
TAG = 'E1:'

OUTLINE = r"""
B Prooemium | sapientis est ordinare | 1.1.1 | 1.1.1 | | Aquinas's own opening on moral philosophy and its three parts (1.1.1-6); no division of Aristotle in it
B Preface: the intention, the mode, and the hearer of moral science | praemittit prooemium, in quo tria facit | 1.1.7 | 1.1.7
  P The intention of moral science | Primo enim ostendit de quo est intentio | 1.1.7 | 1.1.7
    P Things needed to show the intention | Primo praemittit quaedam, quae sunt necessaria ad propositum ostendendum | 1.1.7 | 1.1.8
      P The necessity of an end | Primo enim proponit necessitatem finis | 1.1.7 | 1.1.8
        P All human things as ordered to an end | Primo proponit, quod omnia humana ordinantur ad finem | 1.1.7 | 1.1.8
          P Statement that all human things are ordered to the good as end | Primo proponit quod intendit | 1.1.7 | 1.1.8
          P The good defined as what all things desire | Secundo manifestat propositum, ibi, ideo bene enunciaverunt | 1.1.7 | 1.1.9 | ideo bene enunciaverunt
        P The diversity of ends: operations and works | secundo ostendit diversitatem finium | 1.1.7 | 1.1.12 | differentia vero finium
        P Comparison of ends with one another | tertio ponit comparationem finium adinvicem | 1.1.7 | 1.1.14 | quorum autem sunt fines
      P Relation of human acts and habits to the end | secundo habitudinem humanorum actuum ad finem | 1.1.7 | 1.1.15 | multis autem operationibus
        P Diverse arts and operations as ordered to diverse ends | Primo manifestat, quod diversa ordinantur ad diversos fines | 1.1.15 | 1.1.15
        P The order of habits to one another | ponit ordinem habituum adinvicem | 1.1.16 | 1.1.16 | quaecumque autem sunt talium
        P The order of ends according to the order of habits | proponit ordinem finium secundum ordinem habituum | 1.1.17 | 1.1.17 | in omnibus utique
        P The order of ends the same whether the end is a work or an operation | Quarto ostendit non differre quantum ad ordinem finium, utrum finis sit opus vel operatio | 1.1.18 | 1.1.18
    P The best end of human things, the chief concern of the science | Secundo manifestat propositum, ibi, si utique est aliquis finis | 1.1.7 | 1.2.1 | si utique est aliquis finis
      P Existence of a best end in human things | Primo ostendit ex praemissis, esse aliquem finem optimum in rebus humanis | 1.2.1 | 1.2.1
        A Principal argument | Quarum principalis talis est | 1.2.1 | 1.2.1
        A Second argument | Minorem probat secunda ratione ducente ad impossibile | 1.2.2 | 1.2.2
        A Third argument | probat tertia ratione quae est etiam ducens ad impossibile | 1.2.3 | 1.2.3
      P Necessity of knowing the best end | Secundo ostendit, quod necessarium est habere cognitionem de ipso | 1.2.1 | 1.2.5 | igitur ad vitam
        P Knowledge of the best end as necessary to man | Primo ostendit, quod necessarium est homini cognoscere talem finem | 1.2.5 | 1.2.5
        P What must be known of the best end | Secundo ostendit quid de eo cognoscere oporteat | 1.2.5 | 1.2.6 | si autem sic, tentandum est
      P The science to which knowledge of the best end belongs | Tertio ostendit ad quam scientiam pertineat eius cognitio | 1.2.1 | 1.2.7 | Videbitur autem utique principalissimae
        P Argument that knowledge of the best end belongs to political science | Primo ponit rationem ad propositum ostendendum | 1.2.7 | 1.2.7
        P Proof that political science is the most architectonic and most principal | Secundo probat quiddam quod supposuerat | 1.2.7 | 1.2.8 | quas enim esse est debitum
          P Political science as most architectonic | Et primo probat quod sit maxime architectonica | 1.2.8 | 1.2.8
            P The properties of an architectonic science in political science | Primo attribuit politicae, sive civili, ea quae pertinent ad scientiam architectonicam | 1.2.8 | 1.2.8
            P Conclusion: the end of political science as containing the ends of the other practical sciences | Secundo ex his concludit propositum | 1.2.8 | 1.2.11 | utente autem hac
          P Political science as most principal, from its end | Secundo quod sit principalissima | 1.2.8 | 1.2.12 | si enim et idem est uni
  P The mode of treatment in moral science | Secundo modum tractandi | 1.1.7 | 1.3.1 | dicetur autem utique sufficienter
    P The mode of treatment on the teacher's part | Et primo ex parte doctoris | 1.3.1 | 1.3.1
    P The mode of treatment on the hearer's part | secundo ex parte auditoris | 1.3.1 | 1.3.5 | eodem utique modo
  P The hearer of moral science | Tertio qualis debeat esse auditor huius scientiae | 1.1.7 | 1.3.6 | unusquisque autem bene iudicat
    P The insufficient hearer | Et primo ostendit quis sit insufficiens auditor | 1.3.6 | 1.3.6
      P Premise: each judges well only what he knows | Primo praemittit quaedam quae sunt necessaria ad propositum ostendendum | 1.3.6 | 1.3.6
      P Conclusion: the young man as no fit hearer of political science | concludit propositum, scilicet quod iuvenis non est conveniens auditor politicae | 1.3.7 | 1.3.7 | idcirco politicae
    P The useless hearer: the follower of the passions | Secundo quis sit inutilis | 1.3.6 | 1.3.8 | amplius autem passionum
    P The fitting hearer | Tertio ostendit quis sit auditor conveniens | 1.3.6 | 1.3.10 | secundum rationem autem
B Happiness and the virtues | accedit ad tractatum huius scientiae. Et dividitur in partes tres | 1.4.1 | 1.4.1 | | the third part, the completion of the treatise on happiness, begins in Book X ("post haec autem de delectatione") and is not in this file
  B Happiness, the highest of human goods | In prima determinat de felicitate | 1.4.1 | 1.4.1
    P The intention: what the highest of human goods is | Primo dicit de quo est intentio | 1.4.1 | 1.4.1
    B Determination of happiness | Secundo exequitur propositum | 1.4.1 | 1.4.2 | nomine quidem igitur
      B Others' opinions on happiness | Primo prosequitur opiniones aliorum de felicitate | 1.4.2 | 1.4.2
        B Statement of others' opinions on happiness | Primo ponit opiniones aliorum de felicitate | 1.4.2 | 1.4.2
          P Opinions on the last end of human things | Primo ponit opiniones de ultimo fine humanorum | 1.4.2 | 1.4.3
            P Agreement of all on the last end: the name of happiness | Primo ostendit in quo omnes conveniant | 1.4.2 | 1.4.3
            P Differences of opinion on what happiness is | Secundo in quo differant | 1.4.2 | 1.4.4 | de felicitate autem, quae est
              A First difference | Quarum prima accipitur secundum quod multitudo popularium non similiter in hoc sentit cum sapientibus | 1.4.4 | 1.4.4
              A Second difference | Secunda autem differentia est popularium adinvicem | 1.4.5 | 1.4.5
              A Third difference | Tertia autem differentia est eiusdem ad seipsum | 1.4.6 | 1.4.6
          P How these opinions are to be inquired into | Secundo determinat qualiter de huiusmodi opinionibus sit inquirendum | 1.4.2 | 1.4.8 | omnes quidem igitur perscrutari
            P Which opinions are to be examined | Primo ostendit de quibus harum opinionum oportet inquirere | 1.4.8 | 1.4.8
            P The order of reasoning about the opinions: from what is better known to us | Secundo quo ordine | 1.4.8 | 1.4.9 | non lateat autem nos
            P The disposition of the hearer: good habits | Tertio qualiter oporteat auditorem dispositum esse | 1.4.8 | 1.4.11 | propter quod oportet consuetudinibus
        B Inquiry into others' opinions on happiness | Secundo inquirit de eis | 1.4.2 | 1.5.1 | nos autem dicamus unde discessimus
          B Opinions placing happiness in some good of this life | Et primo inquirit de opinione loquentium de felicitate moraliter | 1.5.1 | 1.5.1
            P What is common to these opinions | primo proponit id quod est commune omnibus huiusmodi opinionibus | 1.5.1 | 1.5.1
            P Inquiry into the diversity of these opinions | secundo inquirit de diversitate opinionum | 1.5.1 | 1.5.2
              P Opinions nearer the truth | Primo inquirit de opinionibus, quae magis videntur accedere ad veritatem | 1.5.2 | 1.5.3
                P Happiness placed in the life of pleasure | Primo inquirit de opinione ponente felicitatem in his quae pertinent ad vitam voluptuosam | 1.5.2 | 1.5.3
                  P The opinion placing happiness in pleasure | Primo proponit opinionem | 1.5.2 | 1.5.3
                  P The three lives distinguished: of pleasure, civil, and contemplative | Secundo ex incidenti distinguit vitas | 1.5.2 | 1.5.4 | tres enim sunt
                  P Inquiry into the opinion placing happiness in pleasure | Tertio inquirit de veritate propositae opinionis | 1.5.2 | 1.5.6 | multi quidem igitur
                    P Refutation of the opinion placing happiness in pleasure | Primo improbat eam | 1.5.6 | 1.5.6
                    P The reason leading to the opinion placing happiness in pleasure | Secundo inducit rationem inducentem ad ipsam | 1.5.6 | 1.5.7 | adipiscuntur autem
                P Happiness placed in goods of the civil life | in secunda de opinionibus ponentium felicitatem in his quae pertinent ad vitam civilem | 1.5.2 | 1.5.8 | qui autem excellentes et operativi
                  P Happiness placed in honor | Et primo quantum ad honorem | 1.5.8 | 1.5.8
                    P The opinion placing happiness in honor | Primo proponit opinionem | 1.5.8 | 1.5.8
                    P The reason for the opinion placing happiness in honor | inducit ad hoc rationem | 1.5.9 | 1.5.9 | civilis enim
                    P Refutation of the opinion placing happiness in honor | improbat hanc opinionem duabus rationibus | 1.5.10 | 1.5.10 | videtur autem magis
                      A First argument | Quarum primam ponit | 1.5.10 | 1.5.10
                      A Second argument | Secundam rationem ponit | 1.5.11 | 1.5.11 | amplius autem videntur
                  P Happiness placed in virtue | Secundo quantum ad virtutem | 1.5.8 | 1.5.12 | forsitan autem et magis
                    P The opinion placing happiness in virtue | Primo proponit opinionem | 1.5.12 | 1.5.12
                    P Refutation of the opinion placing happiness in virtue | improbat eam duplici ratione | 1.5.13 | 1.5.13 | videtur autem imperfectior
                      A First argument | Quarum prima talis est | 1.5.13 | 1.5.13
                      A Second argument | Secundam rationem ponit | 1.5.14 | 1.5.14 | et cum his mala pati
                P Mention of the contemplative life | In tertia facit mentionem de vita contemplativa | 1.5.2 | 1.5.15 | tertia autem est
              P The opinion further from the truth: happiness placed in money | In secunda de opinione recedente magis a veritate | 1.5.2 | 1.5.16 | pecuniosus autem violentus quis
                A First argument | Quarum prima talis est | 1.5.17 | 1.5.17
                A Second argument | Secundam rationem ponit | 1.5.18 | 1.5.18 | et divitiae non sunt
          B Refutation of the opinion placing happiness in a separate good | Secundo inquirit de opinione loquentium de felicitate non moraliter | 1.5.1 | 1.6.1 | quod autem universale
            P Necessity of inquiring into the opinion of a separate good | Primo ostendit quod necessarium est inquirere de hac opinione | 1.6.1 | 1.6.1
              P The usefulness of the inquiry | Primo proponit utilitatem huius inquisitionis | 1.6.1 | 1.6.1
              P What seems to hold back the inquiry: friendship with its authors | Secundo ostendit quid videatur huic inquisitioni repugnare | 1.6.1 | 1.6.2 | etsi obvia tali quaestione facta
              P Truth to be preferred to friends | Tertio ostendit, quod illud non debeat retrahere ab inquisitione huius veritatis | 1.6.1 | 1.6.3 | videbitur autem utique melius
            P Refutation of Plato's opinion that happiness consists in a common idea of the good | Secundo incipit eam improbare | 1.6.1 | 1.6.6 | ferentes autem opinionem hanc
              P Proof that there is no one common idea of the good | Primo ostendit, quod non est una communis idea boni | 1.6.6 | 1.6.6
                P Arguments against one common idea of the good | Primo ostendit, quod non sit una communis idea boni | 1.6.6 | 1.6.6
                  A First argument | Quarum prima sumitur ex ipsa positione Platonicorum | 1.6.7 | 1.6.7
                  A Second argument | Secundam rationem ponit | 1.6.8 | 1.6.8 | amplius quia bonum
                  A Third argument | Tertiam rationem ponit | 1.6.9 | 1.6.9 | amplius autem quia eorum quae sunt
                P The Platonists' naming of the idea as the good per se | Secundo inquirit de modo loquendi, quo Platonici hanc ideam nominabant | 1.6.6 | 1.7.1 | quaeret autem utique aliquis
                  P The separate good as not fittingly named the good per se | Primo ostendit, quod illud bonum separatum, non convenienter nominatur per se bonum | 1.7.1 | 1.7.1
                    P Proof that the separate good is not fittingly called the good per se | Primo ostendit, quod illud bonum separatum non convenienter dicitur per se bonum | 1.7.1 | 1.7.2
                    P Exclusion of a reply from the perpetuity of the separate good | Secundo excludit quandam responsionem | 1.7.1 | 1.7.3 | sed quidem neque perpetuum esse
                    P Comparison with the Pythagoreans' opinion | tertio comparat hoc dictum opinioni Pictagoricorum | 1.7.1 | 1.7.5 | probabilius autem videntur
                  P The good per se as incompatible with a common idea of all goods | Secundo ostendit, quod ponere bonum separatum esse per se bonum repugnat ei quod dicitur ipsum esse communem ideam omnium bonorum | 1.7.1 | 1.7.7 | his autem, quae dicta sunt
                    P The good per se as no common idea of all goods | Primo ostendit, quod per se bonum non potest esse communis idea omnium bonorum | 1.7.7 | 1.7.7
                    P The good per se as no common idea even of all things good per se | Secundo, quod non potest esse communis idea etiam omnium quae dicuntur per se bona | 1.7.7 | 1.7.9 | dividentes igitur
                      P The intention: one notion of the good per se not fitting all things good per se | Et primo dicit de quo est intentio | 1.7.9 | 1.7.9
                      P The question which things are to be held good in themselves | ad hoc investigandum proponit quamdam quaestionem | 1.7.10 | 1.7.10 | secundum se ipsa autem
                      P Deduction of the second member: the idea alone good in itself, and so empty | deducit hoc secundum membrum immediate praemissum | 1.7.11 | 1.7.11 | quare erit
                      P Deduction of the first member: no one notion of goodness in things good in themselves | deducit primum membrum | 1.7.12 | 1.7.12 | si sunt et haec
                    P Answer to the question how goods are called good by diverse notions | Tertio respondet cuidam quaestioni | 1.7.7 | 1.7.13 | sed qualiter utique
              P Proof that even if there were a common idea of the good, happiness would not consist in it | Secundo ostendit, quod etiam si esset, non consisteret in ea humana felicitas | 1.6.6 | 1.8.1 | sed forte haec quidem relinquendum est nunc
                P Proof that the common idea of the good is not the good sought | Primo probat propositum | 1.8.1 | 1.8.1
                P A reply: the separate good as a pattern for the goods we seek | Secundo ponit quandam responsionem | 1.8.1 | 1.8.3 | forte autem alicui videbitur
                P Refutation of the reply that the separate good is a pattern | Tertio excludit eam | 1.8.1 | 1.8.4 | probabilitatem quidem igitur
                  A First argument | Quarum prima sumitur ex eo quod communiter observatur | 1.8.4 | 1.8.4
                  A Second argument | Secundam rationem ponit | 1.8.5 | 1.8.5 | inutile autem
      B The proper account of happiness | Secundo determinat de ipsa secundum propriam sententiam | 1.4.2 | 1.9.1 | rursus autem redeamus ad quaesitum bonum
        B What happiness is, and the doubt whether anyone is happy in this life | Prima autem pars dividitur in partes duas | 1.9.1 | 1.9.1
          B What happiness is | in prima ostendit quid sit felicitas | 1.9.1 | 1.9.1
            B The conditions and definition of happiness | Primo ostendit quid sit felicitas | 1.9.1 | 1.9.1
              B The common conditions of happiness | primo ponit quasdam communes condiciones felicitatis | 1.9.1 | 1.9.2
                P Happiness as the last end | Primo ponit felicitatem esse ultimum finem | 1.9.1 | 1.9.2
                P The conditions of the last end | Secundo ponit conditiones, quae competunt ultimo fini | 1.9.1 | 1.9.5 | hoc autem adhuc magis explanare
                  P The last end as perfect | primo quidem quod sit perfectum | 1.9.5 | 1.9.5
                  P The last end as self-sufficient | secundo quod sit per se sufficiens | 1.9.5 | 1.9.10 | videtur autem et ex per se sufficientia
                    P Self-sufficiency as to what belongs to sufficiency | Et primo quantum ad id quod pertinet ad rationem sufficientiae | 1.9.10 | 1.9.10
                    P Self-sufficiency as to what "per se" adds | secundo quantum ad id quod additur per se | 1.9.10 | 1.9.13 | amplius autem omnium
              B The definition of happiness | secundo inquirit felicitatis essentiam | 1.9.1 | 1.10.1 | sed forte felicitatem quidem
                P The need of seeking the definition of happiness | Primo ostendit necessitatem huius inquisitionis | 1.10.1 | 1.10.1
                P The search for the definition of happiness | Secundo venatur definitionem felicitatis | 1.10.1 | 1.10.2 | forte utique fiet hoc
                  P The genus of happiness: operation | Primo inquirit genus eius | 1.10.2 | 1.10.2
                    P Happiness as an operation of man | Primo ostendit quod felicitas est operatio hominis | 1.10.2 | 1.10.2
                    P Proof that man has a proper operation | Secundo ostendit quod hominis sit aliqua propria operatio | 1.10.2 | 1.10.4 | utrum igitur textoris quidem
                      P Proof of man's proper operation from what belongs to man | Primo quidem per ea quae accidunt homini | 1.10.4 | 1.10.4
                      P Proof of man's proper operation from the parts of man | ostendit idem per hominis partes | 1.10.5 | 1.10.5 | vel quemadmodum oculi
                    P What man's proper operation is: life according to reason | tertio ostendit, quae sit propria operatio hominis | 1.10.2 | 1.10.6 | quid igitur hoc utique erit
                  P The differences of happiness | Secundo differentias eius | 1.10.2 | 1.10.10 | si autem est opus hominis
                    P Happiness as operation according to virtue | Primo igitur accipit ex praemissis quod proprium opus hominis sit operatio animae | 1.10.10 | 1.10.10
                    P Happiness as in a complete life | Secunda pars incipit ibi, amplius autem | 1.10.10 | 1.10.12 | amplius autem
                P The definition as not yet sufficient | Tertio ostendit quod praemissa definitio non est sufficiens | 1.10.1 | 1.11.1 | circumscribatur quidem igitur
                  P What remains to be done | Primo ostendit quid restat agendum | 1.11.1 | 1.11.1
                    P What has been done and what remains: an outline to be filled in | Primo proponit quid sit factum et quid restet agendum | 1.11.1 | 1.11.1
                    P The reason for proceeding from outline to completion | assignat rationem eius quod dictum est | 1.11.2 | 1.11.2 | videbitur autem utique
                    P Time as a help in completing what is outlined | ostendit per quid homo ad praedicta iuvetur | 1.11.3 | 1.11.3 | et tempus talium
                  P How it is to be done: certainty according to the matter | Secundo quomodo id agere oporteat | 1.11.1 | 1.11.5 | meminisse autem et praedictorum oportet
                    P The rule of certainty in general | Et primo proponit hoc in generali | 1.11.5 | 1.11.5
                    P The rule of certainty in particular | manifestat, quod dixerat, in speciali | 1.11.6 | 1.11.6 | et enim tector et geometra
                      P What must be observed differently in different matters | Et primo quantum ad id quod diversimode in diversis observari oportet | 1.11.6 | 1.11.6
                        A First diversity | Circa primum tradit duplicem diversitatem | 1.11.6 | 1.11.6
                        A Second diversity | Aliam autem diversitatem tangit | 1.11.7 | 1.11.7 | non expetendum autem
                      P What must be observed in common in all matters | secundo quantum ad id quod communiter in omnibus observandum est | 1.11.6 | 1.11.8 | pertransire autem oportet
            B Agreement of what is said about happiness with its definition | Secundo ostendit quod praemissae sententiae concordant omnia, quae dicuntur de felicitate | 1.9.1 | 1.12.1 | scrutandum ergo de ipso
              P The intention: examining happiness also from what is said of it | Primo dicit de quo est intentio | 1.12.1 | 1.12.1
              P Agreement shown in what others say and in what was proposed above | Secundo exequitur propositum | 1.12.1 | 1.12.3 | divisis itaque
                P Agreement with what others say of happiness | Et primo quantum ad ea quae ab aliis de felicitate dicuntur | 1.12.3 | 1.12.3
                  P Agreement with what others say in concord | Primo ostendit, quod praedictae sententiae de felicitate conveniunt ea quae concorditer ab aliis dicuntur | 1.12.3 | 1.12.3
                    P Agreement with what the wise commonly say | Primo ostendit, quod dictae descriptioni felicitatis concordant ea quae communiter a sapientibus dicuntur | 1.12.3 | 1.12.4
                      P Agreement shown from the division of goods into three | Primo quidem dividendo bona humana in tria | 1.12.4 | 1.12.4
                      P Agreement shown from happiness as an operation, not a work | ostendit idem alio modo | 1.12.6 | 1.12.6 | recte autem
                    P Agreement with what all commonly say: the happy man lives well and does well | Secundo ostendit idem de his quae dicuntur communiter ab omnibus | 1.12.3 | 1.12.7 | consonat autem rationi
                  P Agreement with what others say in disagreement | Secundo quod etiam conveniunt ei ea in quibus alii discordant | 1.12.3 | 1.12.8 | videntur autem et quaesita
                    P The points on which men differ about happiness | Primo proponit ea in quibus homines differunt circa felicitatem | 1.12.8 | 1.12.8
                      P Statement that all the points sought agree with the definition | Primo proponit quod intendit | 1.12.8 | 1.12.8
                      P The diverse opinions on happiness | ponit diversas opiniones de felicitate | 1.12.9 | 1.12.9 | his quidem enim
                        A First opinion | quidam enim posuerunt quod universaliter quaelibet virtus sit felicitas | 1.12.9 | 1.12.9
                        A Second opinion | Secunda opinio est | 1.12.10 | 1.12.10
                        A Third opinion | Tertia opinio est | 1.12.11 | 1.12.11
                      P The difference among those who hold these opinions | assignat differentiam opinantium praedicta | 1.12.12 | 1.12.12 | horum autem haec quidem
                    P Agreement of each opinion with the definition of happiness | Secundo ostendit, quod singula eorum praemissae sententiae conveniunt | 1.12.8 | 1.12.13 | dicentibus quidem igitur
                      P The first opinion: happiness as virtue | Et primo ostendit hoc de prima opinione | 1.12.13 | 1.12.13
                        P Agreement of the first opinion with the definition | primo ostendit (in) quo prima opinio conveniat cum sua sententia | 1.12.13 | 1.12.13
                        P Superiority of the definition to the first opinion: operation, not habit | secundo ostendit in quo sua sententia melior sit | 1.12.13 | 1.12.14
                          P Superiority shown by reason: use better than possession | Et primo per rationem | 1.12.14 | 1.12.14
                          P Superiority shown by human custom: the crown to those who contend | Secundo per humanam consuetudinem | 1.12.14 | 1.12.15 | quemadmodum autem
                      P The second opinion: happiness as virtue with pleasure | Secundo de secunda, quae addidit voluptatem | 1.12.13 | 1.13.1 | est autem et vita ipsorum
                        P Agreement of the second opinion with the definition | Primo ostendit in quo conveniat haec positio cum sua sententia | 1.13.1 | 1.13.1
                          P Statement that the life of the virtuous is pleasant in itself | primo proponit quod intendit | 1.13.1 | 1.13.1
                          P Proof that the life of the virtuous is pleasant in itself | Secundo manifestat propositum | 1.13.1 | 1.13.2 | delectari quidem enim
                            P Pleasure in the operation of virtue | Et primo ostendit, quod in operatione virtutis sit delectatio | 1.13.2 | 1.13.2
                            P The pleasure of virtue as greater than other pleasures | Secundo ostendit, quod haec delectatio est potior aliis | 1.13.2 | 1.13.3 | multis quidem igitur
                        P Shortcoming of the second opinion: virtue needs no pleasure added | Secundo ostendit in quo deficiat | 1.13.1 | 1.13.4 | nihil autem indiget voluptate
                          P Statement that the virtuous life needs no pleasure added | Primo proponit quod intendit | 1.13.4 | 1.13.4
                          P Proof that the virtuous life needs no pleasure added | Secundo manifestat propositum | 1.13.4 | 1.13.5 | cum dictis enim
                            P The virtuous life as pleasant in itself | Primo probat quod vita virtuosa habet delectationem in seipsa | 1.13.5 | 1.13.5
                            P The virtuous life as also beautiful and good in the highest degree | Secundo ostendit quod insuper habet pulchritudinem et bonitatem secundum excellentiam | 1.13.5 | 1.13.6 | quinimmo et pulchrae
                            P Exclusion of the opinion that the best, the most beautiful, and the most pleasant are divided among different things | Tertio excludit circa hoc quandam sententiam falsam | 1.13.5 | 1.13.8 | et non divisa sunt haec
                      P The third opinion: external goods added | Tertio de tertia, quae addidit exteriora bona | 1.12.13 | 1.13.9 | videtur tamen et eorum
                        P Agreement of the third opinion with the truth: happiness as needing external goods | Primo proponit in quo haec opinio veritati conveniat | 1.13.9 | 1.13.9
                        P Proof that happiness needs external goods | Secundo manifestat propositum | 1.13.9 | 1.13.10 | impossibile enim
                        P Conclusion: why some made happiness the same as good fortune | Tertio inducit conclusionem ex dictis | 1.13.9 | 1.13.11 | unde in idem
                    P The question of the cause of happiness | tertio movet ex praemissis quamdam quaestionem, et solvit | 1.12.8 | 1.14.1 | unde et quaeritur
                      P The question of the cause of happiness raised | Et primo movet quaestionem | 1.14.1 | 1.14.1
                      P The question of the cause of happiness determined | Secundo determinat eam | 1.14.1 | 1.14.3 | siquidem igitur
                        P Determination by considering each member of the question | Et primo quasi per modum divisivum considerando singula membra quaestionis | 1.14.3 | 1.14.3
                          P Happiness from a divine cause as most reasonable | Primo ostendit quod maxime rationabile est quod felicitas sit ex causa divina | 1.14.3 | 1.14.3
                          P Happiness from a human cause as tolerable | Secundo ostendit quod tolerabile est quod sit ex causa humana | 1.14.3 | 1.14.5 | videtur autem
                            P Proof that a human cause leaves happiness something best and divine | Primo quidem per hoc quod si est a causa humana, non removetur id quod est proprium felicitati | 1.14.5 | 1.14.5
                            P Proof that a human cause keeps happiness common to all who share the nature | ostendit idem per hoc quod haec positio conservat felicitati id quod pertinet ad finem alicuius naturae | 1.14.6 | 1.14.6 | erit autem
                          P Happiness from fortune as intolerable | Tertio ostendit quod inconveniens est quod sit ex causa fortuita | 1.14.3 | 1.14.7 | si autem est ita
                            A First argument | Quarum prima talis est | 1.14.7 | 1.14.7
                            A Second argument | Secundam rationem ponit | 1.14.8 | 1.14.8 | maximum autem et optimum
                        P Determination from the definition of happiness | Secundo per rationem communem sumptam ex definitione felicitatis | 1.14.3 | 1.14.9 | manifestum est autem ex ratione
                P Agreement with what was proposed above about happiness | secundo quantum ad ea quae supra ab ipso de felicitate sunt proposita | 1.12.3 | 1.14.10 | confessa autem haec utique erunt
                  P Agreement with what was said in the preface: happiness as the end of political science | Primo ostendit quod consonat his quae ab eo supra de felicitate sunt dicta | 1.14.10 | 1.14.10
                  P Conclusion: who is rightly not called happy | Secundo concludit quid secundum hanc sententiam recte dicendum sit | 1.14.10 | 1.14.11 | decenter igitur neque bovem
                    P Irrational animals excluded from happiness | Et primo dicit, quod nullum animal irrationale dicitur esse felix | 1.14.11 | 1.14.11
                    P Children excluded from happiness | excludit a felicitate etiam pueros | 1.14.12 | 1.14.12 | propter hanc autem causam
          B The doubt whether anyone may be called happy in this life | In secunda removet quamdam dubitationem | 1.9.1 | 1.15.1 | multae autem transmutationes fiunt
            P The motive of the doubt: changes of fortune | Primo ponit dubitationis motivum | 1.15.1 | 1.15.1
            P The doubt stated | Secundo ponit dubitationem | 1.15.1 | 1.15.3 | utrum igitur nullum alium hominem
              P The question from Solon's saying: no one happy while he lives | Et primo proponit quaestionem | 1.15.3 | 1.15.3
              P Objection to Solon's saying | Secundo obiicit ad eam | 1.15.3 | 1.15.4 | si autem utique
              P Exclusion of a reply: the dead as happy because beyond evils | Tertio excludit quamdam responsionem | 1.15.3 | 1.15.5 | si autem non dicimus
                P First argument against the reply | Et hoc duabus rationibus | 1.15.5 | 1.15.5 | | Aquinas counts two reasons but divides the first, so both are made parts rather than listed members
                  P The reply stated and refuted | Primo proponit responsionem et improbat eam | 1.15.5 | 1.15.5
                  P A question raised: whether the fortunes of descendants touch the dead | Secundo ex hoc movet quamdam quaestionem | 1.15.5 | 1.15.7 | quaestionem autem et haec tribuunt
                P Second argument against the reply | quarum secundam ponit | 1.15.5 | 1.15.9 | sed revertendum ad prius quaesitum
            P Solution to the doubt | tertio ponit solutionem | 1.15.1 | 1.16.1 | vel fortunas quidem sequi
              P Solution to the principal doubt: happiness and changes of fortune | Et primo solvit principalem dubitationem | 1.16.1 | 1.16.1
                P Premise: operations according to virtue as chief in happiness | Primo praemittit quiddam quod est necessarium ad quaestionis solutionem | 1.16.1 | 1.16.1
                P The premise applied to the solution | Secundo applicat ad solutionem praesentis quaestionis | 1.16.1 | 1.16.2 | testatur autem sermoni
                  P Operations according to virtue as the most lasting of human things | Et primo ostendit, quod operationes secundum virtutem, maxime inveniuntur permanentes inter omnes res humanas | 1.16.2 | 1.16.2
                  P Happiness as able to last through the whole of life | Secundo ostendit quod secundum praedicta poterit felicitas permanere per totam vitam | 1.16.2 | 1.16.5 | existet autem utique
                    P Proof from the operations themselves | Et hoc primo probat per ipsas operationes | 1.16.5 | 1.16.5 | semper enim
                    P Proof from the goods of fortune | ostendit idem ex bonis fortunae | 1.16.7 | 1.16.7 | et fortunas feret
                  P Avoidance of the unfitting consequences | Tertio ostendit, quod secundum praedicta evitantur omnia inconvenientia | 1.16.2 | 1.16.12 | si autem sunt operationes dominae vitae
              P Solution to the secondary doubt: the fortunes of friends and descendants | Secundo secundariam | 1.16.1 | 1.17.1 | pronepotum autem fortunas
                P The fortunes of friends compared with one's own | Primo comparat fortunia et infortunia circa amicos contingentia his quae contingunt circa ipsum hominem | 1.17.1 | 1.17.1
                  P What befalls friends as redounding to oneself | Primo proponit quod ea quae circa amicos contingunt, redundant in ipsum hominem | 1.17.1 | 1.17.1
                  P Which fortunes of friends redound, and how much | Secundo ostendit quae et qualia | 1.17.1 | 1.17.2 | multis autem et omnimodas
                P What befalls the dead compared with what befalls the living | Secundo comparat ea quae contingunt circa mortuum his quae contingunt circa vivum | 1.17.1 | 1.17.4 | differt autem passionum
                  P The difference between the living and the dead in this | Primo ostendit quomodo differenter se habeat quantum ad hoc circa vivos et mortuos | 1.17.4 | 1.17.4
                  P Whether the fortunes of friends redound to the dead | Secundo inquirit utrum accidentia amicorum redundant ad mortuos | 1.17.4 | 1.17.7 | magis autem fortassis
                    P Inquiry whether the dead share in the goods and evils of this life | Et primo inquirit propositum | 1.17.7 | 1.17.7
                    P Conclusion: friends' fortunes touch the dead, but do not change their state | Secundo concludit principale intentum | 1.17.7 | 1.17.8 | conferre quidem igitur
        B A property of happiness: among goods honored, not praised | In secunda determinat de quadam proprietate felicitatis | 1.9.1 | 1.18.1 | determinatis autem his, scrutemur de felicitate
          P The question whether happiness is among things praised or things honored | Et primo movet quaestionem | 1.18.1 | 1.18.1
          P Determination: happiness among things honored | Secundo determinat veritatem | 1.18.1 | 1.18.3 | videtur autem omne laudabile
            P Happiness as honored because perfect and best | Et primo ostendit felicitatem esse bonorum honorabilium, ex hoc quod est quiddam perfectum et optimum | 1.18.3 | 1.18.3
              P What praise belongs to | Primo ostendit qualium sit laus | 1.18.3 | 1.18.3
                P Statement: the praiseworthy as praised for its relation to something else | Primo proponit quod intendit | 1.18.3 | 1.18.3
                P Proof of what praise belongs to | Secundo manifestat propositum | 1.18.3 | 1.18.4 | iustum enim
                  P Proof from human praises | Et primo ex laudibus humanis | 1.18.4 | 1.18.4
                  P Proof from divine praises | Secundo ex laudibus divinis | 1.18.4 | 1.18.6 | manifestum autem est hoc et ex his
              P Conclusion: of the best there is not praise but something better | Secundo concludit quod optimorum non est laus, sed aliquid melius | 1.18.3 | 1.18.7
                P The conclusion stated | Et primo ponit conclusionem in hunc modum | 1.18.7 | 1.18.7
                P The conclusion shown from what is commonly said | manifestat conclusionem praemissam per ea quae communiter dicuntur | 1.18.8 | 1.18.8 | quemadmodum videtur
                  P As to things for which there is something better than praise | Et primo quantum ad ea quorum est aliquid melius laude | 1.18.8 | 1.18.8
                    P What is commonly held | Primo inducit ad propositum manifestandum id quod communiter videtur | 1.18.8 | 1.18.8
                    P What Eudoxus held | Secundo id quod visum fuit Eudoxo | 1.18.8 | 1.18.9 | videtur autem et Eudoxus
                  P As to things for which there is praise | Secundo quantum ad ea quorum est laus | 1.18.8 | 1.18.10 | laus quidem enim
            P Happiness as honored because it is a principle | in secunda parte ex hoc, quod habet rationem principii | 1.18.3 | 1.18.11 | videtur autem ita habere
  B The virtues | In secunda parte determinat de virtutibus | 1.4.1 | 1.19.1 | si autem est felicitas operatio quaedam secundum virtutem
    B Things required beforehand for the consideration of virtue | Et primo praemittit quaedam quae exiguntur ad considerationem virtutis | 1.19.1 | 1.19.1
      P Why the consideration of virtue belongs to this science | Primo ostendit quod ad hanc scientiam pertineat de virtute considerare | 1.19.1 | 1.19.1
        P Proof from happiness | Primo quidem ratione assumpta ex parte felicitatis | 1.19.1 | 1.19.1
        P Proof from the proper notion of this science | probat propositum ex propria ratione huius scientiae | 1.19.2 | 1.19.2 | videtur autem et secundum veritatem
      P The parts of the soul | Secundo assumit quaedam quae oportet cognoscere de partibus animae | 1.19.1 | 1.19.3 | de virtute autem perscrutandum
        P The need to consider the parts of the soul in this science | Primo ostendit quod necessarium est huiusmodi assumi in hac scientia | 1.19.3 | 1.19.3
          P That the political science must consider something of the parts of the soul | Primo ostendit quod necesse est huic scientiae quod considerat quaedam de partibus animae | 1.19.3 | 1.19.3
          P How far it must consider them | Secundo ostendit qualiter debeat ea considerare | 1.19.3 | 1.19.5 | contemplandum autem
        P The parts of the soul assumed | Secundo assumit ea | 1.19.3 | 1.19.6 | dicuntur autem de hac
          P Division of the soul into rational and irrational | Et primo dividit partes animae in rationale et irrationale | 1.19.6 | 1.19.6
            P The division stated | Primo ponit divisionem | 1.19.6 | 1.19.6
            P A doubt set aside: whether the two parts differ in subject or only in notion | Secundo dicit praetermittendam quamdam dubitationem | 1.19.6 | 1.19.7 | haec autem utrum
          P Subdivision of the irrational part | secundo subdividit irrationale | 1.19.6 | 1.20.1 | irrationabilis autem
            P The vegetative part | Et primo ponit unum membrum divisionis | 1.20.1 | 1.20.1
              P The vegetative part, common to all living things | primo proponit quandam partem animae irrationalem | 1.20.1 | 1.20.1
              P The vegetative part as not properly human | Secundo ostendit quod illa pars animae non est proprie humana | 1.20.1 | 1.20.3 | haec quidem igitur
                P Conclusion from the foregoing that the vegetative part is not human | Et primo concludit hoc ex praedictis | 1.20.3 | 1.20.3
                P A sign: in sleep the good and the bad do not differ | addit manifestationem ex quodam evidenti signo | 1.20.4 | 1.20.4 | videtur enim
            P The appetitive part, irrational but sharing in reason | Secundo ponit aliud | 1.20.1 | 1.20.6 | videtur utique et alia quaedam
              P Statement of another irrational part sharing in reason | Et primo proponit quod intendit | 1.20.6 | 1.20.6
              P Proof concerning the appetitive part | Secundo probat propositum | 1.20.6 | 1.20.7 | incontinentis enim
                P Proof that the appetitive is another irrational part | Et primo quod sit quaedam alia pars animae irrationalis | 1.20.7 | 1.20.7
                P Proof that the appetitive part shares in reason | secundo quod participet rationem | 1.20.7 | 1.20.9 | ratione autem et hoc videtur
                  P Sharing in reason shown from what happens within man | Et primo manifestat hoc ex his quae intra hominem aguntur | 1.20.9 | 1.20.9
                    P The appetitive part as obeying reason | Primo ostendit quod hoc irrationale participat rationem | 1.20.9 | 1.20.9
                    P The difference between the two irrational parts | Secundo quasi concludit differentiam huius irrationalis partis ad eam quae supra posita est | 1.20.9 | 1.20.10 | videtur utique et irrationabile duplex
                  P Sharing in reason shown from what is done outside man: admonition and rebuke | Secundo ex his quae aguntur extra hominem | 1.20.9 | 1.20.11 | quoniam autem suadetur
          P Subdivision of the rational part | tertio subdividit rationale | 1.19.6 | 1.20.12 | si autem oportet et hoc
      P Division of virtue according to the parts of the soul: intellectual and moral | tertio secundum divisionem partium animae dividit virtutem | 1.19.1 | 1.20.13 | determinatur autem virtus
    B Determination of the virtues | Secundo incipit determinare de virtute in principio secundi libri | 1.19.1 | 2.1.1 | duplici autem virtute existente | the second part, on things that follow on or accompany the virtues, begins in Book VII ("post haec autem dicendum aliud facientes principium") and is not in this file
      B The virtues themselves | Et dividitur in partes duas | 2.1.1 | 2.1.1 | | Aquinas names only the second part (Book VII on); this first part is left unnamed in 2.1.1. The intellectual virtues (Book VI) are its second child, not in this file
        B The moral virtues | in prima determinat de virtutibus moralibus | 2.1.1 | 2.1.1
          B The moral virtues in common: virtue and the principles of its acts | in prima determinat ea quae pertinent ad virtutes morales in communi | 2.1.1 | 2.1.1
            B Moral virtue in common | in prima determinat de virtute morali in communi | 2.1.1 | 2.1.1
              B The cause of moral virtue | Prima autem pars dividitur in partes tres | 2.1.1 | 2.1.1 | | 2.1.1 names the second and third parts only; the first is named from 2.5.1, "Postquam philosophus determinavit de causa virtutis"
                B Moral virtue as caused in us by works | Primo ostendit quod virtus moralis causatur in nobis ex operibus | 2.1.1 | 2.1.1
                  P The cause of the generation of virtue | Primo ostendit quae sit causa generationis virtutis | 2.1.1 | 2.1.2
                    P Moral virtue as in us from habituation | Primo proponit quod virtus moralis sit in nobis ex consuetudine operum | 2.1.1 | 2.1.2
                    P Moral virtue as not in us from nature | Secundo ostendit quod non est in nobis a natura | 2.1.1 | 2.1.4 | ex quo et manifestum
                      A First argument | Quarum prima talis est | 2.1.4 | 2.1.4
                      A Second argument | Secundam rationem ponit | 2.1.6 | 2.1.6 | adhuc quaecumque natura quidem
                    P A sign: legislators make citizens good by habituation | Tertio manifestat quod dixerat, per signum | 2.1.1 | 2.1.7 | testatur autem et quod fit
                  P The cause of the corruption of virtue | Secundo quae sit causa corruptionis ipsius | 2.1.1 | 2.1.8 | adhuc ex eisdem
                    P Virtue as corrupted by the same works that cause it | Et primo ostendit propositum | 2.1.8 | 2.1.8
                    P Corollary: the need to take care what operations one performs | Secundo infert quoddam corollarium ex dictis | 2.1.8 | 2.1.10 | propter quod oportet
                B The operations from which virtue is caused | secundo ostendit ex qualibus operibus causetur in nobis | 2.1.1 | 2.2.1 | quoniam igitur praesens negotium
                  P The quality of the operations that cause virtue | Primo ostendit quales sint operationes ex quibus virtus causatur in nobis | 2.2.1 | 2.2.1
                    P The need of the present inquiry, and its supposition | Primo ostendit necessitatem praesentis inquisitionis | 2.2.1 | 2.2.1
                      P The need of the inquiry: moral philosophy as for the sake of operation | Circa primum duo facit. Primo ostendit necessitatem praesentis inquisitionis | 2.2.1 | 2.2.1
                      P What must be supposed: operation according to right reason | Secundo ostendit quid oporteat hic supponere | 2.2.1 | 2.2.3 | secundum rectam quidem igitur
                    P The mode of inquiry: in outline, not with certainty | Secundo determinat modum inquirendi | 2.2.1 | 2.2.4 | illud autem praeconfessum sit
                    P The operations from which virtues are caused | Tertio ostendit ex qualibus operationibus causantur virtutes | 2.2.1 | 2.2.6
                      P Virtue as caused by operations in the mean and corrupted by excess and defect | Primo ostendit ex qualibus operationibus causatur virtus | 2.2.6 | 2.2.6
                      P Virtue once caused as producing like operations | Secundo ostendit, quod virtus causata similes operationes producit | 2.2.6 | 2.2.10 | sed non solum generationes
                  P The sign of virtue already generated: pleasure and sorrow | Secundo ostendit quid sit signum virtutis iam generatae in nobis | 2.2.1 | 2.3.1 | signum autem oportet facere
                    P Statement that pleasure or sorrow following on operations is the sign of habits | Primo proponit quod intendit | 2.3.1 | 2.3.1
                    P Proof that virtue is about pleasures and sorrows | Secundo probat propositum | 2.3.1 | 2.3.4 | propter voluptatem quidem enim
                      P Arguments from what belongs to virtue | Et primo rationibus sumptis ex his quae pertinent ad virtutem | 2.3.4 | 2.3.4
                        A First argument | Quarum prima sumitur ex studio hominum tendentium in virtutem | 2.3.4 | 2.3.4
                        A Second argument | Secundam rationem ponit | 2.3.5 | 2.3.5 | adhuc autem si virtutes
                        A Third argument | Tertiam rationem ponit | 2.3.6 | 2.3.6 | demonstrant autem et poenae
                        A Fourth argument | Quartam rationem ponit | 2.3.7 | 2.3.7 | adhuc autem, sicut prius
                      P Arguments from the virtuous man | Secundo ex parte ipsius hominis virtuosi | 2.3.4 | 2.3.9 | fiet autem utique nobis
                        A First argument | Quarum prima sumitur ex communitate delectationum | 2.3.9 | 2.3.9
                        A Second argument | Secundam rationem ponit | 2.3.12 | 2.3.12 | adhuc autem ex puero
                        A Third argument | Tertiam rationem ponit | 2.3.13 | 2.3.13 | regulamus autem
                        A Fourth argument | Quartam rationem ponit | 2.3.14 | 2.3.14 | adhuc autem difficilius
                B A doubt: how men become just by doing just things | In tertia parte movet quamdam dubitationem circa praedicta | 2.1.1 | 2.4.1 | quaeret autem utique aliquis
                  P The doubt raised from the likeness of the arts | Primo movet dubitationem | 2.4.1 | 2.4.1
                  P Solution to the doubt | Secundo solvit eam | 2.4.1 | 2.4.2 | vel neque in artibus
                    P Solution by denying what was assumed of the arts | Et primo interimendo id quod assumebatur de artibus | 2.4.2 | 2.4.2
                    P Solution by denying the likeness of the virtues to the arts | Secundo interimendo similitudinem, quae proponebatur inter virtutes et artes | 2.4.2 | 2.4.3 | adhuc autem neque simile
                      P The unlikeness of the arts to virtue: what the virtuous act requires | Primo interimit similitudinem artium ad virtutem | 2.4.3 | 2.4.3
                      P The solution concluded | Secundo concludit solutionem | 2.4.3 | 2.4.6 | res quidem igitur iustae
                  P Conclusion: man becomes just by doing just things | Tertio ex determinatione quaestionis inducit conclusionem principaliter intentam | 2.4.1 | 2.4.8 | bene igitur dicitur
                    P The conclusion drawn | Et primo concludit propositum | 2.4.8 | 2.4.8
                    P Rebuke of the error of those who reason about virtue instead of acting | Secundo arguit quorumdam errorem | 2.4.8 | 2.4.9 | sed multi haec quidem
              B What moral virtue is | In secunda inquirit quid sit virtus moralis | 2.1.1 | 2.5.1 | post haec autem quid est virtus
                B The definition of virtue and its application to the single virtues | Prima autem pars dividitur in partes duas | 2.5.1 | 2.5.1
                  B The definition of virtue in general | Prima autem dividitur in partes duas | 2.5.1 | 2.5.1
                    B The genus and difference of virtue | Circa primum duo facit | 2.5.1 | 2.5.1
                      B The genus of virtue: habit | Primo investigat genus virtutis | 2.5.1 | 2.5.1
                        P The division of what is in the soul: passions, powers, and habits | Primo proponit divisionem | 2.5.1 | 2.5.2
                        P The members of the division explained | Secundo exponit membra eius | 2.5.1 | 2.5.3 | dico autem passiones
                          P What passions are | Et primo manifestat quae sint passiones | 2.5.3 | 2.5.3
                          P What powers are | secundo quae sint potentiae | 2.5.3 | 2.5.9 | potentias autem
                          P What habits are | tertio qui sint habitus | 2.5.3 | 2.5.10 | habitus autem secundum quos
                        P Argument from the division | tertio ex divisione posita argumentatur | 2.5.1 | 2.5.11 | passiones quidem igitur
                          P The virtues as not passions | Et primo ostendit quod virtutes non sunt passiones | 2.5.11 | 2.5.11
                            A First argument | Quarum prima talis est | 2.5.11 | 2.5.11
                            A Second argument | Secundam rationem ponit | 2.5.12 | 2.5.12 | et quoniam secundum passiones quidem
                            A Third argument | Tertiam rationem ponit | 2.5.13 | 2.5.13 | adhuc irascimur quidem et timemus
                            A Fourth argument | Quartam rationem ponit | 2.5.14 | 2.5.14 | adhuc autem secundum passiones quidem moveri
                          P The virtues as not powers | Secundo, quod non sunt potentiae | 2.5.11 | 2.5.15 | propter haec autem neque potentiae
                            A First argument | Quarum prima sumitur secundum rationem boni et mali | 2.5.15 | 2.5.15
                            A Second argument | Secundam rationem ponit | 2.5.16 | 2.5.16 | et adhuc potentes sumus
                          P Conclusion: the virtues as habits | Tertio concludit quod sunt habitus | 2.5.11 | 2.5.17 | si igitur neque passiones
                      B The difference of virtue: the mean | Secundo differentiam eius | 2.5.1 | 2.6.1 | oportet autem non solum
                        P Statement that it must be said what sort of habit virtue is | Et primo proponit quod intendit | 2.6.1 | 2.6.1
                        P The difference of virtue shown | manifestat propositum | 2.6.2 | 2.6.2 | dicendum igitur quoniam virtus omnis
                          P A common condition of virtue: making its subject good and its work good | Primo manifestat in communi quamdam conditionem virtutis | 2.6.2 | 2.6.2
                          P The proper difference of virtue from that condition | Secundo ex illa conditione virtutis manifestat propriam differentiam eius | 2.6.2 | 2.6.4 | qualiter autem hoc erit
                            P Virtue in the mean from the property of operations | Primo quidem secundum proprietatem operationum | 2.6.4 | 2.6.4
                            P Virtue in the mean from the nature of virtue | Secundo secundum naturam virtutis | 2.6.4 | 2.6.5 | adhuc autem et hoc erit manifestum
                              P Premises: the mean of the thing and the mean relative to us | Primo praemittit quaedam quae sunt necessaria ad propositum ostendendum | 2.6.5 | 2.6.5
                                P The premises stated | Primo proponit ea quae sunt necessaria ad propositum ostendendum | 2.6.5 | 2.6.5
                                P The mean of the thing and the mean relative to us explained | Secundo manifestat quod dixerat | 2.6.5 | 2.6.6 | dico utique
                                  P Explanation by reason | Et primo per rationem | 2.6.6 | 2.6.6
                                  P Explanation by examples | Secundo per exempla | 2.6.6 | 2.6.7 | puta si decem
                                    P Example of the mean of the thing | Et primo de medio rei | 2.6.7 | 2.6.7
                                    P Example of the mean relative to us | exemplificat de medio quoad nos | 2.6.8 | 2.6.8 | quod autem ad nos
                              P Conclusion: virtue as aiming at the mean | Secundo concludit propositum | 2.6.5 | 2.6.10 | si utique omnis scientia
                              P The conclusion explained of moral virtue, in passions and operations | Tertio manifestat conclusionem | 2.6.5 | 2.6.12 | dico autem moralem
                            P Virtue in the mean from the notion of good and evil | Tertio secundum propriam rationem boni vel mali | 2.6.4 | 2.7.1 | adhuc peccare quidem
                    B The definition of virtue concluded | In secunda concludit definitionem | 2.5.1 | 2.7.4 | est ergo virtus habitus
                      P The definition stated | Et primo ponit ipsam definitionem | 2.7.4 | 2.7.4
                      P The definition explained as to the mean | Secundo manifestat eam | 2.7.4 | 2.7.6 | medietas autem duarum
                        P The extremes between which virtue is a mean: two vices | Primo ostendit quorum sit medietas | 2.7.6 | 2.7.6
                        P That with respect to which the mean is taken: passions and operations | Secundo respectu cuius attendatur ista mediatio | 2.7.6 | 2.7.7 | et adhuc
                        P Corollary: virtue as a mean in substance, an extreme in goodness | Tertio concludit quoddam corollarium | 2.7.6 | 2.7.8 | propter quod secundum substantiam
                      P Exclusion of the error that every passion and operation admits a mean | Tertio excludit errorem | 2.7.4 | 2.7.10 | non autem suscipit omnis
                        P Proof by reason: some passions and operations imply evil in their names | Et primo per rationem | 2.7.11 | 2.7.11 | quaedam enim
                        P Proof by examples in vices | manifestat idem per exempla in vitiis | 2.7.12 | 2.7.12 | simile igitur
                        P Proof by likeness in virtues | manifestat idem per simile in virtutibus | 2.7.13 | 2.7.13 | quemadmodum autem temperantiae
                  B The definition of virtue applied to the single virtues | In secunda manifestat definitionem assignatam in singulis virtutibus | 2.5.1 | 2.8.1 | oportet autem non solum universaliter dici
                    P The need to apply the definition to the single virtues | Primo ostendit hoc esse necessarium | 2.8.1 | 2.8.1
                    P The definition applied to single virtues and passions | Secundo prosequitur intentum | 2.8.1 | 2.8.3 | circa timores quidem igitur
                      P The mean in the virtues | Et primo ostendit hoc in virtutibus | 2.8.3 | 2.8.3
                        P Virtues about passions whose objects concern bodily life | Primo ergo facit mentionem de virtutibus quae sunt circa passiones, quarum obiecta pertinent ad corporalem vitam | 2.8.8 | 2.8.9
                          P Courage | Primo loquitur de fortitudine | 2.8.8 | 2.8.9
                          P Temperance | Secundo de temperantia | 2.8.8 | 2.8.10 | circa delectationes autem
                        P Virtues about external goods | Secundo de illis quae pertinent ad exteriora bona | 2.8.8 | 2.8.11 | circa dationem autem pecuniarum
                          P Virtues about the desire of external goods | Et primo de his quae sunt circa concupiscentias exteriorum bonorum | 2.8.11 | 2.8.11
                            P Virtues about riches | Primo igitur introducit de virtutibus quae respiciunt divitias | 2.8.11 | 2.8.11
                              P Liberality, about moderate riches | Primo introducit de liberalitate | 2.8.11 | 2.8.11
                              P Magnificence, about great riches | Secundo de magnificentia | 2.8.11 | 2.8.12 | circa pecunias autem
                            P Virtues about honors | Secundo de his quae respiciunt honores | 2.8.11 | 2.9.1 | circa honorem autem
                              P Magnanimity, about great honors | Et primo ponit virtutem quae respicit magnos honores | 2.9.1 | 2.9.1
                              P The unnamed virtue about moderate honors | Secundo virtutem quae respicit mediocres | 2.9.1 | 2.9.2 | sicut autem dicimus
                          P Gentleness, about external evils that provoke anger | Secundo de virtute quae respicit exteriora mala | 2.8.11 | 2.9.5 | est autem et circa iram
                        P Virtues about external acts | tertio de illis, quae respiciunt exteriores actus | 2.8.8 | 2.9.6 | sunt autem et aliae tres
                          P The distinction of the three virtues about external acts | Et primo ostendit earum distinctionem | 2.9.6 | 2.9.6
                          P The three virtues about external acts exemplified | Secundo exemplificat de ipsis | 2.9.6 | 2.9.8 | circa verum quidem igitur
                            P Truthfulness | Et primo de ea quae est circa verum | 2.9.8 | 2.9.8
                            P Wittiness, about play | exemplificat de virtute quae est circa ludos | 2.9.9 | 2.9.9 | circa delectabile autem
                            P Friendliness, about the rest of life's pleasures | exemplificat de tertia dictarum virtutum | 2.9.10 | 2.9.10 | circa reliquum autem
                      P The mean in the passions | secundo in passionibus | 2.8.3 | 2.9.11 | sunt autem et in passionibus
                        P Shame | Et primo de verecundia | 2.9.11 | 2.9.11
                        P Nemesis | agit de alia passione, quae vocatur Nemesis | 2.9.12 | 2.9.12 | Nemesis autem
                B The opposition of virtue and vice | In secunda determinat de oppositione virtutis ad vitium | 2.5.1 | 2.10.1 | tribus autem dispositionibus
                  P The twofold contrariety: of the vices to each other and to virtue | Primo ostendit in his esse duplicem contrarietatem | 2.10.1 | 2.10.1
                    P Statement of the twofold contrariety | Primo proponit quod intendit | 2.10.1 | 2.10.1
                    P Proof of the twofold contrariety: the mean as greater and less | Secundo probat propositum | 2.10.1 | 2.10.2 | quemadmodum enim aequale
                    P Corollary: each extreme pushes the mean toward the other | Tertio infert quoddam corollarium ex dictis | 2.10.1 | 2.10.5 | propter quod et proiciunt
                  P The greater contrariety of the vices to each other than to virtue | Secundo ostendit quod maior est contrarietas vitiorum ad invicem quam ad virtutem | 2.10.1 | 2.10.6 | sic autem oppositis adinvicem
                    A First argument | Quarum prima est quia | 2.10.6 | 2.10.6
                    A Second argument | Secundam rationem ponit | 2.10.7 | 2.10.7 | adhuc ad medium quidem
                  P One vice as more opposed to virtue than the other | Tertio ostendit quomodo unum vitiorum magis opponitur virtuti quam reliquum | 2.10.1 | 2.10.8 | ad medium autem
                    P Statement that now the defect, now the excess, is more opposed | Primo proponit quod intendit | 2.10.8 | 2.10.8
                    P The reasons why one vice is more opposed | Secundo rationem assignat | 2.10.8 | 2.10.9 | propter duas autem causas
                      A First reason | Quarum una sumitur ex parte ipsius rei | 2.10.9 | 2.10.9
                      A Second reason | Aliam autem rationem assignat ex parte nostra | 2.10.11 | 2.10.11
              B How one may become virtuous | In tertia parte ostendit quomodo aliquis possit fieri virtuosus | 2.1.1 | 2.11.1 | quoniam quidem igitur est virtus moralis
                P The difficulty of becoming virtuous | Primo ostendit quod difficile est hominem fieri virtuosum | 2.11.1 | 2.11.1
                  P What was said resumed | Primo resumit ea quae dicta sunt | 2.11.1 | 2.11.1
                  P Conclusion: hitting the mean as difficult | concludit ex praeostensis, quod difficile est esse studiosum | 2.11.2 | 2.11.2 | ideo et difficile est
                P How virtue may be reached | Secundo ostendit qualiter ad hoc possit perveniri | 2.11.1 | 2.11.3 | propter quod oportet coniectantem medium
                  P How to reach the mean once found | primo docet qualiter aliquis possit ad medium inventum pervenire | 2.11.3 | 2.11.3
                    A First precept | Quorum primum sumitur ex ipsa natura rei | 2.11.3 | 2.11.3
                    A Second precept | Secundum documentum ponit | 2.11.6 | 2.11.6 | tendere autem oportet
                    A Third precept | Tertium modum ponit | 2.11.9 | 2.11.9 | in omni autem maxime
                  P The finding of the mean | Secundo agit de ipsa inventione medii | 2.11.3 | 2.11.11 | difficile autem forsitan
                    P The difficulty of finding the mean | Primo ostendit huius difficultatem | 2.11.11 | 2.11.11
                    P What suffices for determining the mean | secundo ostendit quid sufficiat ad medii determinationem | 2.11.11 | 2.11.12 | sed qui quidem parum
                    P Answer to a tacit question: how far a departure from the mean is blamed | Tertio respondet tacitae quaestioni | 2.11.11 | 2.11.13 | hic autem usquequo
            B The principles of moral acts | In secunda determinat de quibusdam principiis moralium actuum, in tertio libro | 2.1.1 | 3.1.1 | virtute itaque et circa passiones
              B The three principles: the voluntary, choice, and will | In prima determinat de tribus praedictis principiis virtuosorum actuum | 3.1.1 | 3.1.1
                B The voluntary and the involuntary | Primo determinat de voluntario et involuntario | 3.1.1 | 3.1.1
                  P Why the voluntary and the involuntary belong to the present teaching | Primo ostendit quod ad praesentem doctrinam pertinet considerare de voluntario et involuntario | 3.1.1 | 3.1.2
                    A First argument | Quarum prima sumitur ex eo quod est proprium praesenti considerationi | 3.1.2 | 3.1.2
                    A Second argument | Secundam rationem ponit | 3.1.4 | 3.1.4 | utile autem et legislatoribus
                  B Determination of the voluntary and the involuntary | secundo determinat de eis | 3.1.1 | 3.1.5 | videntur autem involuntaria
                    B The involuntary | Et primo de involuntario | 3.1.5 | 3.1.5
                      P Division of the involuntary: by violence and by ignorance | Primo dividit involuntarium | 3.1.5 | 3.1.5
                      B The involuntary by violence | Secundo determinat de uno membro divisionis | 3.1.5 | 3.1.6 | violentum autem est
                        P What the violent is | Primo ostendit quid sit violentum | 3.1.6 | 3.1.6
                          P The violent _simpliciter_ | Primo ostendit quid sit simpliciter violentum | 3.1.6 | 3.1.6
                          P The violent in a certain respect: acts done from fear | Secundo quid sit violentum secundum quid | 3.1.6 | 3.1.7 | quaecumque autem propter timorem
                            P The doubt whether acts done from fear are voluntary | primo movet dubitationem | 3.1.7 | 3.1.7
                            P Solution: acts done from fear as mixed | secundo solvit | 3.1.7 | 3.1.9 | mixtae quidem igitur
                            P The solution made plain from praise and blame | Tertio solutionem manifestat | 3.1.7 | 3.2.1 | in operationibus autem
                              P Praise, blame, and pardon due to acts done from fear | Primo ostendit qualiter huiusmodi operationibus debeatur laus et vituperium, honor vel poena | 3.2.1 | 3.2.1
                                A First degree | Et quantum ad primum dicit | 3.2.2 | 3.2.2
                                A Second degree | Secundum gradum ponit | 3.2.3 | 3.2.3 | in aliquibus autem
                                A Third degree | Tertium gradum ponit | 3.2.4 | 3.2.4 | quaedam autem fortassis
                              P Difficulties about acts done from fear | secundo manifestat difficultatem circa hoc imminentem | 3.2.1 | 3.2.5 | est autem difficile
                                A First difficulty | Quarum prima pertinet ad iudicium rationis | 3.2.5 | 3.2.5
                                A Second difficulty | Secunda difficultas pertinet ad immutabilitatem affectus | 3.2.6 | 3.2.6 | adhuc autem
                          P Summary on what is violent | tertio epilogat | 3.1.6 | 3.2.7 | qualia utique dicendum
                        P Refutation of the opinion that pleasant things and external goods compel | Secundo excludit circa hoc errorem | 3.1.6 | 3.2.9 | si quis autem delectabilia
                          A First argument | Quarum prima talis est | 3.2.10 | 3.2.10
                          A Second argument | Secundam rationem ponit | 3.2.11 | 3.2.11 | et qui quidem
                          A Third argument | Tertiam rationem ponit | 3.2.12 | 3.2.12 | ridiculum autem
                          A Fourth argument | Quartam rationem ponit | 3.2.13 | 3.2.13 | et bonorum quidem se ipsum
                          A Fifth argument | Quintam rationem ponit | 3.2.14 | 3.2.14 | videtur utique violentum
                      B The involuntary by ignorance | Tertio determinat de alio | 3.1.5 | 3.3.1 | quod autem propter ignorantiam
                        P How something is involuntary by ignorance | Primo ostendit quomodo sit aliquid involuntarium per ignorantiam | 3.3.1 | 3.3.1
                          A First difference | Quarum prima attenditur secundum quod aliquid propter ignorantiam fit | 3.3.1 | 3.3.1
                          A Second difference | Secundam differentiam ponit | 3.3.4 | 3.3.4 | alterum autem videtur
                          A Third difference | Tertiam differentiam ponit | 3.3.6 | 3.3.6 | involuntarium autem vult dici
                        P The circumstances whose ignorance causes the involuntary | Secundo manifestat quaedam quae dixerat | 3.3.1 | 3.3.9 | forsitan igitur non malum
                          P What the circumstances are | Primo proponit quae sint istae circumstantiae | 3.3.9 | 3.3.9
                          P How the circumstances may be unknown | secundo qualiter ignorentur | 3.3.9 | 3.3.12 | omnia quidem igitur
                          P How ignorance of the circumstances causes the involuntary | Tertio, qualiter earum ignorantia involuntarium causet | 3.3.9 | 3.3.17 | circa omnia utique haec
                            P Ignorance of any circumstance as making the act involuntary | Et primo dicit quod, cum ignorantia possit esse circa quodlibet praedictorum | 3.3.17 | 3.3.17
                            P The chief circumstances | manifestat quae sunt principalissimae circumstantiae | 3.3.18 | 3.3.18 | principalissima autem
                            P Sorrow required besides such ignorance for the involuntary | ostendit quod ignorantia horum non sufficit ad involuntarium | 3.3.19 | 3.3.19 | secundum talem utique ignorantiam
                    B The voluntary | Secundo de voluntario | 3.1.5 | 3.4.1 | existente autem involuntario
                      P What the voluntary is | Et primo ostendit quid sit voluntarium | 3.4.1 | 3.4.1
                      P Refutation of the opinion that acts from anger or desire are involuntary | Secundo excludit circa hoc quemdam errorem | 3.4.1 | 3.4.2 | forsitan enim non bene dicitur
                        P The opinion stated | Et primo ponit ipsum | 3.4.2 | 3.4.2
                        P Arguments against the opinion | improbat praedictam opinionem quinque rationibus | 3.4.3 | 3.4.3 | primum quidem enim
                          A First argument | Quarum prima talis est | 3.4.3 | 3.4.3
                          A Second argument | Secundam rationem ponit | 3.4.4 | 3.4.4 | deinde utrum nihil
                          A Third argument | Tertiam rationem ponit | 3.4.5 | 3.4.5 | videntur autem involuntaria
                          A Fourth argument | Quartam rationem ponit | 3.4.6 | 3.4.6 | adhuc autem quid differunt
                          A Fifth argument | Quintam rationem ponit | 3.4.7 | 3.4.7 | videntur autem
                B Choice | Secundo determinat de electione | 3.1.1 | 3.5.1 | determinatis autem
                  B Choice itself | Et primo determinat de ipsa electione | 3.5.1 | 3.5.1
                    P Why choice belongs to the present teaching | Primo ostendit quod ad praesentem doctrinam pertinet considerare de electione | 3.5.1 | 3.5.1
                    P What choice is | Secundo inquirit quid sit electio | 3.5.1 | 3.5.3 | electio utique voluntarium
                      P The genus of choice: the voluntary | Et primo inquirit genus eius | 3.5.3 | 3.5.3
                        A First argument | Quarum primam ponit | 3.5.4 | 3.5.4 | voluntario quidem enim
                        A Second argument | Secundam rationem ponit | 3.5.5 | 3.5.5 | et repentina
                      P The differences of choice | Secundo differentias ipsius | 3.5.3 | 3.5.6 | dicentes autem ipsam
                        P Statement that some held choice to be desire, anger, will, or opinion | Primo proponit quod intendit | 3.5.6 | 3.5.6
                        P Proof that choice is none of these | Secundo probat propositum | 3.5.6 | 3.5.7 | non enim commune
                          P Choice as not desire | Et primo ostendit, quod electio non sit concupiscentia | 3.5.7 | 3.5.7
                            A First argument | Quarum prima communis est concupiscentiae et irae | 3.5.7 | 3.5.7
                            A Second argument | Secundam rationem ponit | 3.5.8 | 3.5.8 | et incontinens
                            A Third argument | Tertiam rationem ponit | 3.5.9 | 3.5.9 | et electioni quidem
                            A Fourth argument | Quartam rationem ponit | 3.5.10 | 3.5.10 | et concupiscentia quidem
                          P Choice as not anger | Secundo quod non sit ira | 3.5.7 | 3.5.11 | ira autem
                          P Choice as not will | Tertio, quod non sit voluntas | 3.5.7 | 3.5.12 | sed neque voluntas
                            P Statement that choice is not will, though near it | Et primo proponit quod intendit | 3.5.12 | 3.5.12
                            P Proof that choice is not will | Secundo probat propositum | 3.5.12 | 3.5.13 | electio quidem enim
                              A First argument | Quarum prima talis est | 3.5.13 | 3.5.13
                              A Second argument | Secundam rationem ponit | 3.5.14 | 3.5.14 | et voluntas quidem est
                              A Third argument | Tertiam rationem ponit | 3.5.15 | 3.5.15 | adhuc autem voluntas
                            P The root of the difference: will of the end, choice of what is for the end | Tertio concludit radicem differentiae voluntatis et electionis | 3.5.12 | 3.5.16 | universaliter autem
                          P Choice as not opinion | Quarto quod non sit opinio | 3.5.7 | 3.6.1 | neque iam opinio
                            P Choice as not opinion taken universally | Primo ostendit, quod electio non est idem cuilibet opinioni | 3.6.1 | 3.6.1
                              A First argument | Quarum prima talis est | 3.6.1 | 3.6.1
                              A Second argument | Secundam rationem ponit | 3.6.2 | 3.6.2 | et falso et vero
                            P Choice as not opinion about what we can do | Secundo, quod non est idem specialiter opinioni quae est de operandis a nobis | 3.6.1 | 3.6.3 | sed neque cuidam
                              A First argument | Quarum prima talis est | 3.6.3 | 3.6.3
                              A Second argument | Secundam rationem ponit | 3.6.5 | 3.6.5 | et eligimus quidem
                              A Third argument | Tertiam rationem ponit | 3.6.6 | 3.6.6 | et electio quidem laudatur
                              A Fourth argument | Quartam rationem ponit | 3.6.7 | 3.6.7 | et eligimus quidem
                              A Fifth argument | Quintam rationem ponit | 3.6.8 | 3.6.8 | et videntur
                            P A doubt left unsolved: whether opinion precedes or follows choice | Tertio movet quamdam dubitationem, quam insolutam relinquit | 3.6.1 | 3.6.9 | si autem praesit opinio
                      P The definition of choice | Tertio concludit definitionem eius | 3.5.3 | 3.6.10 | quid igitur vel quale quid
                  B Counsel | Secundo de consilio quod in definitione electionis ponitur | 3.5.1 | 3.7.1 | consiliantur autem utrum de omnibus
                    B Counsel in itself | Et primo de consilio secundum se | 3.7.1 | 3.7.1
                      B The matter of counsel | Primo ostendit de quibus debeat esse consilium | 3.7.1 | 3.7.1
                        P The intention: whether there is counsel about everything | primo dicit de quo est intentio | 3.7.1 | 3.7.1
                          P The question proposed | Primo proponit quaestionem, quam tractare intendit | 3.7.1 | 3.7.1
                          P The question explained: the counselable as what the wise man counsels about | exponit propositam quaestionem | 3.7.2 | 3.7.2 | dicendum autem forsitan
                        P What counsel is about | Secundo exequitur propositum | 3.7.1 | 3.7.3 | de aeternis autem
                          P The matter of counsel from the distinction of causes | Et primo distinguendo res secundum causas | 3.7.3 | 3.7.3
                            P What counsel is not about | primo ostendit de quibus non sit consilium | 3.7.3 | 3.7.3
                              P No counsel about eternal things | Primo dicit quod nullus consiliatur de aeternis | 3.7.3 | 3.7.3
                              P No counsel about things always moved uniformly | dicit quod etiam nullus consiliatur de his quae etsi moveantur, motus tamen eorum semper est uniformis | 3.7.4 | 3.7.4 | sed neque de his
                              P No counsel about things that happen for the most part | dicit quod neque etiam est consilium de his quae in motu consistunt, et ut in pluribus eodem modo fiunt | 3.7.5 | 3.7.5 | neque de his quae alias
                              P No counsel about things from fortune | dicit quod neque consilium etiam est de his quae fiunt a fortuna | 3.7.6 | 3.7.6 | neque de his quae
                              P No counsel about all human things | dicit quod non solum homines non consiliantur de necessariis, et naturalibus, et fortuitis, sed nec etiam de omnibus rebus humanis | 3.7.7 | 3.7.7 | sed neque de humanis
                            P What counsel is about: things in our power | Secundo concludit de quibus sit | 3.7.3 | 3.7.8 | consiliamur autem
                            P That this follows from the premises: nothing else remains | tertio ostendit conclusionem sequi ex praemissis | 3.7.3 | 3.7.9 | haec autem et sunt reliqua
                          P The matter of counsel from the distinction of arts | secundo distinguendo eas secundum artes quascumque | 3.7.3 | 3.7.10 | et quidem circa certas
                            P The arts with counsel and the arts without | Primo ostendit circa quas artes sit consilium, et circa quas non | 3.7.10 | 3.7.10
                            P More and less counsel in different arts | ostendit quod de his non eodem modo est consilium | 3.7.11 | 3.7.11 | non similiter autem
                              P The difference among the operative arts | Et primo ostendit hanc differentiam inter artes operativas adinvicem | 3.7.11 | 3.7.11
                              P The difference between the operative arts and the speculative sciences | ostendit differentiam quantum ad necessitatem consilii inter artes operativas et scientias speculativas | 3.7.12 | 3.7.12 | magis autem
                          P The matter of counsel from the conditions of things | tertio distinguendo eas secundum ipsarum rerum conditiones | 3.7.3 | 3.7.13 | consiliari autem oportet
                            A First condition | Et primo dicit quod oportet consiliari de his quae saepius accidunt | 3.7.13 | 3.7.13
                            A Second condition | dicit quod oportet consiliari de illis in quibus non est determinatum qualiter oporteat agere | 3.7.14 | 3.7.14 | et in quibus
                            A Third condition | dicit quod assumimus nobis alios ad consiliandum in rebus magnis | 3.7.15 | 3.7.15 | consiliatores autem
                      B The mode and order of counsel | Secundo determinat de modo et ordine consiliandi | 3.7.1 | 3.8.1 | consiliamur autem non de finibus
                        P The mode of the inquiry of counsel | Primo ostendit modum consiliativae inquisitionis | 3.8.1 | 3.8.1
                          P The mode of counsel proposed | primo proponit modum consiliandi | 3.8.1 | 3.8.1
                            P What is supposed in counsel: the end | Unde primo ostendit quid supponitur in consilio | 3.8.1 | 3.8.2
                            P What is sought in counsel: what is for the end | Secundo quid in consilio quaeratur | 3.8.1 | 3.8.3 | sed ponentes finem
                          P The mode of counsel explained by likeness to speculative inquiry | secundo manifestat quaedam quae dixerat | 3.8.1 | 3.8.4 | qui enim consiliatur
                        P The effect of counsel | Secundo effectum eius | 3.8.1 | 3.8.5 | et si quidem impossibile
                          P The effect stated: the possible undertaken, the impossible given up | Et primo ostendit propositum | 3.8.5 | 3.8.5
                          P The things sought in counsel | Secundo manifestat quaedam quae dicta sunt | 3.8.5 | 3.8.6 | quaeruntur autem quandoque
                        P The term of counsel | tertio ostendit huius inquisitionis terminum | 3.8.1 | 3.8.7 | videtur autem quemadmodum
                          P The term on the part of the agent | Primo quidem ex parte ipsius operantis | 3.8.7 | 3.8.7
                          P The term on the part of the end | ostendit quod consilium habet terminum vel statum ex parte finis | 3.8.8 | 3.8.8 | operationes autem
                          P The term on the part of singular instruments | ostendit quod est status in inquisitione consilii ex parte singularium instrumentorum | 3.8.9 | 3.8.9 | neque utique singularia
                    B Counsel compared with choice | Secundo per comparationem ad electionem | 3.7.1 | 3.9.1 | consiliabile autem
                      P The comparison of counsel with choice | Primo comparat consilium ad electionem | 3.9.1 | 3.9.1
                        P Statement: the same thing counseled and chosen, counsel going before | primo proponit quod intendit | 3.9.1 | 3.9.1
                        P Proof that counsel goes before choice | Secundo probat propositum | 3.9.1 | 3.9.2 | quod enim consilio
                          P Proof by reason from what was said of counsel | Et primo quidem per rationem sumptam ex his quae supra dicta sunt de consilio | 3.9.2 | 3.9.2
                          P Proof by example | probat quod dixerat, per exemplum | 3.9.3 | 3.9.3 | manifestum autem hoc
                      P What choice is: deliberate desire of things in our power | Secundo ex hoc concludit quid sit electio | 3.9.1 | 3.9.4 | existente autem eligibili
                B Will | Tertio determinat de voluntate | 3.1.1 | 3.10.1 | voluntas autem quoniam quidem finis
                  P What is plain about will: that it is of the end | Primo proponit quod manifestum est de voluntate | 3.10.1 | 3.10.1
                  P The doubt whether will is of the good or of the apparent good | Secundo inducit quamdam dubitationem | 3.10.1 | 3.10.2 | videtur autem his quidem
                    P The contrary opinions on will | Primo enim proponit contrarias opiniones circa voluntatem | 3.10.2 | 3.10.2
                    P Refutation of the opinion that will is of the good per se | improbat primam positionem | 3.10.3 | 3.10.3 | contingit autem
                    P Refutation of the opinion that will is of the apparent good | improbat secundam positionem | 3.10.4 | 3.10.4 | rursus autem
                  P Solution to the doubt about the object of will | Tertio solvit | 3.10.1 | 3.10.5 | si autem utique
                    P Solution by a distinction: the good _simpliciter_ and the apparent good | Et primo ponit solutionem secundum quamdam distinctionem | 3.10.5 | 3.10.5
                    P To whom each member of the distinction belongs | ostendit cui conveniat utrumque membrum distinctionis praemissae | 3.10.6 | 3.10.6 | studioso quidem
                    P The distinction made plain | manifestat quod dixerat | 3.10.7 | 3.10.7 | studiosus enim
                      P As to the virtuous: the virtuous man as rule and measure | Et primo quantum ad virtuosos | 3.10.7 | 3.10.7
                      P As to the wicked: deceived by pleasure | manifestat quod dixerat quantum ad pravos | 3.10.8 | 3.10.8 | multis autem
              B The principles applied to virtues and vices | In secunda parte comparat huiusmodi principia ad actus virtutum | 3.1.1 | 3.11.1 | existente utique voluntabili
                B Virtue and vice as in our power | Primo determinat veritatem | 3.11.1 | 3.11.1
                  P Virtue as in our power | Primo secundum ea quae dicta sunt ostendit virtutem esse in nobis | 3.11.1 | 3.11.1
                  P Vice as in our power | Secundo ostendit idem de malitia | 3.11.1 | 3.11.2 | similiter autem
                  P The reason of the consequence: habits in our power because operations are | Tertio ostendit consequentiae rationem | 3.11.1 | 3.11.4 | si autem in nobis
                B Refutation of the error that no one is willingly evil | Secundo excludit errorem | 3.11.1 | 3.11.5 | dicere autem quod nullus volens
                  B The error itself excluded | Et primo excludit ipsum errorem | 3.11.5 | 3.11.5
                    P The exclusion of the error proposed | primo proponit erroris exclusionem | 3.11.5 | 3.11.5
                    P A doubt raised on the exclusion | Secundo movet super hoc dubitationem | 3.11.5 | 3.11.6 | vel in nunc dictis
                    P The truth determined: good and bad operations as in our power | Tertio determinat veritatem | 3.11.5 | 3.11.7 | si autem haec videntur
                      P Proof by reason | Et primo per rationem | 3.11.7 | 3.11.7
                      P Proof by signs: rewards and punishments | Secundo per signa | 3.11.7 | 3.11.8 | his autem videntur
                        P Signs in what is plainly voluntary | Et primo in his quae manifeste sunt voluntaria | 3.11.8 | 3.11.8
                        P Signs in what seems partly involuntary: punishment of ignorance | Secundo in his quae videntur aliquid de involuntario habere | 3.11.8 | 3.11.10 | etenim in ipso ignorare
                  B The roots of the error excluded | Secundo radices eius | 3.11.5 | 3.12.1 | sed forsitan talis
                    B The root on the part of inner disposition | Et primo quidem quantum ad interiorem dispositionem ex qua posset aliquis (se) inclinari ad malum praeter suam voluntatem | 3.12.1 | 3.12.1
                      P The ground of the error: men as by nature negligent | Primo proponit id cui posset aliquis inniti ad sustinendum errorem praedictum | 3.12.1 | 3.12.1
                      P Refutation of the ground: evil habits as voluntary | Secundo hoc improbat | 3.12.1 | 3.12.2 | sed eius quod est tales fieri
                        P Habits of the soul as voluntary | primo enim ostendit quod habitus animae secundum quos aliquis est negligens vel iniustus, sunt voluntarii | 3.12.3 | 3.12.3
                          P Habits of the soul as voluntary in their generation | Primo ostendit quod habitus animae sunt voluntarii quantum ad eorum generationem | 3.12.3 | 3.12.3
                            P Statement that men are the cause of their own evil habits | Primo proponit quod intendit | 3.12.3 | 3.12.3
                            P Proof that evil habits are voluntary in their generation | Secundo probat propositum | 3.12.3 | 3.12.5 | quae enim circa singula
                              P Proof by likeness in other things | Et primo per similitudinem in aliis | 3.12.5 | 3.12.5
                              P Proof from the order of act to habit | ostendit idem ratione sumpta ex ordine actus ad habitum | 3.12.6 | 3.12.6 | adhuc autem irrationabile
                          P Habits of the soul as no longer subject to will once generated | Secundo ostendit quod non sunt voluntarii postquam iam eorum generatio est completa | 3.12.3 | 3.12.7
                        P Blameworthy bodily defects as voluntary | secundo ostendit quod etiam defectus corporales qui sunt increpabiles sunt voluntariae | 3.12.3 | 3.12.8 | non solum autem animae malitiae
                    B The root on the part of the power of knowing | Secundo quantum ad vim apprehensivam per quam aliquid iudicatur bonum vel malum | 3.12.1 | 3.13.1 | Si autem quis dicat
                      P The root stated: the end appears to each as he is | Primo proponit dictam radicem | 3.13.1 | 3.13.1
                      P The root excluded | Secundo excludit eam | 3.13.1 | 3.13.3 | siquidem igitur
                        P The argument removing the root: each the cause of his habit, and so of how the end appears | Primo ponit rationem removentem quod dictum est | 3.13.3 | 3.13.3
                        P The adversary's reply: no one the cause of his own evil-doing | Secundo in contrarium subdit solutionem interimentem | 3.13.3 | 3.13.7 | si autem nullus sibi causa
                        P Refutation of the adversary's reply | tertio improbat eam | 3.13.3 | 3.13.10 | si utique haec sunt vera
                P Summary of what has been said of the virtues, and what remains | Tertio epilogat quae dicta sunt de virtutibus | 3.11.1 | 3.13.12 | communiter quidem igitur
                  P What has been said of the virtues in common | Et primo ostendit quid iam dictum sit de virtutibus | 3.13.12 | 3.13.12
                  P What remains to be said: the single virtues | Secundo quid restat dicendum | 3.13.12 | 3.13.13
          B The moral virtues in particular | hic incipit determinare de singulis in speciali | 3.14.1 | 3.14.1 | Quoniam quidem igitur medietas | 2.1.1 names this part only by its cue ("Et hoc, ibi: quoniam quidem igitur medietas est"); the words announcing it are missing there, so la is taken from 3.14.1. Its later parts lie in Books IV and V
            B The virtues about the interior passions | Et primo determinat de virtutibus quae sunt circa passiones interiores | 3.14.1 | 3.14.1 | | the second part, justice, about external operations, begins in Book V ("de iustitia autem et iniustitia")
              B The virtues about the principal passions, which regard man's life itself | in prima determinat de virtutibus moralibus, quae sunt circa principales passiones, respicientes ipsam hominis vitam | 3.14.1 | 3.14.1 | | the second part, the virtues about secondary passions regarding external goods, begins in Book IV ("dicamus autem deinceps")
                B Courage | Primo determinat de fortitudine quae est circa passiones respicientes corruptiva vitae humanae | 3.14.1 | 3.14.1
                  B The matter of courage | Primo investigat materiam fortitudinis | 3.14.1 | 3.14.1
                    P The passions courage is about: fear and daring | Primo resumit quod manifestum est ex praemissis de materia fortitudinis | 3.14.1 | 3.14.2
                    P The objects of fear and daring as courage is about them | Secundo inquirit obiecta illarum passionum | 3.14.1 | 3.14.3 | timemus autem
                      P The objects of fear: evils | Primo ostendit quae sint obiecta timoris | 3.14.3 | 3.14.4
                      P Courage about fear of death | Secundo ostendit circa quod genus horum sit fortitudo | 3.14.3 | 3.14.5 | non enim circa omnia
                        P The evils whose fear courage is not about | Et primo ostendit circa quae non sit | 3.14.5 | 3.14.5
                          P Statement that courage is not about the fear of all evils | Primo proponit quod intendit | 3.14.5 | 3.14.5
                          P Proof that courage is not about the fear of all evils | probat propositum | 3.14.6 | 3.14.6 | quaedam enim
                            P Courage as not about fear of disgrace | Et primo, quod fortitudo non sit circa timorem infamiae | 3.14.6 | 3.14.6
                            P Courage as not about fear of poverty | ostendit quod fortitudo non est circa timorem paupertatis | 3.14.7 | 3.14.7 | inopiam autem
                            P Courage as not about fear of any personal evils whatever | ostendit quod fortitudo non est circa quoscumque timores malorum personalium | 3.14.8 | 3.14.8 | neque utique si quis
                        P The evils whose fear courage is about: death, the most terrible | Secundo concludit circa quid sit | 3.14.5 | 3.14.9 | circa qualia utique terribilium
                      P Courage about fear of death in war | Tertio ostendit in speciali circa cuius mortis timorem sit fortitudo | 3.14.3 | 3.14.10 | videbitur autem utique
                        P The kind of death courage is about | Primo ostendit circa quod genus mortis sit fortitudo | 3.14.10 | 3.14.10
                          P Statement: courage about death in battle for the best things | Primo proponit quod intendit | 3.14.10 | 3.14.10
                          P Proof that courage is about death in battle | Secundo probat propositum | 3.14.10 | 3.14.11 | in maximo enim
                            P Proof from the greatness and nobility of the danger | Primo quidem quia mors quae est in bello, est in maximo periculo | 3.14.11 | 3.14.11
                            P Proof from the honors paid to those who die so | probat idem ex hoc quod morientibus tali morte | 3.14.12 | 3.14.12 | concordes autem
                        P The order of courage toward all kinds of death | Secundo ostendit quo ordine se habeat etiam circa omnia genera mortis | 3.14.10 | 3.14.13 | principaliter autem
                          P The order of courage in fearing death | Et primo quomodo se habeat in timendo mortem | 3.14.13 | 3.14.13
                            P Death in battle as the principal matter of courage | Primo ostendit circa quam mortem principaliter sit fortitudo | 3.14.13 | 3.14.13
                            P The brave man as fearless also in other deaths | ostendit quomodo se habeat impavide fortis circa alias mortes | 3.14.14 | 3.14.14 | sed adhuc (et) in mari | Aquinas announces only "Primo"; this second part opens with "Deinde cum dicit"
                          P The order of courage in daring | Secundo quomodo se habeat in audacia, quae fit circa huiusmodi pericula | 3.14.13 | 3.14.15 | similiter autem (et) viriliter agunt
                  B The act of courage | Secundo determinat modum operationis ipsius | 3.14.1 | 3.15.1 | terribile autem non in omnibus quidem
                    B The act of courage distinguished from the acts of the opposed vices | Et primo distinguit actum eius ab actibus vitiorum oppositorum | 3.15.1 | 3.15.1
                      P How acts can differ about the matter of courage | Primo determinat quomodo actus diversificari possunt circa materiam supra inquisitam | 3.15.1 | 3.15.1
                        P The reason for the difference: the terrible not the same for all | Primo assignat rationem diversificandi actus circa praedictam materiam | 3.15.1 | 3.15.1
                        P How the acts differ | Secundo ostendit quomodo diversificantur | 3.15.1 | 3.15.3 | fortis autem instupescibilis
                      P The proper act of courage compared with the acts of the opposed vices | Secundo ostendit quis sit proprius actus fortitudinis per comparationem ad actus oppositorum vitiorum | 3.15.1 | 3.15.5 | qui quidem igitur quae oportet
                        P The acts of the virtue and of the vices | Primo ponit actum virtutis et vitiorum | 3.15.5 | 3.15.5
                          P The acts as to fear and daring | Primo determinat actum virtutis et vitiorum quantum ad timorem et audaciam | 3.15.5 | 3.15.5
                            P The act of the brave man | Primo determinat actum virtuosi | 3.15.5 | 3.15.6
                              P Statement: the brave man as fearing and enduring as he ought | Primo proponit quod intendit | 3.15.5 | 3.15.6
                              P For whose sake the brave man acts: the good of courage | secundo manifestat quiddam quod dixerat | 3.15.5 | 3.15.7 | finis autem omnis
                            P The acts of the vicious | Secundo actus vitiosorum | 3.15.5 | 3.15.9 | superabundantium autem
                              P The fearless man, deficient in fearing | Et primo eius qui deficit in timendo | 3.15.9 | 3.15.9
                              P The rash man, excessive in daring | Secundo eius qui superabundat in audendo | 3.15.9 | 3.15.10 | qui autem in audendo
                              P The coward, excessive in fearing | Tertio eius qui abundat in timendo | 3.15.9 | 3.15.11 | qui autem in timendo
                          P The acts as to hope and despair | Secundo quantum ad spem et desperationem | 3.15.5 | 3.15.12 | desperans utique quis
                          P Summary on the acts of courage and its vices | Tertio epilogat | 3.15.5 | 3.15.13 | circa haec quidem igitur
                        P Courage compared with what seems like it | Secundo comparat virtutem ad quaedam quae ei similia videntur | 3.15.5 | 3.15.14 | et audaces quidem praevolantes
                          P The difference between the brave man and the rash | Et primo ostendit differentiam fortis ad audacem | 3.15.14 | 3.15.14
                          P The difference between the brave man and one who dies to escape troubles | secundo ad eum qui mortem sustinet propter vitandas aliquas molestias | 3.15.14 | 3.15.15 | quemadmodum igitur dictum est
                    B Five kinds of courage falling short of true courage | Secundo determinat de quibusdam quae habent actum similem fortitudini | 3.15.1 | 3.16.1 | dicuntur autem et aliae
                      P Political courage | In prima parte determinat de fortitudine politica sive civili | 3.16.3 | 3.16.3 | | Aquinas counts "tres gradus" of political courage but divides the first, so all three are made parts
                        P Political courage from honor | Quorum primus est eorum, qui sustinent pericula propter honorem | 3.16.3 | 3.16.4
                          P This degree stated: the kind most like true courage | Primo proponit hunc gradum fortitudinis | 3.16.4 | 3.16.4
                          P Examples from Homer | inducit exempla ex Homero | 3.16.5 | 3.16.5 | tales autem
                          P Why political courage is most like true courage | manifestat quod dixerat, scilicet quod ista fortitudo maxime assimilatur verae | 3.16.6 | 3.16.6 | assimilatur autem
                        P Political courage from fear of punishment | secundus eorum, qui sustinent propter timorem poenarum | 3.16.3 | 3.16.7 | ponet autem utique
                        P Political courage from present compulsion | tertius eorum qui aggrediuntur et sustinent periculosa propter praesentem coactionem | 3.16.3 | 3.16.8 | et qui praecipiunt
                      P Military courage, from experience | In secunda de fortitudine militari | 3.16.3 | 3.16.9 | videtur autem et experientia
                        P Soldiers as made fit by experience to act bravely | Primo enim ostendit milites (per experientiam aptos esse) ad fortiter agendum | 3.16.9 | 3.16.9
                        P Military courage compared with political courage | secundo comparat militarem fortitudinem ad politicam | 3.16.9 | 3.16.12 | milites autem timidi sunt
                      P Courage from anger | In tertia parte de fortitudine quae est per iram | 3.16.3 | 3.17.1 | et furorem autem super fortitudinem
                        P How anger inclines to the act of courage | Primo enim ostendit quomodo furor inclinet ad actum fortitudinis | 3.17.1 | 3.17.1
                        P The difference between courage from anger and true courage | Secundo ostendit differentiam ad veram fortitudinem | 3.17.1 | 3.17.3 | fortes quidem igitur
                          P What belongs to true courage | Primo ostendit quid conveniat verae fortitudini | 3.17.3 | 3.17.3
                          P What belongs to the anger of beasts | Secundo quid conveniat furori bestiarum | 3.17.3 | 3.17.4 | ferae autem propter tristitiam
                          P What belongs to human anger | Tertio quid conveniat furori humano | 3.17.3 | 3.17.6 | et homines utique irati
                      P Courage from hope | in quarta parte de fortitudine quae est per spem | 3.16.3 | 3.17.7 | neque utique bonae spei
                        P Courage from hope stated | Primo ponit hunc modum fortitudinis | 3.17.7 | 3.17.7
                        P Courage from hope compared with true courage | Secundo comparat hunc modum ad veram fortitudinem | 3.17.7 | 3.17.8 | consimiles autem
                        P Corollary: greater courage in sudden dangers | Tertio infert quoddam corollarium ex dictis | 3.17.7 | 3.17.9 | propter quod fortioris
                      P Courage from ignorance | In quinta de fortitudine quae est per ignorantiam | 3.16.3 | 3.17.10 | fortes autem videntur et ignorantes
                  B Properties of courage as to pleasure and sorrow | Tertio determinat quasdam virtutis proprietates | 3.14.1 | 3.18.1 | circa audacias autem et timores
                    P The properties of courage | Primo ponit fortitudinis proprietates | 3.18.1 | 3.18.1
                      P Courage as more about fear than about daring | Primo ostendit quomodo se habet fortitudo ad timorem et audaciam | 3.18.1 | 3.18.1
                      P Courage and sorrow: the brave man as enduring painful things | Secundo quomodo fortitudo se habeat ad tristitiam | 3.18.1 | 3.18.2 | in sustinendo utique
                      P Courage and pleasure | Tertio quomodo se habeat ad delectationem | 3.18.1 | 3.18.4 | sed adhuc videbitur utique
                        P The pleasure of courage, dimmed by the sorrows around it | Primo ostendit propositum | 3.18.4 | 3.18.4
                        P Exclusion of the Stoics' error that the virtuous man has no sorrow | Secundo excludit errorem | 3.18.4 | 3.18.6 | et quanto utique
                          P The greatest sorrow as threatening the brave man | primo ostendit quod forti imminet maxima tristitia | 3.18.6 | 3.18.6
                          P Courage as not lessened but increased by that sorrow | Secundo, quod per hoc non minuitur eius fortitudo, sed augetur | 3.18.6 | 3.18.9 | sed nihil minus
                        P Corollary: not every virtue's operation pleasant, except as it attains the end | Tertio infert quoddam corollarium ex dictis | 3.18.4 | 3.18.10 | non utique in omnibus
                    P These properties excluded from military courage | Secundo excludit eas a militari fortitudine | 3.18.1 | 3.18.11 | milites autem nihil forsitan
                B Temperance | secundo determinat de temperantia quae est circa passiones respicientes ea quibus humana vita conservatur | 3.14.1 | 3.19.1 | post haec de temperantia
                  P The intention: temperance after courage | Primo dicit de quo est intentio | 3.19.1 | 3.19.1
                  B The treatment of temperance | Secundo exequitur propositum | 3.19.1 | 3.19.4 | quoniam quidem igitur
                    B The matter of temperance | Et primo inquirit quae sit materia temperantiae | 3.19.4 | 3.19.4
                      P The matter of temperance in general: pleasures | Primo proponit in generali materiam temperantiae | 3.19.4 | 3.19.4
                      P The special matter of temperance | Secundo inquirit materiam specialem | 3.19.4 | 3.19.5 | circa quales igitur
                        P The intention: about which pleasures temperance is | Primo dicit de quo est intentio | 3.19.5 | 3.19.5
                        P Pleasures distinguished: of the soul and of the body | Secundo distinguit delectationes | 3.19.5 | 3.19.6 | determinentur autem
                        P The pleasures temperance is about | tertio ostendit circa quales delectationes sit temperantia | 3.19.5 | 3.19.7 | qui autem circa tales
                          P Temperance as not about pleasures of the soul | ostendit quod circa animales delectationes non est temperantia | 3.19.7 | 3.19.7 | | not announced as a part; opens with "Deinde cum dicit". Made a part so that its three kinds and the next part's division stand apart
                            A First kind | Quaedam enim sunt animaliter delectabilia, quae habent quamdam speciem honestatis | 3.19.7 | 3.19.7
                            A Second kind | ponit quasdam alias delectationes animales | 3.19.8 | 3.19.8 | similiter autem
                            A Third kind | ponit tertium genus animalium delectationum | 3.19.9 | 3.19.9 | neque contristatos in pecuniis
                          P Temperance as about some bodily pleasures only | ostendit quod temperantia non sit circa omnes delectationes corporales, sed circa aliquas | 3.19.10 | 3.19.10 | non omnes autem | not announced as a part; opens with "Deinde cum dicit"
                            P Temperance as not about pleasures of the three senses that sense through an outside medium | Et primo ostendit quod temperantia non sit circa delectationes trium sensuum qui per exterius medium sentiunt | 3.19.10 | 3.19.10
                              P Proof for each of the three senses | Primo ostendit quod temperantia non sit circa delectationes trium sensuum praedictorum | 3.19.10 | 3.19.10
                                P The pleasures of sight | Primo manifestat quod temperantia non sit circa delectationes visus | 3.19.10 | 3.19.11
                                P The pleasures of hearing | ostendit quod temperantia non est circa delectationes proprias auditus | 3.19.13 | 3.19.13 | similiter autem
                                P The pleasures of smell | ostendit quod temperantia non sit circa delectationes olfactus | 3.19.14 | 3.19.14 | neque eos
                              P The pleasures of these senses as not belonging per se to other animals | Secundo ostendit quod huiusmodi delectationes non conveniunt animalibus brutis | 3.19.10 | 3.19.16 | non est autem neque in aliis
                              P Conclusion: temperance about the pleasures shared with other animals | Tertio infert quamdam conclusionem ex dictis | 3.19.10 | 3.19.18 | circa tales igitur
                            P Temperance about the pleasures of taste and touch | Secundo ostendit quomodo sit circa delectationes duorum sensuum, qui sentiunt per medium coniunctum | 3.19.10 | 3.20.1 | videntur utique et gustu
                              P Temperance as directly about touch, not taste | Primo ostendit quod directe temperantia non est circa delectationes gustus, sed circa delectationes tactus | 3.20.1 | 3.20.1
                              P An example: the glutton who prayed for a crane's throat | Secundo manifestat quod dixerat per exemplum | 3.20.1 | 3.20.3 | propter quod et oravit
                              P Conclusion: intemperance about the most common sense | Tertio infert conclusionem ex dictis | 3.20.1 | 3.20.4 | communissimus autem
                    B The act of temperance and of the opposed vices | Secundo determinat actum ipsius et oppositorum vitiorum | 3.19.4 | 3.20.6 | concupiscentiarum autem
                      B The acts of intemperance, insensibility, and temperance | Primo ostendit propositum | 3.20.6 | 3.20.6
                        P Intemperance | Primo determinat de intemperantia, ostendens qualiter operetur circa praeinquisitam materiam | 3.20.6 | 3.20.6
                          P Intemperance about pleasures | Primo ostendit quomodo intemperantia se habeat circa delectationes | 3.20.6 | 3.20.6
                            P Division of desires into common and proper | Primo ergo ponit quamdam divisionem concupiscentiarum | 3.20.6 | 3.20.7
                            P The division of desires explained | Secundo manifestat eam | 3.20.6 | 3.20.8 | puta quae cibi
                              P The common desires | Et primo manifestat quae sunt concupiscentiae communes | 3.20.8 | 3.20.8
                              P The proper desires | ostendit quae sint propriae delectationes | 3.20.9 | 3.20.9 | talem autem
                            P Intemperance about both kinds of desire | tertio ostendit qualiter intemperantia sit circa utrasque concupiscentias | 3.20.6 | 3.20.10 | in naturalibus quidem igitur
                              P Intemperance about natural desires | ostendit qualiter sit intemperantia circa concupiscentias praedictas | 3.20.10 | 3.20.10
                              P Intemperance about proper desires | ostendit qualiter se habeat intemperantia circa proprias concupiscentias sive delectationes | 3.20.12 | 3.20.12 | circa proprias autem delectationes
                          P Intemperance about sorrows | secundo quomodo se habeat circa tristitias | 3.20.6 | 3.21.1 | circa tristitias autem
                            P How the brave, the temperate, and the intemperate differ about sorrow | Primo ostendit quomodo diversimode se habeat circa tristitiam fortis, temperatus et intemperatus | 3.21.1 | 3.21.1
                            P The intemperate man as saddened by pleasure | Secundo manifestat quod dixerat | 3.21.1 | 3.21.3 | intemperatus quidem igitur
                        P Insensibility | Secundo determinat de insensibilitate | 3.20.6 | 3.21.5 | deficientes autem
                        P Temperance | Tertio de temperantia | 3.20.6 | 3.21.7 | temperatus autem medie
                          P What the temperate man abstains from | Primo ostendit a quibus temperatus abstineat | 3.21.7 | 3.21.7
                          P What the temperate man uses, and how | Secundo quibus et qualiter utatur | 3.21.7 | 3.21.8 | quaecumque autem ad sanitatem
                      B Intemperance compared with other vices | Secundo comparat vitia intemperantiae ad quaedam alia vitia | 3.20.6 | 3.22.1 | voluntario autem magis assimilatur
                        P Intemperance compared with cowardice | Primo comparat intemperantiam ad vitium timiditatis | 3.22.1 | 3.22.1
                          P Intemperance as more voluntary than cowardice | Primo ostendit quod intemperantia plus habeat de voluntario quam timiditas | 3.22.1 | 3.22.1
                            P Proof that intemperance is more voluntary than cowardice | Et hoc probat duabus rationibus | 3.22.1 | 3.22.1
                              A First argument | Quarum prima sumitur ex eo quod proprie consequitur ad voluntarium et involuntarium | 3.22.2 | 3.22.2
                              A Second argument | Secundam rationem ponit | 3.22.3 | 3.22.3 | et tristitia quidem
                            P Corollary: intemperance as more reproachable | Secundo infert quoddam corollarium ex dictis | 3.22.1 | 3.22.4 | propter quod exprobrabilius
                          P The voluntary found in a different order in each vice | Secundo ostendit quod alio ordine invenitur voluntarium in utroque vitio | 3.22.1 | 3.22.6 | videbitur autem utique
                            P The order of the voluntary in cowardice | Et primo ostendit quo ordine inveniatur in timiditate | 3.22.6 | 3.22.6
                            P The order of the voluntary in intemperance | Secundo quo ordine inveniatur in intemperantia | 3.22.6 | 3.22.7 | intemperato autem
                        P Intemperance compared with the faults of children | Secundo ad vitia puerorum | 3.22.1 | 3.22.9 | nomen autem intemperantiae
                          P Agreement in name | Et primo ponit convenientiam quantum ad nomen | 3.22.9 | 3.22.9
                          P The reason for the agreement in name | Secundo rationem convenientiae assignat | 3.22.9 | 3.22.10 | non male autem videtur
                            P Likeness in the need of restraint | Et primo quantum ad necessitatem castigationis, sive refrenationis | 3.22.10 | 3.22.10
                            P Likeness in the manner of restraint | Secundo quantum ad modum castigandi vel refrenandi | 3.22.10 | 3.22.13 | propter quod oportet
"""


def build():
    paras = json.load(open(HERE / 'in/EN.json', encoding='utf-8'))
    lect = {p['k']: p['lectio'] for p in paras}
    out, stack, count = [], [], {}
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
        parent = stack[-1] if stack else 'W'
        if parent == 'W':
            n = count.get('W', -1) + 1
            count['W'] = n
            nid = f'{TAG}{n}'
        elif flag == 'A':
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
    (HERE / 'out/EN-1.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(len(out), 'nodes')


if __name__ == '__main__':
    build()
