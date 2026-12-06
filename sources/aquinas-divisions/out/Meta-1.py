"""Build out/Meta-1.json (Aquinas on the Metaphysics, prooemium and Books I-III) from the outline below.

python3 -I out/Meta-1.py   (from sources/aquinas-divisions)

Outline: one node a line, indented two spaces a level (indent gives the parent); fields split by " | ":
  KIND said | first | ibi | la | en [| unsure]
KIND: B broad part, P part, A listed member. ibi "-" = null. Ids are built from the indent:
top level M1:0, M1:1 ...; children .1, .2 ...; listed members .a1, .a2 ...; lectio is read from `first`.
"""
import json
import re
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
TAG = 'M1:'

OUTLINE = r"""
B pr.None | pr.None | - | Sic igitur patet quid sit subiectum huius scientiae | Prooemium
B 1.1.1 | 1.1.1 | - | Huic autem scientiae Aristoteles prooemium praemittit, in quo duo tradit | Preface: what wisdom is about, and what kind of science it is
  B 1.1.1 | 1.1.1 | - | Primo quidem ostendit circa quid haec scientia versetur | What wisdom is about
    B 1.1.1 | 1.1.1 | - | Primo ostendit, quod huius scientiae, quae sapientia dicitur, est considerare causas | Wisdom as considering causes
      P 1.1.1 | 1.1.1 | - | Circa primum praemittit quaedam ex quibus ad propositum arguit | Premises of the argument that wisdom considers causes
        P 1.1.1 | 1.1.1 | - | Primo ostendit in communi scientiae dignitatem | Dignity of knowledge in general
          P 1.1.1 | 1.1.1 | - | Primo proponit intentum | The natural desire of all men to know
            A 1.1.2 | 1.1.2 | - | Cuius ratio potest esse triplex | First reason | Aquinas's own reasons for Aristotle's proposition, not Aristotle's
            A 1.1.3 | 1.1.3 | - | Secundo, quia quaelibet res naturalem inclinationem habet ad suam propriam operationem | Second reason
            A 1.1.4 | 1.1.4 | - | Tertio, quia unicuique rei desiderabile est, ut suo principio coniungatur | Third reason
          P 1.1.1 | 1.1.5 | signum autem | Secundo probat, ibi, signum autem | Sign of the natural desire to know: the love of the senses, chiefly of sight
        P 1.1.1 | 1.1.9 | animalia quidem igitur | Secundo, ostendit cognitionis ordinem | The order of knowing
          P 1.1.9 | 1.1.9 | - | Et primo quantum ad bruta animalia | The order of knowing in brute animals
            P 1.1.9 | 1.1.9 | - | Circa vero bruta animalia tangit primo quidem id in quo omnia animalia communicant | What all animals share in knowing: sense
            P 1.1.9 | 1.1.10 | ex sensibus | Secundo id in quo animalia differunt, et seinvicem excedunt | How animals differ and excel one another in knowing: memory and hearing
          P 1.1.9 | 1.1.14 | alia quidem | Secundo quantum ad homines | The grades of human knowing
            P 1.1.14 | 1.1.14 | - | Primo namque ostendit in quo cognitio humana excedit praedictorum cognitionem | How human knowing exceeds that of the other animals: art and reasoning
            P 1.1.14 | 1.1.17 | fit autem ex memoria | Secundo ostendit quomodo humana cognitio per diversos gradus distribuatur | The diverse grades within human knowing
              P 1.1.17 | 1.1.17 | - | Primo comparat experimentum ad artem quidem | Experience compared with art
                P 1.1.17 | 1.1.17 | - | Primo ostendit generationem artis et experimenti | The generation of art and of experience
                  P 1.1.17 | 1.1.17 | - | Primo proponit utriusque praedictorum generationem | The generation of art and of experience stated
                    P 1.1.17 | 1.1.17 | - | Primo ponit generationem experimenti | The generation of experience from memory
                    P 1.1.17 | 1.1.18 | hominibus autem | Secundo artis generationem | The generation of art from experience
                  P 1.1.17 | 1.1.19 | acceptionem quidem enim | Secundo manifestat per exemplum | The generation of art and of experience shown by example
                P 1.1.17 | 1.1.20 | ad agere quidem igitur | Secundo praeeminentiam unius ad alterum | Pre-eminence of art and of experience compared
                  P 1.1.20 | 1.1.20 | - | Primo comparat quantum ad actionem | Art and experience compared as to action
                  P 1.1.20 | 1.1.23 | sed tamen scire | Secundo quantum ad cognitionem | Art and experience compared as to knowing
                    P 1.1.23 | 1.1.23 | - | Primo ponit praeeminentiam artis ad experimentum | Pre-eminence of art over experience in knowing
                    P 1.1.23 | 1.1.24 | hoc autem est quia hi quidem | Secundo probat | Proof of the pre-eminence of art in knowing
                      A 1.1.24 | 1.1.24 | - | Prima probatio talis est | First argument
                      A 1.1.29 | 1.1.29 | et omnino | ponit secundam rationem | Second argument
                      A 1.1.30 | 1.1.30 | amplius autem | ponit tertiam rationem | Third argument
              P 1.1.17 | 1.1.31 | primum igitur conveniens | Secundo comparat artem speculativam ad activam | Speculative art compared with practical art
                P 1.1.31 | 1.1.31 | - | Primo ostendit, quod ars speculativa magis est sapientia quam activa | Speculative art as more wisdom than practical art
                P 1.1.31 | 1.1.34 | in moralibus | Secundo respondet cuidam obiectioni | Reply to an objection from the names art, science, and wisdom
      P 1.1.1 | 1.1.35 | cuius autem gratia nunc | Secundo ex praedictis rationem sumit | Argument from the premises: wisdom as about first causes and principles
    B 1.1.1 | 1.2.1 | quoniam autem scientiam hanc | Secundo quales vel quas causas considerat | Which causes wisdom considers
      P 1.2.1 | 1.2.1 | - | Primo colligit definitionem sapientiae ex his quae homines de homine sapiente et sapientia opinantur | Description of wisdom gathered from men's opinions about the wise man
        A 1.2.1 | 1.2.1 | primum itaque | Primam, ibi, primum itaque | First opinion
        A 1.2.2 | 1.2.2 | postea difficilia | secundam ponit | Second opinion
        A 1.2.3 | 1.2.3 | adhuc certiorem | tertiam ponit | Third opinion
        A 1.2.4 | 1.2.4 | et magis | quartam ponit | Fourth opinion
        A 1.2.5 | 1.2.5 | sed et hanc | quintam ponit | Fifth opinion
        A 1.2.6 | 1.2.6 | et hanc | sextam ponit | Sixth opinion
      P 1.2.1 | 1.2.9 | istorum autem | Secundo ostendit quod omnia ista conveniunt universali scientiae, quae considerat causas primas et universales | All the opinions about wisdom as fitting the universal science of the first causes
        A 1.2.9 | 1.2.9 | - | Unde primo posuit quod habenti scientiam universalem maxime insit omnia scire | First condition
        A 1.2.10 | 1.2.10 | sed fere autem | ostendit eidem inesse secundum | Second condition
        A 1.2.12 | 1.2.12 | scientiarum vero | ostendit tertium eidem inesse | Third condition
        A 1.2.13 | 1.2.13 | est et doctrinalis | ostendit quartum eidem inesse | Fourth condition
        A 1.2.14 | 1.2.14 | et noscere | ostendit quintum eidem inesse | Fifth condition
        A 1.2.15 | 1.2.15 | maxime vero | ostendit sextum inesse eidem | Sixth condition
      P 1.2.1 | 1.2.16 | ex omnibus ergo | Tertio concludit propositum | Conclusion: wisdom as the science of the first principles and causes
  B 1.1.1 | 1.3.1 | quia vero non activa | Secundo qualis sit ista scientia | What kind of science wisdom is
    P 1.3.1 | 1.3.1 | - | Primo ostendit dignitatem huius scientiae | Dignity of wisdom
      P 1.3.1 | 1.3.1 | - | Primo ostendit quod non est scientia activa, sed speculativa | Wisdom as speculative, not practical
        P 1.3.1 | 1.3.2 | - | Primo per rationem | Proof by argument that wisdom is speculative
        P 1.3.1 | 1.3.6 | testatur autem hoc | Secundo per signum | Proof by a sign that wisdom is speculative
      P 1.3.1 | 1.3.7 | sed ut dicimus | Secundo, quod ipsa est libera maxime | Wisdom as most free
      P 1.3.1 | 1.3.9 | propter quod et iuste | Tertio, quod non est humana | Wisdom as not human
        P 1.3.9 | 1.3.9 | - | Primo ostendit propositum | Proof that wisdom is not human
        P 1.3.9 | 1.3.10 | quare secundum Simonidem | Secundo excludit quorumdam errorem | Refutation of Simonides's error that wisdom is for God alone
      P 1.3.1 | 1.3.13 | nec ea aliam | Quarto, quod est honorabilissima | Wisdom as most honorable
    P 1.3.1 | 1.3.15 | oportet vero aliqualiter | Secundo ostendit ad quem terminum ista scientia pervenire conetur | The term to which wisdom tends
B 1.4.1 | 1.4.1 | - | incipit prosequi scientiam praefatam: et dividitur in duas partes | Pursuit of the science of wisdom
  B 1.4.1 | 1.4.1 | - | Primo ostendit quid priores philosophi de causis rerum tradiderunt | What earlier philosophers handed down on the causes of things
    B 1.4.1 | 1.4.1 | - | Primo ponit opiniones philosophorum de causis rerum | The philosophers' opinions on the causes
      B 1.4.1 | 1.4.2 | - | Primo resumit enumerationem causarum | The enumeration of the four causes resumed
      B 1.4.1 | 1.4.4 | accipiemus tamen | Secundo prosequitur opinionem philosophorum | Pursuit of the philosophers' opinions on the causes
        P 1.4.4 | 1.4.4 | - | Primo assignat rationem, quare hoc faciendum sit | Reason for considering the earlier philosophers' opinions
        B 1.4.4 | 1.4.5 | primum igitur | Secundo incipit prosequi suam intentionem | Recital of the ancient philosophers' opinions | 1.4.5 repeats 1.4.1's division (recitat ... reprobat, ibi ergo quicumque); the refutation is placed once, under 1.4.1
          B 1.4.5 | 1.4.5 | - | Primo recitat singulorum opinionem de causis | Opinions of each philosopher on the causes
            B 1.4.5 | 1.4.5 | - | Prima ponit opiniones praetermittentium causam formalem | Opinions of those who passed over the formal cause
              B 1.4.5 | 1.4.5 | - | Primo ponit opinionem illorum, qui posuerunt principia aliquas res manifestas | Opinions of those who posited manifest things as principles
                B 1.4.5 | 1.4.6 | - | Primo tangit opiniones antiquorum de causa materiali | Opinions of the ancients on the material cause
                  P 1.4.5 | 1.4.6 | - | Et primo ponit opiniones ponentium causam materialem in generali | Opinions positing the material cause, in general | 1.4.5 opens this level with a "Primo ponit quid senserunt de causa materiali" that has no "Secundo"; read as in general / in particular
                    P 1.4.5 | 1.4.6 | - | Primo ponit quid senserunt de causa materiali | What they thought of the material cause
                    P 1.4.5 | 1.4.7 | et propter hoc nec generari | Secundo quid senserunt de rerum generatione | What they thought of the generation of things, as following from the first
                  P 1.4.5 | 1.4.9 | Thales | Secundo prosequitur eorum opiniones in speciali | Opinions positing the material cause, in particular
                    P 1.4.9 | 1.4.9 | - | Et primo ponit opinionem ponentium unam causam materialem | Opinions positing one material cause
                      P 1.4.9 | 1.4.9 | - | Quia primo ponit opinionem ponentium aquam esse principium omnium | The opinion that water is the principle of all things
                        P 1.4.9 | 1.4.9 | - | Primo ponit opinionem Thaletis | Thales's opinion
                        P 1.4.9 | 1.4.11 | forsan enim | Secundo ponit opinionis probationem | Proof of Thales's opinion
                          P 1.4.11 | 1.4.11 | - | Et primo ostendit quomodo ad hoc inducebatur ratione | Reasons that led Thales to his opinion
                            A 1.4.11 | 1.4.12 | - | Una quae sumitur ex consideratione causae ipsius rei | First reason
                            A 1.4.11 | 1.4.13 | et quia cunctorum | Alia quae sumitur ex consideratione generationis rerum | Second reason
                          P 1.4.11 | 1.4.14 | sunt et aliqui antiquiores | Secundo quomodo inducebatur primorum auctoritate | Authority of the first theologians behind Thales's opinion
                      P 1.4.9 | 1.4.18 | Anaximenes | Secundo ponentium aerem | The opinion that air is the principle
                      P 1.4.9 | 1.4.19 | Hyppasus | Tertio ponentium ignem | The opinion that fire is the principle
                    P 1.4.9 | 1.4.20 | Empedocles vero | Secundo ponentium plures | Opinions positing several material causes
                      P 1.4.20 | 1.4.20 | - | Et primo Empedoclis, qui posuit plura finita | Empedocles's opinion: finitely many material principles
                      P 1.4.20 | 1.4.22 | Anaxagoras vero | Secundo Anaxagorae, qui posuit plura infinita | Anaxagoras's opinion: infinitely many material principles
                B 1.4.5 | 1.5.1 | procedentibus autem sic | Secundo de causa efficiente | Opinions of the ancients on the efficient cause
                  P 1.5.1 | 1.5.1 | - | Primo ponit opiniones eorum, qui simpliciter assignaverunt causam motus et generationis | Opinions of those who assigned a cause of motion and generation _simpliciter_
                    P 1.5.1 | 1.5.1 | - | Primo ponit rationem cogentem ad ponendum causam moventem | The argument compelling them to posit a moving cause
                    P 1.5.1 | 1.5.2 | igitur omnino qui talem | Secundo ostendit qualiter ad positionem diversi diversimode se habuerunt | The philosophers' three ways of meeting that argument
                  P 1.5.1 | 1.5.5 | post hos | Secundo prosequitur opinionem illorum, qui posuerunt causam efficientem, quae est etiam principium boni et mali in rebus | Opinions of those who posited an efficient cause that is also the principle of good and evil
                    P 1.5.5 | 1.5.5 | - | Primo narrat eorum opiniones | Account of their opinions
                      P 1.5.5 | 1.5.5 | - | Primo ponit opinionis rationes, ex quibus movebantur ad ponendum aliam causam a praedictis | Reasons that moved them to posit a cause besides the material
                      P 1.5.5 | 1.5.8 | dicens et aliquis | Secundo ostendit quomodo diversimode causam posuerunt | Diverse ways of positing this cause
                        P 1.5.8 | 1.5.8 | - | Et primo ponit opiniones ponentium unam causam | Opinions positing one such cause
                          P 1.5.8 | 1.5.8 | - | Primo ponit opiniones ponentium causam primam efficientem intellectum | The opinion that intellect is the first efficient cause
                          P 1.5.8 | 1.5.9 | suspicatus est autem | Secundo ponentium amorem | The opinion that love is the first efficient cause
                        P 1.5.8 | 1.6.1 | quoniam vero contraria bonis | Secundo ponentium duas | Opinions positing two such causes, contrary to each other
                    P 1.5.5 | 1.6.4 | isti quidem | Secundo ostendit in quo in ponendo causas defecerunt | Where they fell short in positing the causes
                      P 1.6.4 | 1.6.4 | - | Et primo loquitur generaliter de eis | Their shortcoming in general
                      P 1.6.4 | 1.6.5 | Anaxagoras autem | Secundo specialiter | Their shortcomings in particular
                        P 1.6.5 | 1.6.5 | - | Et primo de Anaxagora | Anaxagoras's shortcoming
                        P 1.6.5 | 1.6.6 | et Empedocles | Secundo de Empedocle | Empedocles's shortcomings, and what is proper to him
                          P 1.6.6 | 1.6.6 | - | Primo ostendit in quo deficit | Empedocles's shortcomings
                            A 1.6.6 | 1.6.6 | - | Primo, quia non sufficienter huiusmodi causas tradit | First shortcoming
                            A 1.6.7 | 1.6.7 | - | Secundo, quia in his quae quaerit | Second shortcoming
                          P 1.6.6 | 1.6.8 | Empedocles igitur | Secundo quid proprium prae aliis dixit | What Empedocles said that was proper to him
              B 1.4.5 | 1.7.1 | Leucippus | Secundo illorum, qui adinvenerunt extrinseca principia | Opinions of those who devised extraneous principles
                B 1.7.1 | 1.7.1 | - | Et primo illorum qui posuerunt plura principia rerum | Opinions of those who posited many principles
                  P 1.7.1 | 1.7.1 | - | Primo ponit opinionem Leucippi et Democriti, qui posuerunt principia rerum corporea | Leucippus's and Democritus's opinion: bodily principles
                    P 1.7.1 | 1.7.1 | - | Primo ponit opinionem Democriti et Leucippi de causa materiali rerum | Leucippus's and Democritus's opinion on the material cause
                    P 1.7.1 | 1.7.4 | et quemadmodum in unum | Secundo de causa diversitatis | Leucippus's and Democritus's opinion on the cause of diversity among things
                  P 1.7.1 | 1.7.8 | in his autem | Secundo ponit opinionem Pythagoricorum, qui posuerunt principia rerum incorporea | The Pythagoreans' opinion: incorporeal principles
                    P 1.7.8 | 1.7.8 | - | Primo ponit opiniones de rerum substantia | The Pythagoreans' opinion on the substance of things
                      A 1.7.8 | 1.7.8 | - | Circa primum ponit duo, ex quibus inducebantur ad ponendum numeros esse rerum substantias | First motive
                      A 1.7.8 | 1.7.10 | amplius autem harmoniarum | Secundum ponit ibi, amplius autem harmoniarum | Second motive
                    P 1.7.8 | 1.8.1 | sed cuius gratia advenimus | Secundo de rerum principiis | The Pythagoreans' opinion on the principles of things
                      P 1.8.1 | 1.8.1 | - | Primo ostendit quid circa rerum principia aestimabant | What the Pythagoreans thought of the principles
                        A 1.8.1 | 1.8.1 | - | Ponit autem circa primum tres opiniones | First opinion
                        A 1.8.1 | 1.8.4 | eorumdem autem alii | Secunda incipit ibi, eorumdem autem alii | Second opinion
                        A 1.8.1 | 1.8.8 | quemadmodum videtur | Tertia ibi, quemadmodum videtur | Third opinion
                      P 1.8.1 | 1.8.9 | ab his igitur ambobus | Secundo ad quod genus causae principia ab eis posita reducuntur | The genus of cause to which the Pythagoreans' principles belong
                B 1.7.1 | 1.9.1 | sunt autem aliqui | Secundo illorum, qui posuerunt tantum unum ens | Opinions of those who posited only one being
                  P 1.9.1 | 1.9.1 | - | Primo ponit eorum opiniones in communi | Their opinions in general
                  P 1.9.1 | 1.9.2 | igitur ad praesentem | Secundo ostendit quomodo consideratio huius opinionis ad praesentem tractatum pertineat, et quomodo non | How the opinion of one being belongs to the present inquiry, and how not
                    P 1.9.2 | 1.9.2 | - | Et primo ostendit quod non pertinet, si consideretur eorum positio | The opinion as not belonging, taken as to what it posits
                    P 1.9.2 | 1.9.4 | sed quidem secundum causam | Secundo ostendit quod pertinet, si consideretur positionis ratio, vel positionis modus | The opinion as belonging, taken as to its reason or mode
                      P 1.9.4 | 1.9.4 | - | Et primo generaliter de omnibus | All who posited one being, in general
                      P 1.9.4 | 1.9.9 | igitur hi | Secundo specialiter de Parmenide | Parmenides in particular
              P 1.9.12 | 1.9.12 | igitur ex | hic recolligit ea, quae dicta sunt de opinionibus antiquorum | Summary of the opinions of the ancients | announced only by "Deinde cum dicit igitur ex", in no division; placed as a third part beside the two of 1.4.5
                P 1.9.12 | 1.9.12 | - | Primo recolligit ea quae dicta sunt de opinionibus antiquorum naturalium | Summary of the natural philosophers' opinions
                P 1.9.12 | 1.9.14 | Pythagorici | Secundo quae dicta sunt de opinionibus Pythagoricorum qui mathematicam introduxerunt | Summary of the Pythagoreans' opinions
            B 1.4.5 | 1.10.1 | post dictas vero philosophias | Secundo ponit opinionem Platonis, qui primo causam formalem posuit | Plato's opinion, the first to posit the formal cause | 1.10.1 makes the summary at "breviter et recapitulariter" (1.11) the second part of Plato's section; it is placed where 1.4.5 places it
              P 1.10.1 | 1.10.1 | - | Primo ponit opinionem Platonis de rerum substantiis | Plato's opinion on the substances of things
                P 1.10.1 | 1.10.1 | - | Primo ponit opinionem Platonis quantum ad hoc quod posuit ideas | Plato's opinion positing the Ideas
                P 1.10.1 | 1.10.7 | amplius autem praeter sensibilia | Secundo quantum ad hoc quod posuit substantias medias, scilicet mathematica separata | Plato's opinion positing intermediate substances, the separate mathematicals
              P 1.10.1 | 1.10.9 | quoniam autem species | Secundo de rerum principiis | Plato's opinion on the principles of things
                P 1.10.9 | 1.10.9 | - | Primo ponit quae principia rebus Plato assignavit | The principles Plato assigned to things
                  P 1.10.9 | 1.10.9 | - | Primo ponit cuiusmodi principia Plato assignaverit | What kind of principles Plato assigned
                  P 1.10.9 | 1.10.10 | unum tamen substantiam | Secundo ostendit quomodo Plato cum Pythagoricis communicet, et in quo differat ab eis | Plato's principles compared with the Pythagoreans'
                    P 1.10.10 | 1.10.10 | - | Et primo ostendit in quo conveniebant | Agreement of Plato with the Pythagoreans
                      A 1.10.10 | 1.10.10 | - | Quarum prima est quod unum sit substantia rerum | First position
                      A 1.10.11 | 1.10.11 | - | Secunda positio sequitur ex prima | Second position
                    P 1.10.10 | 1.10.12 | pro infinito | Secundo in quo differebant | Difference of Plato from the Pythagoreans
                      P 1.10.12 | 1.10.12 | - | Primo enim ponit differentiam inter eos | The differences stated
                        A 1.10.12 | 1.10.12 | - | Primo quantum ad hoc Pythagorici ponebant | First difference
                        A 1.10.13 | 1.10.13 | - | Secunda differentia est | Second difference
                      P 1.10.12 | 1.10.14 | unum igitur et numeros | Secundo differentiae causam | Causes of the differences
                        P 1.10.14 | 1.10.14 | - | Et primo secundae | Cause of the second difference
                        P 1.10.14 | 1.10.15 | dualitatem autem facere | Secundo causas differentiae primae | Cause of the first difference
                          P 1.10.15 | 1.10.15 | - | Et primo ponit causam huiusmodi differentiae | The cause of the first difference stated
                          P 1.10.15 | 1.10.16 | attamen e contrario | Secundo ostendit Platonem non rationabiliter motum esse | Plato's dyad on the side of matter as unreasonable
                            P 1.10.16 | 1.10.16 | - | Primo enim ex ratione naturali ostendit hoc | Proof from natural reason that the dyad is wrongly put on the side of matter
                            P 1.10.16 | 1.10.17 | videtur autem ex una materia | Secundo etiam ponit rationem naturalem, quae Platonem movebat ad suam opinionem | The natural reason that moved Plato
                P 1.10.9 | 1.10.19 | palam autem ex dictis | Secundo ad quod genus causae reducuntur | The genus of cause to which Plato's principles belong
          B 1.4.5 | 1.11.1 | breviter igitur | Secundo colligit in summa quae dicta sunt | Summary of the earlier philosophers on the four causes
            P 1.11.1 | 1.11.1 | - | Primo ostendit, quod priores philosophi nullam causam de quatuor generibus causarum ab eis suprapositis addere potuerunt | No cause added by the earlier philosophers to the four
            P 1.11.1 | 1.11.2 | sed omnes obscure | Secundo ostendit qualiter praedictas causas tetigerunt | How the earlier philosophers touched the four causes
              P 1.11.2 | 1.11.2 | - | Et primo in generali | The four causes touched obscurely, in general
              P 1.11.2 | 1.11.3 | illi namque | Secundo in speciali | Each of the four causes touched, in particular
                P 1.11.3 | 1.11.3 | - | Et primo quomodo tetigerunt causam materialem | How they touched the material cause
                P 1.11.3 | 1.11.4 | alii vero | Secundo quomodo causam efficientem | How they touched the efficient cause
                P 1.11.3 | 1.11.5 | - | Tertio quomodo causam formalem | How they touched the formal cause | the Latin gives "ibi." with no cue; Aristotle's words "quod quid" open 1.11.5
                P 1.11.3 | 1.11.7 | cuius vero causa | Quarto quomodo causam finalem | How they touched the final cause
            P 1.11.1 | 1.11.10 | quod quidem igitur recte | Tertio concludit conclusionem principaliter intentam | Conclusion: the determination of the causes in the Physics as right
    B 1.4.1 | 1.12.1 | ergo quicumque | Secundo improbat eas quantum ad hoc quod male dixerunt | Refutation of the philosophers' opinions on the causes
      B 1.12.1 | 1.12.1 | - | Primo improbat singulas opiniones | Refutation of each opinion
        B 1.12.1 | 1.12.1 | - | Primo reprobat opiniones eorum qui naturaliter locuti sunt | Refutation of the opinions of those who spoke as natural philosophers
          P 1.12.1 | 1.12.1 | - | Primo improbat opiniones eorum qui posuerunt unam causam materialem | Refutation of those who posited one material cause
            P 1.12.1 | 1.12.1 | - | Primo improbat opiniones praedictas in generali | Refutation of one material cause, in general
              A 1.12.1 | 1.12.1 | - | Prima ratio talis est | First argument
              A 1.12.2 | 1.12.2 | de generatione | hic ponit secundam rationem | Second argument
              A 1.12.3 | 1.12.3 | amplius autem | hic ponit tertiam rationem | Third argument
            P 1.12.1 | 1.12.4 | et ad hoc | Secundo in speciali | Refutation of one material cause, in particular
              P 1.12.4 | 1.12.4 | - | Primo quantum ad hoc quod ponebant elementa praeter ignem esse principia | Objection to positing an element other than fire as principle
              P 1.12.4 | 1.12.7 | si vero est, quod est generatione | Secundo quantum ad hoc quod praetermittebant terram | Objection to passing over earth as principle
          P 1.12.1 | 1.12.10 | idem quoque et si quis | Secundo eorum qui posuerunt plures | Refutation of those who posited several material causes
            P 1.12.10 | 1.12.10 | - | Et primo contra Empedoclem | Objections to Empedocles's opinion
              A 1.12.11 | 1.12.11 | - | Et hoc patet tribus rationibus | First argument
              A 1.12.12 | 1.12.12 | et de moventium | hic ostendit secundum inconveniens | Second argument
              A 1.12.13 | 1.12.13 | et ex toto | hic ponit tertiam rationem | Third argument
            P 1.12.10 | 1.12.14 | Anaxagoram | Secundo contra Anaxagoram | Anaxagoras's opinion, as false and as true
              P 1.12.14 | 1.12.14 | - | Primo ostendit qualiter opinio Anaxagorae est suscipienda quasi vera, et quomodo quasi falsa in generali | Anaxagoras's opinion as true and as false, in general
              P 1.12.14 | 1.12.15 | nam absurdo existente | Secundo explicat utrumque in speciali | Anaxagoras's opinion as true and as false, in particular | the four arguments are against the opinion taken literally; its truer sense (1.12.16-19) is not announced as a part
                A 1.12.15 | 1.12.15 | - | Primo, quia hoc ipsum quod est, omnia in principio mundi fuisse permixta, est absurdum | First argument
                A 1.12.15 | 1.12.15 | - | Secunda ratio est | Second argument
                A 1.12.15 | 1.12.15 | - | Tertia ratio est | Third argument
                A 1.12.15 | 1.12.15 | - | Quarta ratio est | Fourth argument
        B 1.12.1 | 1.13.1 | quicumque vero | Secundo reprobat opiniones illorum qui non naturaliter sunt locuti, scilicet Pythagorae et Platonis | Refutation of the opinions of Pythagoras and Plato
          P 1.13.1 | 1.13.1 | - | Primo ostendit quod consideratio harum opinionum magis pertinet ad scientiam praesentem, quam praedictarum | These opinions as belonging more to the present science
          B 1.13.1 | 1.13.2 | ergo qui Pythagorici sunt vocati | Secundo incipit contra eas disputare | Disputation against the opinions of Pythagoras and Plato
            B 1.13.2 | 1.13.2 | - | Et primo contra Pythagoram | Disputation against Pythagoras
              P 1.13.2 | 1.13.2 | - | Primo ostendit in quo Pythagoras conveniebat cum naturalibus, et in quo ab eis differebat | Agreement and difference of Pythagoras and the natural philosophers
              P 1.13.2 | 1.13.4 | ex quo tamen modo motus | Secundo disputat contra eius opinionem | Objections to Pythagoras's opinion
                A 1.13.4 | 1.13.4 | - | hic ponit tres rationes contra opinionem Pythagorae | First argument
                A 1.13.5 | 1.13.5 | amplius autem | hic ponit secundam rationem | Second argument
                A 1.13.6 | 1.13.6 | amplius autem | hic ostendit tertiam rationem | Third argument
            B 1.13.2 | 1.14.1 | qui vero ideas | Secundo contra Platonem | Disputation against Plato
              B 1.14.1 | 1.14.1 | - | Primo disputat contra eius opinionem, quantum ad hoc quod ponebat de rerum substantiis | Disputation against Plato's opinion on the substances of things
                B 1.14.1 | 1.14.1 | - | Primo enim disputat contra hoc quod ponebat substantias species | Objections to Plato's Ideas as substances
                  P 1.14.1 | 1.14.1 | - | Primo enim disputat contra ipsam positionem Platonis | Objection to the position of the Ideas itself
                  P 1.14.1 | 1.14.3 | amplius autem secundum quos | Secundo contra rationem ipsius | Objections to Plato's reasons for the Ideas
                    P 1.14.3 | 1.14.3 | - | Primo tangit modos in generali, quibus rationes Platonis deficiebant | Ways in which Plato's reasons fail, in general
                    P 1.14.3 | 1.14.4 | quia secundum rationes scientiarum | Secundo exponit illos in speciali | Ways in which Plato's reasons fail, in particular
                      P 1.14.4 | 1.14.4 | - | Et primo prosequitur secundum, ostendendo quod sequitur per rationem Platonis species esse aliquorum, quorum species non ponebat | Plato's reasons as yielding Ideas of things that have none in his opinion | announced as seven arguments ("ponit septem rationes"); Aquinas marks only six
                        A 1.14.4 | 1.14.4 | - | Circa primum ponit septem rationes | First argument
                        A 1.14.5 | 1.14.5 | et secundum | hic ponit secundam rationem | Second argument
                        A 1.14.6 | 1.14.6 | amplius autem | hic ponit tertiam rationem | Third argument
                        A 1.14.10 | 1.14.10 | et omnino | hic ponit quartam rationem | Fourth argument
                        A 1.14.12 | 1.14.12 | amplius autem | hic ponit quintam rationem | Fifth argument
                        A 1.14.14 | 1.14.14 | haec vero | hic ponit sextam rationem | Sixth argument
                      P 1.14.4 | 1.15.1 | omnium autem dubitabit aliquis | Secundo prosequitur primum, ostendens quod rationes Platonis non sunt sufficientes ad ostendendum esse ideas | Plato's reasons as insufficient to show the Ideas: the Ideas of no use to sensible things
                        P 1.15.2 | 1.15.2 | - | Primo quod non prosunt ad motum | The Ideas as of no use for motion
                        P 1.15.2 | 1.15.3 | sed nec ad scientiam | Secundo quod non prosunt ad scientias | The Ideas as of no use for knowledge
                        P 1.15.2 | 1.15.7 | dicere vero exemplaria | Tertio quod non prosunt exemplaria | The Ideas as of no use as exemplars
                          P 1.15.7 | 1.15.7 | - | Et primo proponit intentum | Statement that calling the Ideas exemplars is unfitting
                          P 1.15.7 | 1.15.8 | nam quid opus est | Secundo probat | Proof that the Ideas are of no use as exemplars
                            A 1.15.8 | 1.15.8 | - | hic probat propositum tribus rationibus | First argument
                            A 1.15.10 | 1.15.10 | similiter autem | hic ponit secundam rationem | Second argument
                            A 1.15.11 | 1.15.11 | amplius autem | hic ponit tertiam rationem | Third argument
                        P 1.15.2 | 1.15.12 | amplius opinabitur | Quarto quod non prosunt sicut substantiae | The Ideas as of no use as substances of things
                        P 1.15.2 | 1.15.13 | in Phaedone vero | Quinto quod non prosunt sicut causae fiendi | The Ideas as of no use as causes of coming to be
                          A 1.15.13 | 1.15.13 | - | quarum prima talis est | First argument
                          A 1.15.14 | 1.15.14 | et multa | hic ponit secundam rationem | Second argument
                B 1.14.1 | 1.16.1 | amplius si sunt numeri | Secundo quantum ad hoc quod ponebat de mathematicis | Objections to Plato's opinion on the mathematicals
                  P 1.16.1 | 1.16.1 | - | Primo disputat contra ea quae posita sunt ab ipso de numeris | Objections to Plato's opinion on numbers
                    A 1.16.1 | 1.16.1 | - | Circa primum ponit sex rationes | First argument
                    A 1.16.6 | 1.16.6 | amplius ex | hic ponit secundam rationem | Second argument
                    A 1.16.10 | 1.16.10 | amplius autem | hic ponit tertiam rationem | Third argument
                    A 1.16.12 | 1.16.12 | amplius autem | hic ponit quartam rationem | Fourth argument
                    A 1.16.13 | 1.16.13 | amplius quare | hic ponit quintam rationem | Fifth argument
                    A 1.16.14 | 1.16.14 | amplius autem | hic ponit sextam rationem | Sixth argument
                  P 1.16.1 | 1.16.16 | volentes autem substantias | Secundo contra ea quae posita sunt ab ipso de aliis mathematicis | Objections to Plato's opinion on the other mathematicals
                    P 1.16.16 | 1.16.16 | - | Primo ponit eius positionem | Plato's position on magnitudes
                    P 1.16.16 | 1.16.17 | attamen quomodo habebit | Secundo obiicit contra ipsam | Objections to Plato's position on magnitudes
                      A 1.16.17 | 1.16.17 | - | hic obiicit contra praedictam positionem duabus rationibus | First argument
                      A 1.16.19 | 1.16.19 | amplius puncta | hic ponit secundam rationem | Second argument
              B 1.14.1 | 1.17.1 | omnino autem sapientia | Secundo quantum ad hoc quod de rerum principiis | Disputation against Plato's opinion on the principles of things
                P 1.17.1 | 1.17.1 | - | Et primo quantum ad hoc quod ponebat principia essendi | Objections to Plato's principles of being
                  A 1.17.1 | 1.17.1 | - | Circa primum ponit sex rationes | First argument
                  A 1.17.2 | 1.17.2 | amplius autem | hic ponit secundam rationem | Second argument
                  A 1.17.3 | 1.17.3 | et de motu | hic ponit tertiam rationem | Third argument
                  A 1.17.4 | 1.17.4 | et quod | hic ponit quartam rationem | Fourth argument
                  A 1.17.6 | 1.17.6 | nullam namque | hic ponit quintam rationem | Fifth argument
                  A 1.17.7 | 1.17.7 | et omnino | hic ponit sextam rationem | Sixth argument
                P 1.17.1 | 1.17.10 | quomodo autem aliquis | Secundo quantum ad hoc quod ponebat principia cognoscendi | Objections to Plato's principles of knowing
                  A 1.17.10 | 1.17.10 | - | Et ponit quatuor rationes | First argument
                  A 1.17.11 | 1.17.11 | sed si est | hic ponit secundam rationem | Second argument
                  A 1.17.12 | 1.17.12 | amplius autem | hic ponit tertiam rationem | Third argument
                  A 1.17.13 | 1.17.13 | amplius autem | hic ponit quartam rationem | Fourth argument
      B 1.12.1 | 1.17.14 | quoniam ergo dictas causas | Secundo recolligit ea quae dicta sunt, et continuat se ad sequentia | Summary of the ancients on the causes, and link to what follows
  B 1.4.1 | 2.1.1 | de veritate quidem theoria | Secundo veritatem huius scientiae incipit prosequi in secundo libro | Pursuit of the truth of this science
    B 2.1.2 | 2.1.2 | - | In prima parte determinat ea quae pertinent ad considerationem universalis veritatis | The consideration of universal truth
      B 2.1.2 | 2.1.2 | - | In prima dicit qualiter se habet homo ad considerationem veritatis | Man's relation to the consideration of truth
        P 2.1.2 | 2.1.2 | - | Primo ostendit facilitatem existentem in cognitione veritatis | Ease in knowing the truth | its two parts set ease beside difficulty ("quodammodo facilis, et quodammodo difficilis"); headed by Aquinas's word, ease
          P 2.1.2 | 2.1.2 | - | Primo proponit intentum | Statement: the consideration of truth as in one way easy and in another difficult
          P 2.1.3 | 2.1.3 | signum autem | Secundo ibi signum autem manifestat propositum | Signs of the ease and the difficulty of knowing the truth
            P 2.1.3 | 2.1.3 | - | Et primo quantum ad facilitatem | Signs of the ease
              A 2.1.3 | 2.1.3 | - | Primo quidem hoc signo | First sign
              A 2.1.4 | 2.1.4 | et secundum | Secundum signum ponit | Second sign
              A 2.1.5 | 2.1.5 | quare si | Tertio manifestat idem per quoddam exemplum vulgaris proverbii | Third, by a proverb
            P 2.1.3 | 2.1.6 | habere autem totum et partem | Secundo quantum ad difficultatem | Sign of the difficulty
        P 2.1.2 | 2.1.7 | forsan autem et difficultate | Secundo ostendit causam difficultatis | Cause of the difficulty in knowing the truth
        P 2.1.2 | 2.1.15 | non solum autem his dicere | Tertio ostendit quomodo homines se invicem iuvant ad cognoscendum veritatem | Men's help to one another in knowing the truth
      B 2.1.2 | 2.2.1 | vocari vero philosophiam veritatis | In secunda ostendit ad quam scientiam principaliter pertineat cognitio veritatis | First philosophy as the science chiefly of truth
        B 2.2.1 | 2.2.1 | - | Primo ostendit, quod ad philosophiam primam maxime pertineat cognitio veritatis | Knowledge of truth as belonging most of all to first philosophy
          P 2.2.1 | 2.2.1 | - | Primo ostendit, quod ad philosophiam primam pertineat cognitio veritatis | Knowledge of truth as belonging to first philosophy
          P 2.2.1 | 2.2.3 | nescimus autem verum sine causa | Secundo quod maxime ad ipsam pertineat | Knowledge of truth as belonging to first philosophy most of all
        B 2.2.1 | 2.2.11 | at vero quod sit principium | Secundo excludit quamdam falsam opinionem, per quam sua probatio tolleretur | Exclusion of the false opinion that the causes are infinite
          P 2.2.11 | 2.2.11 | - | Primo proponit intentum | Statement that the causes of things are not infinite
          P 2.2.11 | 2.3.1 | mediorum enim extra quae est aliquid | Secundo probat propositum | Proof that the causes are not infinite
            P 2.3.1 | 2.3.1 | - | Et primo, quod non sint infinitae in directum | Causes as not infinite in a straight line
              P 2.3.1 | 2.3.1 | - | Primo ostendit propositum in causis efficientibus vel moventibus | Efficient or moving causes as not infinite
              P 2.3.1 | 2.3.5 | at vero nec in deorsum | Secundo in causis materialibus | Material causes as not infinite
                P 2.3.5 | 2.3.5 | - | Et primo proponit quod intendit | Statement that material causes are not infinite downward
                P 2.3.5 | 2.3.8 | dupliciter enim fit hoc ex hoc | Secundo probat propositum | Proof that material causes are not infinite
                  P 2.3.8 | 2.3.8 | - | Primo distinguit duos modos, quibus fit aliquid ex aliquo | Two ways in which one thing comes from another
                  P 2.3.8 | 2.3.10 | ergo sic ex puero | Secundo ostendit duplicem differentiam inter illos duos modos | Two differences between the two ways
                    A 2.3.10 | 2.3.10 | - | Quarum prima est | First difference
                    A 2.3.11 | 2.3.11 | propter quod | concludit ex praemissa differentia, aliam differentiam | Second difference
                  P 2.3.8 | 2.3.12 | utroque autem modo impossibile est | Tertio ostendit quod secundum neutrum eorum contingit procedere in infinitum | Neither way as going to infinity
                  P 2.3.8 | 2.3.14 | simul autem impossibile | Quarto ostendit secundum quem illorum modorum ex primo materiali principio alia fiant | The way in which other things come from the first material principle
              P 2.3.1 | 2.4.1 | amplius autem quod est cuius causa | Tertio in causis finalibus | Final causes as not infinite
                A 2.4.1 | 2.4.1 | - | Et ostendit propositum quatuor rationibus | First argument
                A 2.4.2 | 2.4.2 | sed qui | Secundam rationem ponit | Second argument
                A 2.4.3 | 2.4.3 | et nullus | Tertiam rationem ponit | Third argument
                A 2.4.4 | 2.4.4 | neque utique | Quartam rationem ponit | Fourth argument
              P 2.3.1 | 2.4.5 | sed nec quod quid erat esse | Quarto in causis formalibus | Formal causes as not infinite
                P 2.4.5 | 2.4.5 | - | Primo proponit quod intendit | Statement that formal causes are not infinite
                P 2.4.5 | 2.4.7 | - | Secundo probat propositum | Proof that formal causes are not infinite | the Latin gives "ibi:" with no cue; Aristotle's words "semper enim" open 2.4.7
                  A 2.4.7 | 2.4.7 | - | probat propositum quatuor rationibus | First argument
                  A 2.4.8 | 2.4.8 | amplius scire | Secundam rationem ponit | Second argument
                  A 2.4.11 | 2.4.11 | et cognoscere | tertiam rationem ponit | Third argument | Aquinas divides the third argument (the argument; an objection excluded at "non enim simile"); kept as one listed member
                  A 2.4.13 | 2.4.13 | sed materiam | ponit quartam rationem | Fourth argument
            P 2.3.1 | 2.4.15 | sed si infinitae essent | Secundo, quod non sint infinitae secundum speciem | Causes as not infinite in species
      B 2.1.2 | 2.5.1 | contingunt autem auditiones | In tertia parte ostendit modum considerandae veritatis | The mode of considering truth
        P 2.5.1 | 2.5.1 | - | Primo enim ponit diversos modos, quos homines sequuntur in consideratione veritatis | Diverse modes men follow in considering truth
          P 2.5.1 | 2.5.1 | - | Primo ostendit efficaciam consuetudinis in consideratione veritatis | Power of custom in considering truth
            P 2.5.1 | 2.5.1 | - | Primo ostendit virtutem consuetudinis in consideratione veritatis | The power of custom stated
            P 2.5.1 | 2.5.3 | quantam vero vim habeat | Secundo manifestat per signum | Sign of the power of custom: the laws
          P 2.5.1 | 2.5.4 | alii vero si non mathematicae | Secundo concludit diversos modos, quibus homines utuntur in consideratione, propter diversas consuetudines | Diverse modes of considering truth from diverse customs
        P 2.5.1 | 2.5.5 | propter quod oportet erudiri | Secundo ostendit quis sit modus conveniens | The fitting mode of considering truth
          P 2.5.5 | 2.5.5 | - | Primo enim ostendit, quomodo homo possit cognoscere modum convenientem in inquisitione veritatis | How the fitting mode of inquiry is known
          P 2.5.5 | 2.5.6 | acribologia vero | Secundo ostendit, quod ille modus qui est simpliciter melior, non debet in omnibus quaeri | The mode best _simpliciter_ as not to be sought in all things
    B 2.1.2 | 3.1.1 | necesse est nobis acquisitam scientiam | In secunda incipit inquirere veritatem de primis principiis et omnibus aliis | Inquiry into the truth of the first principles and of all else this science considers
      B 3.1.1 | 3.1.1 | - | Et primo procedit modo disputativo, ostendens ea quae sunt dubitabilia circa rerum veritatem | Disputation of the difficulties about the truth of things
        B 3.1.1 | 3.1.1 | - | In prima dicit de quo est intentio | The intention: to go through the difficulties first
          P 3.1.1 | 3.1.1 | - | Primo enim dicit de quo est intentio | The intention stated
          P 3.1.1 | 3.1.2 | inest autem investigare volentibus | Secundo rationem assignat suae intentionis | Reasons for going through the difficulties first
            A 3.1.2 | 3.1.2 | - | et primo dicit quod volentibus investigare veritatem | First reason
            A 3.1.3 | 3.1.3 | et quia quaerentes | secundam rationem ponit | Second reason
            A 3.1.4 | 3.1.4 | et adhuc | tertiam rationem ponit | Third reason
            A 3.1.5 | 3.1.5 | - | quartam rationem ponit | Fourth reason
        B 3.1.1 | 3.2.1 | est autem dubitatio prima quod | in secunda exequitur propositum | The difficulties pursued
          B 3.2.1 | 3.2.1 | - | In prima ponit dubitationes | The difficulties set out
            B 3.2.1 | 3.2.1 | - | Et ideo primo ponit dubitationes pertinentes ad modum considerationis huius scientiae | Difficulties about the mode of considering in this science
              P 3.2.1 | 3.2.1 | - | Primo movet dubitationem pertinentem ad considerationem causarum | Difficulty about the consideration of the four causes
              P 3.2.1 | 3.2.2 | et utrum substantiae principia | Secundo movet multas dubitationes pertinentes ad ea de quibus est scientia | Difficulties about the things this science is about
                P 3.2.2 | 3.2.2 | - | Et primo inquirit de quibus considerat ista scientia sicut de substantiis | Difficulties about substances
                  P 3.2.2 | 3.2.2 | - | Primo multiplicat, quaestiones ex parte ipsius scientiae, quae est de substantia | Questions about substances from the side of the science
                    A 3.2.2 | 3.2.2 | - | prima quaestio hic erit | First question
                    A 3.2.3 | 3.2.3 | - | Secunda quaestio est | Second question
                    A 3.2.4 | 3.2.4 | - | Tertia quaestio est | Third question
                  P 3.2.2 | 3.2.5 | et hoc idem quoque | Secundo ex parte substantiarum ipsarum | Questions about substances from the side of the substances themselves
                    A 3.2.5 | 3.2.5 | - | et ponit duas quaestiones | First question
                    A 3.2.6 | 3.2.6 | - | Secunda quaestio est | Second question
                P 3.2.2 | 3.2.7 | et utrum circa substantias | Secundo de quibus considerat ista scientia sicut de accidentibus | Difficulties about accidents
                  A 3.2.7 | 3.2.7 | - | Et ponit tres quaestiones | First question
                  A 3.2.8 | 3.2.8 | - | Secunda quaestio est | Second question
                  A 3.2.9 | 3.2.9 | - | Tertia quaestio est | Third question
            B 3.2.1 | 3.3.1 | et utrum principia et elementa | Secundo ponit dubitationes pertinentes ad prima principia | Difficulties about the first principles
              P 3.3.1 | 3.3.1 | - | Unde primo movet quaestiones pertinentes ad species | Questions about the principles called species
                P 3.3.1 | 3.3.1 | - | Primo quaerit quae sunt principia | Which things are principles
                  P 3.3.1 | 3.3.1 | - | primo quaeritur utrum universalia sint principia | Whether universals are principles
                    A 3.3.1 | 3.3.1 | - | Circa primum ponit duas quaestiones | First question
                    A 3.3.2 | 3.3.2 | - | Secunda quaestio est | Second question
                  P 3.3.1 | 3.3.3 | maxime vero quaerendum est | Secundo utrum res separatae sint principia | Whether separate things are principles
                    A 3.3.3 | 3.3.3 | - | et movet quatuor quaestiones | First question
                    A 3.3.4 | 3.3.4 | - | Secunda quaestio est | Second question
                    A 3.3.5 | 3.3.5 | - | Tertia quaestio est | Third question
                    A 3.3.6 | 3.3.6 | - | Quarta quaestio est | Fourth question
                P 3.3.1 | 3.3.7 | amplius autem utrum principia numero aut specie determinata | Secundo qualia sunt | What kind the principles are
                  P 3.3.7 | 3.3.7 | - | primo quaerit quomodo sint principia secundum unitatem et multitudinem | The principles as to unity and multitude
                    A 3.3.7 | 3.3.7 | - | Circa primum movet quatuor quaestiones | First question
                    A 3.3.8 | 3.3.8 | - | Secunda quaestio est | Second question
                    A 3.3.9 | 3.3.9 | - | Tertia quaestio est | Third question
                    A 3.3.10 | 3.3.10 | - | Quarta quaestio est | Fourth question
                  P 3.3.7 | 3.3.11 | et potestate aut actu | Secundo quomodo sint secundum actum et potentiam | The principles as to act and potency
              P 3.3.1 | 3.3.12 | adhuc autem utrum numeri, aut longitudines | Secundo quaestiones pertinentes ad mathematica | Questions about the mathematicals as principles
                A 3.3.12 | 3.3.12 | - | et movet duas quaestiones | First question
                A 3.3.13 | 3.3.13 | - | Secunda quaestio est | Second question
          B 3.2.1 | 3.4.1 | primum ergo de quibus in primis dicimus | In secunda causas dubitationum, inducendo rationes ad singulas dubitationes | Arguments on each difficulty
            B 3.4.1 | 3.4.1 | - | In prima disputat de quaestionibus pertinentibus ad considerationem huius scientiae | Disputation of the questions about what this science considers
              B 3.4.1 | 3.4.1 | - | Primo enim disputat de consideratione huius scientiae quantum ad causas per quas demonstratur | Whether one science considers all the genera of causes
                P 3.4.1 | 3.4.1 | - | Primo enim resumit quaestionem de qua disputare intendit | The question of the causes restated
                P 3.4.2 | 3.4.2 | unius enim | Secundo ibi unius enim ponit rationes ad quaestionem | Arguments on the question of the causes
                  P 3.4.2 | 3.4.2 | - | Primo enim ponit rationem ad ostendendum, quod considerare omnia genera causarum non pertineat ad unam scientiam | Arguments that considering all the genera of causes does not belong to one science
                    A 3.4.2 | 3.4.2 | - | Circa primum ponit duas rationes | First argument
                    A 3.4.4 | 3.4.4 | amplius autem | secundam rationem ponit | Second argument
                  P 3.4.2 | 3.4.8 | at vero si scientiae causarum sunt plures | Secundo movet alteram quaestionem | A further question: which science of the causes is wisdom
                    P 3.4.8 | 3.4.8 | - | et primo proponit eam | The further question stated
                    P 3.4.9 | 3.4.9 | contingit enim | Secundo cum dicit contingit enim manifestat partem secundam quaestionis | The second part of the further question explained: one thing having all the modes of cause
                    P 3.4.10 | 3.4.10 | igitur ex | Tertio ibi igitur ex reassumit quaestionem | The further question resumed: which science to call wisdom
                      A 3.4.10 | 3.4.10 | - | Et primo quantum ad scientiam quae est per causam finalem | First argument
                      A 3.4.11 | 3.4.11 | inquantum vero | inducit rationem de causa formali | Second argument
                      A 3.4.14 | 3.4.14 | - | Deinde ponit rationem de causa movente | Third argument
                  P 3.4.2 | 3.4.15 | quapropter videtur alterius esse scientiae | Tertio ex hac disputatione secunda concludit conclusionem primarum rationum | Conclusion of the first arguments: the causes as belonging to different sciences
              B 3.4.1 | 3.5.1 | at vero de principiis demonstrationis | Secundo quantum ad prima demonstrationis principia | Whether the first principles of demonstration belong to one science with substance
                P 3.5.1 | 3.5.1 | - | Primo movet quaestionem | The question of the principles of demonstration raised
                P 3.5.1 | 3.5.2 | unius igitur esse | Secundo disputat ad unam partem | Arguments that the principles of demonstration and substance do not belong to one science
                  A 3.5.2 | 3.5.2 | - | Et ponit duas rationes | First argument
                  A 3.5.3 | 3.5.3 | simul autem | Secunda ratio ponitur ibi simul autem | Second argument
                P 3.5.1 | 3.5.5 | at vero si alia | Tertio disputat ad aliam partem | Argument for the other side: the difficulty of giving the axioms to another science
              B 3.4.1 | 3.6.1 | totaliter quae substantiarum utrum una est | Tertio quantum ad ipsas substantias | Questions about the consideration of substances and their accidents
                P 3.6.1 | 3.6.1 | - | Et dividitur in partes duas, secundum quod circa hoc duas quaestiones disputat | Whether one science considers all substances
                  P 3.6.1 | 3.6.1 | - | Primo movet quaestionem | The question of one science of all substances raised
                  P 3.6.2 | 3.6.2 | siquidem ergo | Secundo ibi siquidem ergo obiicit ad primam partem | Argument that one science considers all substances
                  P 3.6.3 | 3.6.3 | unam vero | Tertio ibi unam vero obiicit in contrarium | Argument against one science of all substances
                P 3.6.1 | 3.6.7 | amplius autem | Secunda incipit ibi, amplius autem utrum sensibiles substantiae | Whether this science considers substance alone or its accidents too | 3.6.1 gives the cue "amplius autem utrum sensibiles substantiae", which opens 3.7; the second question begins at 3.6.7 ("Deinde cum dicit amplius autem")
                  P 3.6.7 | 3.6.7 | - | Primo movet quaestionem, quae est, utrum consideratio huius scientiae sit solum circa substantiam | The question of substance and accidents raised
                  P 3.6.8 | 3.6.8 | nam si | Secundo ibi nam si obiicit ad unam partem | Argument that substance and accidents do not belong to the same science
                  P 3.6.9 | 3.6.9 | si vero | Tertio ibi si vero obiicit in contrarium | Argument that substance and accidents belong to the same science
            B 3.4.1 | 3.7.1 | amplius autem utrum sensibiles substantiae | In secunda de quaestionibus pertinentibus ad substantias | Disputation of the questions about substances
              P 3.7.1 | 3.7.1 | - | Primo movet quaestiones | The questions about substances raised
                A 3.7.1 | 3.7.1 | - | Circa primum movet duas quaestiones | First question
                A 3.7.2 | 3.7.2 | - | Secunda quaestio est | Second question
              P 3.7.1 | 3.7.4 | quomodo ergo dicimus | Secundo ostendit unde accipi possint rationes ad unam partem | Source of the arguments for substances besides the sensible: Plato's opinion recited in Book I
              P 3.7.1 | 3.7.5 | multis autem modis habentibus difficultatem | Tertio obiicit ad partem contrariam | Objections to substances besides the sensible
                P 3.7.5 | 3.7.5 | - | Et primo ad ostendendum quod non sunt species separatae a sensibilibus | Objections to species separate from sensible things
                P 3.7.5 | 3.7.8 | amplius autem siquis praeter species | Secundo ad ostendendum quod non sunt mathematica separata | Objections to separate mathematicals
                  P 3.7.8 | 3.7.8 | - | Et primo contra illos, qui ponebant mathematica media, et a sensibilibus separata | Objections to intermediate mathematicals separate from sensible things
                    P 3.7.8 | 3.7.8 | - | Primo ponit rationes contra primam opinionem | Arguments against intermediate separate mathematicals
                      A 3.7.8 | 3.7.8 | - | Contra primum obiicit tribus viis | First way
                      A 3.7.11 | 3.7.11 | dubitabit autem | secunda via talis est | Second way
                      A 3.7.12 | 3.7.12 | similiter autem | tertiam viam ponit | Third way
                    P 3.7.8 | 3.7.14 | at vero nec sensibilium | secundo obiicit pro ea | Argument for intermediate separate mathematicals
                  P 3.7.8 | 3.7.15 | sunt autem et aliqui qui dicunt | Secundo contra illos, qui ponebant mathematica, sed in sensibilibus esse | Objections to mathematicals existing in sensible things
                    P 3.7.15 | 3.7.15 | - | Primo ponit intentum | The opinion of mathematicals in sensible things
                    P 3.7.15 | 3.7.16 | non enim in talibus | Secundo inducit rationes ad propositum | Arguments against mathematicals in sensible things
                      A 3.7.16 | 3.7.16 | - | inducit quatuor rationes contra praedictam positionem | First argument
                      A 3.7.17 | 3.7.17 | amplius autem | Secundam rationem ponit | Second argument
                      A 3.7.18 | 3.7.18 | et non esse | Tertiam rationem ponit | Third argument
                      A 3.7.19 | 3.7.19 | totaliter autem | Quartam rationem ponit | Fourth argument
            B 3.4.1 | 3.8.1 | et de principiis utrum oporteat genera et elementa | In tertia parte de quaestionibus pertinentibus ad principia substantiarum | Disputation of the questions about the principles of substances
              B 3.8.1 | 3.8.1 | - | In prima disputat de quaestionibus, quibus quaerebatur quae sunt principia | Which things are principles
                B 3.8.1 | 3.8.1 | - | Primo utrum universalia sint principia | Whether universals are principles
                  P 3.8.1 | 3.8.1 | - | quarum prima est, utrum genera sint principia | Whether the genera are principles
                    P 3.8.1 | 3.8.1 | - | Primo movet quaestionem | The question of the genera raised
                    P 3.8.1 | 3.8.2 | ut vocis elementa | Secundo disputat | Disputation whether the genera are principles
                      P 3.8.2 | 3.8.2 | - | Primo ostendit, quod ea, ex quibus primis aliquid componitur, sint principia et elementa | The first components as principles and elements
                        A 3.8.2 | 3.8.2 | - | Circa primum primo ponit tres rationes | First argument
                        A 3.8.3 | 3.8.3 | amplius autem | Secundam rationem ponit | Second argument
                        A 3.8.4 | 3.8.4 | adhuc autem | Tertiam rationem ponit | Third argument
                      P 3.8.2 | 3.8.5 | inquantum autem cognoscimus unumquodque | Secundo obiicit ad partem contrariam | Arguments for the genera as principles
                        A 3.8.5 | 3.8.5 | - | et ponit tres rationes | First argument
                        A 3.8.6 | 3.8.6 | et si est | Secundam rationem ponit | Second argument
                        A 3.8.7 | 3.8.7 | videntur autem | Tertiam rationem ponit | Third argument
                      P 3.8.2 | 3.8.8 | at vero nec utrobique | Tertio excludit quamdam responsionem | Exclusion of the reply that both are principles
                  P 3.8.1 | 3.8.9 | ad hoc autem si maxime principia sunt genera | secunda, quae genera | Which genera are principles, the first or the last
                    P 3.8.9 | 3.8.9 | - | Et primo movet eam | The question of the first and last genera raised
                    P 3.8.9 | 3.8.10 | nam siquidem universalia | Secundo ad eam rationes inducit | Arguments on which genera are principles
                      P 3.8.10 | 3.8.10 | - | Primo enim inducit rationes ad ostendendum quod prima genera non possunt esse principia | Arguments that the first genera cannot be principles
                        A 3.8.10 | 3.8.10 | - | Circa primum ponit tres rationes | First argument
                        A 3.8.12 | 3.8.12 | amplius autem | secundam rationem ponit | Second argument
                        A 3.8.13 | 3.8.13 | - | Praeterea | Third argument | "Praeterea" (3.8.13) read as the third of the three
                      P 3.8.10 | 3.8.14 | at vero et si magis | Secundo inducit rationes ad ostendendum, quod species ultimae magis debent dici principia | Arguments that the last species are more principles than the genera
                        A 3.8.14 | 3.8.14 | - | et ponit tres rationes | First argument
                        A 3.8.15 | 3.8.15 | amplius in quibus | secundam rationem ponit | Second argument
                        A 3.8.17 | 3.8.17 | amplius autem | tertiam rationem ponit | Third argument
                      P 3.8.10 | 3.8.19 | iterum autem | Tertio obiicit ad propositum | Argument to the contrary: the first genera as most of all principles
                B 3.8.1 | 3.9.1 | est autem habita de his disputatio | Secundo utrum sint aliqua principia a materia separata | Whether any principles are separate from matter
                  P 3.9.1 | 3.9.1 | - | quarum prima est, an universalia sint separata a singularibus | Whether universals are separate from singulars
                    P 3.9.1 | 3.9.1 | - | Primo describit dubitationem | The difficulty described
                    P 3.9.1 | 3.9.2 | nam si non est | Secundo obiicit ad unam partem | Argument that universals are separate from singulars
                    P 3.9.1 | 3.9.3 | at vero | Tertio obiicit ad partem aliam | Argument that universals are not separate from singulars
                  P 3.9.1 | 3.9.4 | amplius autem si quam maxime | Secunda est, an sit aliquid formale separatum ab his quae sunt composita ex materia et forma | Whether anything formal is separate from composites of matter and form
                    P 3.9.4 | 3.9.4 | - | Primo movet quaestionem | The question of a separate form raised
                    P 3.9.4 | 3.9.5 | si igitur | Secundo prosequitur eam | The question of a separate form pursued
                      P 3.9.5 | 3.9.5 | - | Primo obiicit contra hoc, quod poni posset nihil separatum esse ab his quae sunt composita ex materia et forma | Objections to the view that nothing is separate from composites
                        P 3.9.5 | 3.9.5 | - | Primo quidem ex hoc, quod ea quae sunt composita ex materia et forma sunt sensibilia | Objection from composites as sensible
                        P 3.9.6 | 3.9.6 | amplius autem | secundo obiicit ex hoc quod composita ex materia et forma sunt mobilia | Objection from composites as mobile
                          P 3.9.7 | 3.9.7 | - | et primo ex parte materiae | Unfitness of there being nothing eternal, shown from matter
                          P 3.9.7 | 3.9.8 | amplius autem cum sit | Secundo ex parte formae | Unfitness of there being nothing eternal, shown from form
                            A 3.9.8 | 3.9.8 | - | et ponit duas rationes | First argument
                            A 3.9.10 | 3.9.10 | amplius autem | secundam rationem ponit | Second argument
                      P 3.9.5 | 3.9.11 | sed si hoc | Secundo obiicit ad oppositum | Objection to the opposite: where a separate form is to be posited
              B 3.8.1 | 3.10.1 | adhuc autem utrum substantia | Secundo de quaestionibus quibus quaerebatur qualia sint principia | What kind the principles are
                B 3.10.1 | 3.10.1 | - | Et primo inquirit de unitate et multitudine ipsorum | Unity and multitude of the principles
                  B 3.10.1 | 3.10.1 | - | Primo inquirit qualiter principia se habeant ad unitatem | How the principles stand to unity
                    P 3.10.1 | 3.10.1 | - | Primo inquirit specialiter de principio formali, utrum sit unum omnium existentium in una specie | Whether the formal principle is one for all things in one species
                      P 3.10.1 | 3.10.1 | - | Primo movet dubitationem | The difficulty of one form raised
                      P 3.10.1 | 3.10.2 | sed impossibile est | Secundo obiicit ad quaestionem | Arguments that there is not one form for all in one species
                        A 3.10.2 | 3.10.2 | - | et hoc duabus rationibus | First argument
                        A 3.10.3 | 3.10.3 | simul autem | hic ponit secundam rationem | Second argument
                    P 3.10.1 | 3.10.5 | amplius autem | Secundo inquirit idem de omnibus generaliter principiis | Whether all principles are the same in number
                      P 3.10.5 | 3.10.5 | - | Primo ponit rationes ad ostendendum, quod sint eadem numero | Arguments that the principles are the same in number
                        A 3.10.6 | 3.10.6 | - | Et inducit primam rationem | First argument
                        A 3.10.7 | 3.10.7 | - | Secunda ratio talis est | Second argument
                        A 3.10.8 | 3.10.8 | - | Tertia ratio est | Third argument
                      P 3.10.5 | 3.10.9 | at vero | Secundo ad oppositum | Argument that the principles are not the same in number
                    P 3.10.1 | 3.11.1 | non minor autem | Tertio inquirit, utrum eadem sint principia aut diversa corruptibilium et incorruptibilium | Whether corruptible and incorruptible things have the same principles
                      P 3.11.1 | 3.11.1 | - | Primo proponit quaestionem | The question of corruptible and incorruptible principles raised
                      P 3.11.1 | 3.11.2 | nam si eadem | Secundo inducit rationem ad ostendendum quod non sunt eadem principia corruptibilium et incorruptibilium | Argument that corruptible and incorruptible things have not the same principles
                        P 3.11.2 | 3.11.2 | - | Primo ponit rationem | The argument stated
                        P 3.11.2 | 3.11.3 | qui quidem | Secundo improbat solutionem positae rationis, quam poetae theologi adhibebant | Refutation of the theological poets' solution
                          P 3.11.3 | 3.11.3 | - | Et primo ponit eorum solutionem | The theological poets' solution
                          P 3.11.3 | 3.11.5 | palam quod haec omnia sibi nota dicentes | Secundo obiicit contra praedictam positionem | Objection to the theological poets' solution
                          P 3.11.3 | 3.11.6 | sed de fabulose | Tertio se excusat a diligentiori improbatione huius positionis | Excuse from a closer refutation of the fables
                        P 3.11.2 | 3.11.7 | a dicentibus | Tertio excludit solutionem quam adhibebant quidam philosophi naturales | Refutation of the natural philosophers' solution
                          P 3.11.7 | 3.11.7 | - | Primo recitat rationem | The argument restated against those who teach by demonstration
                          P 3.11.7 | 3.11.8 | etenim quam existimabit | Secundo ponit responsionem | Empedocles's reply: hate as the cause of corruption
                          P 3.11.7 | 3.11.9 | videbitur autem | Tertio improbat ipsam | Refutation of Empedocles's reply
                            P 3.11.9 | 3.11.9 | - | Primo quidem ostendendo, quod ratio ab eo assignata non convenit suae positioni | Empedocles's reply as inconsistent with his position
                              P 3.11.9 | 3.11.9 | - | Primo ostendit suam rationem non convenire aliis eius positionibus ex parte odii | Inconsistency on the side of hate
                              P 3.11.9 | 3.11.11 | propter quod | Secundo ex parte ipsius Dei | Inconsistency on the side of God
                              P 3.11.9 | 3.11.12 | similiter autem nec amor | Tertio ex parte amoris | Inconsistency on the side of love
                            P 3.11.9 | 3.11.13 | similiter quoque ipsius transmutationis | Secundo ostendendo, quod non est sufficiens | Empedocles's reply as insufficient
                            P 3.11.9 | 3.11.16 | attamen tantum solum dicit | Tertio ostendendo quod non est ad propositum | Empedocles's reply as beside the point
                      P 3.11.1 | 3.11.18 | si vero diversa | Tertio inducit rationes ad ostendendum quod non sunt diversa | Arguments that corruptible and incorruptible things have not diverse principles
                        A 3.11.18 | 3.11.18 | - | obiicit ad contrariam partem per duas rationes | First argument
                        A 3.11.21 | 3.11.21 | amplius autem | secundam rationem ad principale propositum ponit | Second argument
                  B 3.10.1 | 3.12.1 | omnium autem | Secundo qualiter ipsum unum se habeat ad rationem principii | How the one stands to being a principle
                    B 3.12.1 | 3.12.1 | - | Primo inquirit, an ipsum unum sit principium | Whether the one itself is a principle
                      P 3.12.1 | 3.12.1 | - | Primo movet dubitationem | The difficulty of the one raised
                      P 3.12.1 | 3.12.2 | hi namque illo modo | Secundo ponit opiniones ad utramque partem | Opinions on either side: Plato and the Pythagoreans, and the natural philosophers
                      P 3.12.1 | 3.12.3 | accidit autem si quidem | Tertio ponit rationes ad utramque partem | Arguments on either side
                        P 3.12.3 | 3.12.3 | - | Et primo ponit rationes pro opinione Platonis et Pythagorae | Arguments for Plato's and Pythagoras's opinion
                        P 3.12.3 | 3.12.6 | at vero si erit | Secundo ponit rationes in contrarium pro opinione naturalium | Arguments to the contrary, for the natural philosophers' opinion
                          P 3.12.6 | 3.12.6 | - | Est ergo prima ratio talis | First argument: from Parmenides's reasoning
                            P 3.12.6 | 3.12.6 | - | Primo ponit rationem | The first argument stated
                            P 3.12.6 | 3.12.7 | utrobique vero difficile | Secundo ostendit quomodo ex ratione inducta quaestio redditur difficilis | Difficulty the first argument raises for either opinion
                          P 3.12.6 | 3.12.9 | amplius si indivisibile | quarum secunda incipit ibi, amplius si indivisibile | Second argument: from Zeno's supposition about the indivisible
                            P 3.12.9 | 3.12.9 | - | Primo ponit rationem | The second argument stated
                            P 3.12.9 | 3.12.11 | sed quoniam | Secundo solvit eam | Solution to the second argument
                            P 3.12.9 | 3.12.12 | sed quomodo ex uno | Tertio ostendit adhuc difficultatem remanere | Difficulties still remaining for the Platonists
                              A 3.12.12 | 3.12.12 | - | Et inducit duas difficultates | First difficulty
                              A 3.12.13 | 3.12.13 | at vero | Secundam difficultatem ponit | Second difficulty
                    B 3.12.1 | 3.13.1 | horum autem habita dubitatio | Secundo inquirit an numeri, qui ex uno oriuntur vel consequuntur, sint principia rerum | Whether numbers and magnitudes are substances of things
                      P 3.13.1 | 3.13.1 | - | Primo movet dubitationem | The difficulty of numbers and magnitudes raised
                      P 3.13.1 | 3.13.2 | nam si non sunt | Secundo obiicit pro una parte | Arguments that numbers and magnitudes are substances
                        P 3.13.2 | 3.13.2 | - | Primo obiicit ad ostendendum quod praedicta sunt substantiae rerum | The arguments that body and its limits are substances
                          P 3.13.2 | 3.13.2 | - | Primo enim obiicit ad ostendendum quod corpus sit substantia rerum | Body as substance of things
                          P 3.13.2 | 3.13.3 | at vero corpus | Secundo quod multo magis alia | Surface, line, and point as more substance than body
                        P 3.13.2 | 3.13.5 | propter quod multi | Secundo ostendit quomodo philosophi praecedentes secuti fuerunt rationes primas | Earlier philosophers as following these arguments
                      P 3.13.1 | 3.13.6 | at vero si hoc quidem confessum est | Tertio obiicit ad contraria | Arguments that numbers and magnitudes are not substances
                        A 3.13.6 | 3.13.6 | - | et ponit quatuor rationes | First argument
                        A 3.13.7 | 3.13.7 | amplius autem | Secundam rationem ponit | Second argument
                        A 3.13.8 | 3.13.8 | adhuc autem | Tertiam rationem ponit | Third argument
                        A 3.13.9 | 3.13.9 | nam cum | Quartam rationem ponit | Fourth argument | Aquinas divides the fourth argument (the argument; a likeness at "similiter autem se habet"); kept as one listed member
                    B 3.12.1 | 3.14.1 | omnino vero dubitabit aliquis | Tertio inquirit utrum species, quae sunt quaedam unitates separatae, sint principia | Whether the species are principles besides the mathematicals
                      P 3.14.1 | 3.14.1 | - | Primo movet dubitationem | The difficulty of the species raised
                      P 3.14.1 | 3.14.2 | nam si ideo | Secundo inducit rationem ad unam partem | Argument for positing the species
                      P 3.14.1 | 3.14.4 | at vero si ponimus | Tertio obiicit ad partem contrariam | Argument against positing the species
                B 3.10.1 | 3.15.1 | his autem affine est quaerere | Secundo inquirit, utrum sint in potentia vel in actu | Whether the principles are in potency or in act
                  P 3.15.1 | 3.15.1 | - | Primo movet dubitationem | The difficulty of potency and act raised
                  P 3.15.1 | 3.15.2 | nam si aliter | Secundo obiicit ad unam partem | Argument that the principles are in potency
                  P 3.15.1 | 3.15.3 | si vero potestate | Tertio obiicit in contrarium | Argument that the principles are not in potency
                B 3.10.1 | 3.15.5 | et utrum universalia sint | Tertio utrum principia sint universalia vel singularia | Whether the principles are universal or singular
                  P 3.15.5 | 3.15.5 | - | Primo proponit dubitationem | The difficulty of universal and singular raised
                  P 3.15.5 | 3.15.6 | nam si universalia | Secundo obiicit ad unam partem | Argument that the principles are not universal
                  P 3.15.5 | 3.15.9 | si autem non universalia | Tertio obiicit ad aliam | Argument that the principles are universal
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
        parent = stack[-1] if stack else 'W'
        if kind == 'A':
            k = counts.get((parent, 'a'), 0) + 1
            counts[(parent, 'a')] = k
            nid = f'{parent}.a{k}'
        else:
            n = counts.get(parent, -1 if parent == 'W' else 0) + 1
            counts[parent] = n
            nid = f'{TAG}{n}' if parent == 'W' else f'{parent}.{n}'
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
    (HERE / 'Meta-1.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(len(out), 'nodes')


if __name__ == '__main__':
    main()
