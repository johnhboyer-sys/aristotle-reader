"""Build out/Meta-4.json (Aquinas on the Metaphysics, Books X-XII) from the outline below.

python3 -I out/Meta-4.py   (from sources/aquinas-divisions)

Outline: one node a line, indented two spaces a level (indent gives the parent); fields split by " | ":
  KIND said | first | ibi | la | en [| unsure]
KIND: B broad part, P part, A listed member; a top-level line names its parent after "@" (a node of
Meta-3: M3:0.1 for Book X, M3:0 for Books XI-XII). ibi "-" = null. Ids: top level M4:1, M4:2;
children .1, .2 ...; listed members .a1, .a2 ...; lectio is read from `first`.
"""
import json
import re
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
TAG = 'M4:'

OUTLINE = r"""
B@M3:0.1 7.1.1 | 10.1.1 | unum quia multis dicitur | In secunda de uno et de his quae consequuntur ad unum | The one, and what follows on the one
  B 10.1.1 | 10.1.1 | - | In prima determinat de uno secundum se | The one in itself
    B 10.1.1 | 10.1.1 | - | In prima ostendit quot modis unum dicitur | The ways the one is said
      P 10.1.1 | 10.1.2 | - | In prima determinat quot modis dicitur unum | The modes of the one
        P 10.1.1 | 10.1.2 | - | Primo ponit duos modos unius | Two modes of the one: the continuous and the whole
          A 10.1.2 | 10.1.2 | - | Circa primum primo ponit primum modum dicendi unum | First mode
          A 10.1.6 | 10.1.6 | amplius tale | Secundo cum dicit amplius tale ponit secundum modum | Second mode
        P 10.1.1 | 10.1.8 | tale vero | Secundo ostendit rationem unitatis in his duobus modis | The reason of unity in these two modes: one motion
        P 10.1.1 | 10.1.10 | haec autem | Tertio ponit alios duos modos unius | Two further modes of the one, by one notion: the singular and the universal
      P 10.1.1 | 10.1.13 | dicitur quidem igitur unum | In secunda reducit omnes illos ad rationem unam | The modes of the one reduced to one notion: the indivisible
      P 10.1.1 | 10.1.14 | oportet enim intelligere | In tertia ostendit quot modis unum praedicatur de his de quibus dicitur | How the one is predicated of the things called one
    B 10.1.1 | 10.2.1 | maxime vero in eo quod est metrum esse | In secunda determinat quamdam proprietatem eius | Measure, a property of the one
      B 10.2.1 | 10.2.1 | - | In prima ostendit, quomodo uni competit ratio mensurae, et aliis generibus accidentium | The one as measure in quantity and in the other genera of accidents
        P 10.2.1 | 10.2.2 | - | Primo ostendit in quo genere primo inveniatur unum habens rationem mensurae | The genus where the one as measure is first found, and its derivation to the others
          P 10.2.1 | 10.2.2 | - | Primo ostendit ubi primo sit unum rationem mensurae habens, et quomodo exinde ad alia fiat derivatio | Where measure first is, and how it is derived to the others
            P 10.2.1 | 10.2.2 | - | Primo ostendit quomodo unum quod est mensura inveniatur in quantitate, et exinde ad alia genera derivetur | Measure first in quantity, then in the other genera
            P 10.2.1 | 10.2.3 | et quo primo cognoscitur | Secundo in qua specie quantitatis est primo | Measure first in number, among the species of quantity
            P 10.2.1 | 10.2.4 | hinc autem et in aliis | Tertio quomodo derivetur in alias species quantitatis | Derivation of measure to the other species of quantity
              P 10.2.4 | 10.2.4 | - | Primo ostendit ad quas species quantitatis derivetur | The species of quantity to which measure is derived
              P 10.2.8 | 10.2.8 | in omnibus | Deinde cum dicit in omnibus ostendit qualiter a numero derivetur ratio mensurae ad alia | How measure is derived from number to the others
                P 10.2.8 | 10.2.8 | - | Et primo hoc manifestat simul in dimensionibus et ponderibus | Derivation of measure in dimensions and weights
                P 10.2.8 | 10.2.11 | et motum simplici motu | Secundo in velocitate motuum | Derivation of measure in the speed of motions
          P 10.2.1 | 10.2.14 | non semper autem numero unum | Secundo ponit quaedam consideranda circa mensuras | Points to consider about measures
            A 10.2.14 | 10.2.14 | - | Et est primum | First point
            A 10.2.18 | 10.2.18 | semper autem | ponit secundum quod considerandum est circa mensuram | Second point
        P 10.2.1 | 10.2.20 | et scientiam autem rerum metrum | Secundo ponit quomodo derivetur ad alia secundum quamdam similitudinem | Measure transferred by likeness to knowledge and sense
      B 10.2.1 | 10.3.1 | secundum substantiam vero et naturam | In secunda vero ostendit quomodo unum habens rationem mensurae inveniatur in substantia | The one as measure in substance
        P 10.3.1 | 10.3.1 | - | In prima movet quaestionem et ponit opiniones diversas | The question whether the one is a substance, and the diverse opinions
        P 10.3.1 | 10.3.3 | si itaque nullum | In secunda autem determinat veritatem, ostendendo quod unum et ens non sunt substantia eorum de quibus dicuntur | The truth: the one and being not the substance of the things they are said of
          P 10.3.3 | 10.3.3 | - | Primo ratione | Proof by reason that the one is not a substance
          P 10.3.3 | 10.3.7 | adhuc autem similiter | Secundo similitudine | Proof by likeness with the other genera that the one is not a substance
        P 10.3.1 | 10.3.14 | quia vero idem significant | In tertia comparat unum ad ens | The one compared with being: the same in what they signify
          A 10.3.15 | 10.3.15 | - | Quarum prima est | First reason
          A 10.3.16 | 10.3.16 | - | Secundo, quia cum dicitur unus homo | Second reason
          A 10.3.17 | 10.3.17 | - | Tertia ratio est | Third reason
  B 10.1.1 | 10.4.1 | opponuntur autem unum et multa | In secunda per comparationem ad multa | The one compared with the many
    B 10.4.1 | 10.4.1 | - | In prima determinat de uno et multitudine, et de his quae ad ea consequuntur | The one and the many, and what follows on them
      P 10.4.1 | 10.4.1 | - | In prima ostendit quomodo unum opponitur multitudini | How the one is opposed to the many
        P 10.4.1 | 10.4.1 | - | Primo ostendit secundum quid accipienda sit oppositio quae est inter unum et multa | What the opposition of the one and the many is taken from: the indivisible and the divisible
        P 10.4.3 | 10.4.3 | quoniam ergo | Secundo ibi, quoniam ergo ostendit ad quod genus oppositionis praedictus modus oppositionis reducatur | The kind of opposition of the one and the many: contraries
        P 10.4.6 | 10.4.6 | dicitur autem | Tertio ibi, dicitur autem. Respondet tacitae quaestioni | Reply to a tacit question: the one named and known from its contrary
      P 10.4.1 | 10.4.16 | est autem unius | In secunda determinat de his quae consequuntur ad unum et multitudinem | What follows on the one and the many
        P 10.4.16 | 10.4.16 | - | Primo ponit ea quae consequuntur unum et multa | The things that follow: same, like, and equal, and their contraries
        P 10.4.18 | 10.4.18 | dicto vero | ostendit quot modis dicantur praedicta | The ways these are said
          P 10.4.18 | 10.4.18 | - | Primo distinguit modos eorum, quae consequuntur ad unum | The ways of what follows on the one
            P 10.4.18 | 10.4.19 | - | Primo ostendit quot modis dicitur idem | The ways same is said
              A 10.4.20 | 10.4.20 | - | uno modo dicitur idem secundum numerum | First way
              A 10.4.21 | 10.4.21 | - | Alio modo dicitur idem | Second way
              A 10.4.22 | 10.4.22 | - | Tertio modo dicitur idem | Third way
            P 10.4.18 | 10.4.26 | similia vero, si non sunt | Secundo quot modis dicitur simile | The ways like is said
              A 10.4.26 | 10.4.26 | - | quorum primus respondet tertio modo eius, quod dicitur idem | First way
              A 10.4.30 | 10.4.30 | - | Secundus modus est | Second way
              A 10.4.31 | 10.4.31 | - | Tertius modus est | Third way
              A 10.4.32 | 10.4.32 | - | Quartus modus est | Fourth way
          P 10.4.18 | 10.4.33 | quare palam quod diversum et dissimile | Secundo distinguit modos eorum quae consequuntur pluralitatem | The ways of what follows on plurality
            P 10.4.33 | 10.4.33 | - | Et primo de dissimili et de diverso | The ways of unlike and diverse
            P 10.4.33 | 10.4.37 | differentia vero et diversitas | Secundo de differenti | Different, and how it differs from diverse
    B 10.4.1 | 10.5.1 | quoniam autem differre contingit abinvicem | In secunda determinat de contrarietate quae inter unum et multa invenitur | Contrariety between the one and the many
      B 10.5.1 | 10.5.1 | - | In primo ostendit quod contrarietas est differentia maxima | Contrariety as the greatest difference
        B 10.5.1 | 10.5.1 | - | In prima determinat de contrariis | Contraries
          B 10.5.1 | 10.5.1 | - | In prima ostendit naturam contrarietatis | The nature of contrariety
            B 10.5.1 | 10.5.1 | - | In prima ostendit quid sit contrarietas | What contrariety is
              P 10.5.1 | 10.5.1 | - | Primo ostendit definitionem contrarietatis | The definition of contrariety
                P 10.5.1 | 10.5.1 | - | Primo ponit definitionem contrarietatis | The definition stated: contrariety the greatest difference
                  P 10.5.1 | 10.5.1 | - | Primo ostendit aliquam esse differentiam maximam | That there is a greatest difference
                  P 10.5.2 | 10.5.2 | et hanc | Secundo ibi, et hanc ostendit, quod contrarietas sit maxima differentia, per inductionem | Proof by induction that contrariety is the greatest difference
                P 10.5.1 | 10.5.5 | at vero maximum in unoquoque genere | Secundo ex definitione assignata quaedam corollaria concludit | Corollaries from the definition
                  A 10.5.5 | 10.5.5 | - | quorum primum est quod contrarietas sit perfecta differentia | First corollary
                  A 10.5.8 | 10.5.8 | - | Secundum corollarium ponit | Second corollary
              P 10.5.1 | 10.5.10 | necesse est alios terminos | Secundo ad definitionem assignatam reducit omnes alias definitiones, quae de contrariis assignantur | The other definitions of contraries reduced to this one
                A 10.5.10 | 10.5.10 | - | quarum prima est | First definition
                A 10.5.11 | 10.5.11 | - | Secunda definitio est | Second definition
                A 10.5.12 | 10.5.12 | - | Tertia definitio est | Third definition
                A 10.5.13 | 10.5.13 | - | Quarta definitio est | Fourth definition
            B 10.5.1 | 10.6.1 | prima vero contrarietas | In secunda determinat de contrarietate per comparationem ad alias species oppositionis | Contrariety compared with the other kinds of opposition
              P 10.6.1 | 10.6.1 | - | Primo proponit quod intendit | The proposition: privation and habit the first contrariety
                P 10.6.1 | 10.6.1 | - | Primo enim proponit quod principium contrarietatis est privatio et habitus | Privation and habit as the principle of contrariety
                P 10.6.4 | 10.6.4 | alia autem | secundo ostendit qualiter ab ista prima contrarietate, alia contraria deriventur | How the other contraries are derived from the first contrariety
              P 10.6.1 | 10.6.5 | si ergo opponuntur | Secundo manifestat quod supposuerat | Proof that the first contrariety is privation and habit
                P 10.6.5 | 10.6.5 | - | Primo per syllogismum | Proof by syllogism | 10.6.5 says "Circa primum duo facit" but the exposition counts a third ("restat tertio", 10.6.14); three children made
                  P 10.6.5 | 10.6.5 | - | Primo ostendit quod contrarietas non est contradictio | Contrariety as not contradiction
                  P 10.6.8 | 10.6.8 | privatio vero | ostendit qualiter se habeat privatio ad contradictionem | Privation compared with contradiction: how they agree and how they differ
                  P 10.6.14 | 10.6.14 | - | Si itaque restat tertio ostendendum, quod contrarietas sit privatio | Contrariety as privation
                    P 10.6.14 | 10.6.14 | - | Primo ostendit per syllogismum quod contrarietas sit privatio | Proof that every contrariety is a privation
                    P 10.6.15 | 10.6.15 | privatio vero | ostendit quod non omnis privatio est contrarietas | Not every privation a contrariety
                P 10.6.5 | 10.6.19 | palam autem et per inductionem | Secundo per inductionem | Proof by induction
                  P 10.6.19 | 10.6.19 | - | Primo inducendo in singulis contrariis | Induction in the single contraries
                    P 10.6.19 | 10.6.19 | - | Primo ostendit per inductionem quod contrarietas sit privatio | Each contrariety found to include privation
                    P 10.6.20 | 10.6.20 | differt autem | ostendit quod diversimode unum contrariorum est privatio alterius | One contrary the privation of the other in diverse ways
                  P 10.6.19 | 10.6.23 | sufficit autem et si prima | Secundo reducendo ad prima contraria | Reduction to the first contraries, the one and the many
          B 10.5.1 | 10.7.1 | quoniam autem unum uni contrarium est | In secunda movet quasdam dubitationes circa praedeterminata | Doubts about contraries
            B 10.7.1 | 10.7.1 | - | Primo movet dubitationes | The doubts raised: how the equal is opposed to the great and the small, and the one to the many
            B 10.7.1 | 10.7.2 | utrum enim semper in oppositione | Secundo prosequitur eas | The doubts pursued
              B 10.7.2 | 10.7.2 | - | et primo dubitationem aequalis ad magnum et parvum | The doubt about the opposition of the equal to the great and the small
                P 10.7.2 | 10.7.2 | - | Primo disputat quaestionem | Disputation of the question
                  P 10.7.2 | 10.7.2 | - | Primo obiicit ad ostendendum aequale esse contrarium magno et parvo | Arguments that the equal is contrary to the great and the small
                    A 10.7.2 | 10.7.2 | - | In prima quarum duo facit | First argument
                    A 10.7.4 | 10.7.4 | amplius | Secundam rationem ponit | Second argument
                    A 10.7.5 | 10.7.5 | et dubitatio | Tertiam rationem ponit | Third argument
                  P 10.7.2 | 10.7.6 | sed accidit unum | Secundo obiicit ad oppositum | Arguments that the equal is not contrary to the great and the small
                    A 10.7.6 | 10.7.6 | - | quarum prima talis est | First argument
                    A 10.7.7 | 10.7.7 | amplius aequale | Secundam rationem ponit | Second argument
                P 10.7.2 | 10.7.8 | restat igitur aut ut negationem opponi | Secundo veritatem determinat quaestionis | The truth of the question determined
                  P 10.7.8 | 10.7.8 | - | Primo ostendit aequale opponi magno et parvo, alio modo quam secundum contrarietatem | The equal opposed to the great and the small otherwise than as a contrary
                  P 10.7.11 | 10.7.11 | non autem | Secundo ibi, non autem ostendit determinate, quo genere opponatur aequale magno et parvo | The equal opposed to the great and the small as a privation
                  P 10.7.13 | 10.7.13 | quapropter et | Tertio concludendo ibi, quapropter et ostendit, quod aequale est medium magni et parvi | The equal as middle between the great and the small
                    P 10.7.13 | 10.7.13 | - | Primo concludit ex dictis propositum | Conclusion from the foregoing: the equal as middle
                    P 10.7.15 | 10.7.15 | quare non | excludit secundum praedicta quorumdam irrisionem | Removal of the ridicule of positing a middle between good and evil
              B 10.7.2 | 10.8.1 | similiter autem et de uno et de multis | Secundo prosequitur dubitationem de oppositione unius ad multa | The doubt about the opposition of the one to the many
                P 10.8.1 | 10.8.1 | - | Primo obiicit ad quaestionem | Arguments raising the doubt about the one and the many
                  P 10.8.1 | 10.8.1 | - | Primo assignat rationem dubitationis | The reason for the doubt
                  P 10.8.2 | 10.8.2 | nam unum | probat quod dixerat | Proof that the many, taken without distinction, cannot be opposed to the one
                    A 10.8.2 | 10.8.2 | - | quarum prima talis est | First argument
                    A 10.8.3 | 10.8.3 | - | Secunda ratio talis est | Second argument
                  P 10.8.4 | 10.8.4 | amplius si | ostendit hoc esse impossibile, scilicet quod unum sit paucum | The impossibility: the one as few
                P 10.8.1 | 10.8.6 | sed forsan multa dicuntur | Secundo determinat veritatem | The truth about the opposition of the one and the many
                  P 10.8.6 | 10.8.6 | - | Primo ostendit quod multum non eodem modo opponitur uni et pauco | Much not opposed in the same way to the one and to the few
                    P 10.8.6 | 10.8.6 | - | Primo solvit propositam dubitationem | Solution to the doubt: much and many said in two ways
                    P 10.8.6 | 10.8.10 | quapropter nec recte | Secundo ex dictis excludit quemdam errorem | Exclusion of Anaxagoras's error on things infinite in multitude and smallness
                  P 10.8.6 | 10.8.13 | opponitur itaque unum multis | Secundo ostendit qualiter multum opponitur uni | How the many is opposed to the one
                    P 10.8.13 | 10.8.13 | - | Primo ostendit quod unum opponitur multis relative | The one opposed to the many as a relative
                      P 10.8.13 | 10.8.13 | - | Circa primum tria facit. Primo ostendit quod unum opponitur multis relative | The opposition of the one and the many as of measure and measurable, relatives not of themselves
                      P 10.8.15 | 10.8.15 | unum vero | manifestat qualiter unum opponitur multis ut mensurabili | How the one is opposed to the many as measure to measurable
                      P 10.8.21 | 10.8.21 | similiter autem | manifestat similitudinem relationis scibilis ad scientiam et unius ad multa | Likeness of this relation to that of the knowable and knowledge
                    P 10.8.13 | 10.8.22 | pluralitas autem | Secundo ostendit, quod multitudo absoluta non opponitur pauco | Plurality absolutely taken not opposed to the few
        B 10.5.1 | 10.9.1 | quoniam vero contrariorum contingit | In secunda de mediis | Intermediates between contraries
          P 10.9.1 | 10.9.1 | - | Primo proponit de quo est intentio | The intention: intermediates as composed of contraries
          P 10.9.2 | 10.9.2 | omnia namque | prosequitur suam intentionem | The intention on intermediates pursued
            P 10.9.2 | 10.9.2 | - | Primo ostendit, quod media sunt in eodem genere cum contrariis | Intermediates in the same genus as the contraries
              A 10.9.3 | 10.9.3 | - | Primo quidem in sonis | First example
              A 10.9.3 | 10.9.3 | - | Secundo autem manifestat in coloribus | Second example
            P 10.9.2 | 10.9.5 | at vero media | Secundo ostendit, quod media sunt inter contraria tantum | Intermediates only between contraries
              P 10.9.5 | 10.9.5 | - | Primo ostendit quod media necesse est esse inter opposita | Intermediates between opposites
              P 10.9.5 | 10.9.6 | oppositorum vero | Secundo inter quae opposita, quia inter contraria | Intermediates between contraries alone among opposites
            P 10.9.2 | 10.9.8 | si vero sunt in eodem genere | Tertio vero ostendit, quod media componuntur ex contrariis | Intermediates as composed of contraries
              P 10.9.8 | 10.9.8 | - | Primo proponit quod intendit | The proposition: intermediates composed of contraries
              P 10.9.9 | 10.9.9 | nam erit | probat propositum | Proof that intermediates are composed of contraries
                P 10.9.9 | 10.9.9 | - | Primo ostendit quod contrariae species habent priora contraria ex quibus constituuntur | Contrary species as constituted from prior contraries
                P 10.9.12 | 10.9.12 | et reliqua | ostendit quod etiam mediae species habent priora media, ex quibus constituuntur | Intermediate species as constituted from prior intermediates
                P 10.9.13 | 10.9.13 | primae autem | ostendit, quod mediae differentiae ex differentiis contrariis componuntur | Intermediate differences as composed of the contrary differences
      B 10.5.1 | 10.10.1 | diversum autem specie ab aliquo | In secunda inquirit, utrum contraria differant genere, aut specie | Whether contraries differ in genus or in species
        B 10.10.1 | 10.10.1 | - | In prima ostendit quod differentia secundum speciem pertinet ad contrarietatem | Difference in species as belonging to contrariety
          P 10.10.1 | 10.10.1 | - | Primo ostendit quod differentia quae facit differre specie, est secundum se ipsius generis | The difference in species as dividing the genus itself
          P 10.10.1 | 10.10.9 | contrarietas igitur haec | Secundo ostendit quod hoc convenit contrarietati | This difference as contrariety
            P 10.10.9 | 10.10.9 | - | Et hoc primo manifestat ex inductione | This difference shown to be contrariety by induction
            P 10.10.11 | 10.10.11 | et quod | manifestat idem per rationem | This difference shown to be contrariety by reason
          P 10.10.1 | 10.10.13 | quare palam, quia ad id quod vocatur genus | Tertio concludit quoddam corollarium ex dictis | Corollary: no species the same as its genus in species, nor other in species
        B 10.10.1 | 10.11.1 | dubitabit autem aliquis quare femina | In secunda ostendit quomodo de quibusdam contrariis aliter est | Contraries otherwise related to difference in species
          B 10.11.1 | 10.11.1 | - | In prima ostendit quod sunt contraria, quae non faciunt differre secundum speciem | Contraries that do not make things differ in species
            P 10.11.1 | 10.11.1 | - | Primo movet dubitationem | The doubt why female does not differ in species from male
            P 10.11.1 | 10.11.5 | aut quia hoc quidem | Secundo solvit | Solution to the doubt about male and female
              P 10.11.5 | 10.11.5 | - | Primo solvit eam in generali | Solution in general: contrariety on the side of the form and of the matter
              P 10.11.5 | 10.11.8 | masculus vero et femina | Secundo adaptat generalem solutionem ad speciales terminos | The general solution applied to male and female
          B 10.11.1 | 10.12.1 | quoniam vero contraria diversa | In secunda ostendit quae sunt contraria quae faciunt genere differre | Contraries that make things differ in genus
            P 10.12.1 | 10.12.1 | - | Primo determinat veritatem | The truth: the corruptible and the incorruptible differ in genus
            P 10.12.1 | 10.12.4 | nunc ergo diximus | Secundo excludit quorumdam falsam opinionem | The opinion that the corruptible and the incorruptible need not differ in species, and its refutation
              P 10.12.4 | 10.12.4 | - | Primo proponit eam | The opinion stated
              P 10.12.4 | 10.12.5 | sed contrariorum | Secundo improbat | Refutation of the opinion
            P 10.12.1 | 10.12.9 | palam igitur quod non contingit | Tertio infert quoddam corollarium ex dictis | Corollary: no separate species, as the Platonists posited
B@M3:0 7.1.1 | 11.1.1 | - | In secunda de primis principiis entis | The first principles of being: the separate substances | 7.1.1 starts this part at Book XII (ibi, de substantia quidem); Book XI put here by 11.1.1, as the summary with which the treatment of separate substances begins
  B 11.1.1 | 11.1.1 | - | In prima recolligit ea quae praecedunt considerationem substantiae | Summary of what precedes the consideration of substance
    B 11.1.1 | 11.1.1 | - | Primo moverat dubitationes in tertio libro, quas in hoc primo recolligit | Summary of the doubts of Book III
      B 11.1.1 | 11.1.1 | - | Primo movet dubitationem circa considerationem huius scientiae | Doubts about the consideration of this science
        P 11.1.1 | 11.1.1 | - | Primo inquirit quomodo sit consideratio huius scientiae circa principia et substantias | Doubts how this science considers principles and substances
          P 11.1.1 | 11.1.1 | - | Primo dubitationes movet de consideratione huius scientiae circa principia | Doubts about this science's consideration of principles
            P 11.1.1 | 11.1.1 | - | Primo supponit considerationem huius scientiae esse circa principia | Wisdom supposed to be a science about principles
            P 11.1.2 | 11.1.2 | dubitabit autem | Secundo ibi, dubitabit autem movet quaestionem de consideratione huius scientiae quae sapientia dicitur, circa principia rerum | Whether one science considers all the principles of things
            P 11.1.5 | 11.1.5 | adhuc speculari | Tertio ibi, adhuc speculari movet dubitationem de consideratione huius scientiae circa principia demonstrationis | Whether this science considers the principles of demonstration
          P 11.1.1 | 11.1.7 | adhuc utrum omnium substantiarum | Secundo de consideratione huius scientiae circa substantias | Doubts about this science's consideration of substances
            A 11.1.7 | 11.1.7 | - | Primo utrum haec scientia consideret de omnibus substantiis | First question
            A 11.1.9 | 11.1.9 | adhuc utrum | Secundo ibi, adhuc utrum quaerit utrum demonstratio sit solum circa substantias | Second question
        P 11.1.1 | 11.1.11 | sed nec circa dicta a physicis | Secundo circa quae principia, et circa quas substantias | Doubts which principles and which substances this science considers
          P 11.1.11 | 11.1.11 | - | Et primo circa quas substantias sit consideratio huius scientiae | Questions which substances this science considers
            A 11.1.11 | 11.1.11 | - | Et prima quaestio pertinet ad causas substantiarum sensibilium | First question
            A 11.1.13 | 11.1.13 | totaliter autem | Secundo ibi, totaliter autem movet quaestionem | Second question
            A 11.1.15 | 11.1.15 | attamen dubitationem | movet tertiam dubitationem ex incidenti | Third question
            A 11.1.20 | 11.1.20 | totaliter autem | Quartam dubitationem ponit | Fourth question
          P 11.1.11 | 11.1.21 | dubitabit autem utique | Secundo circa quae principia | Questions which principles this science considers
            A 11.1.21 | 11.1.21 | - | Primo enim quaerit, utrum haec scientia sit circa principia, quae a quibusdam elementa dicuntur | First question
            A 11.1.23 | 11.1.23 | haec autem | Secundo ibi, haec autem movet secundam dubitationem | Second question
            A 11.1.26 | 11.1.26 | adhuc autem | Tertiam quaestionem ponit | Third question
      B 11.1.1 | 11.2.1 | adhuc unum oportet poni | In secunda circa res, de quibus in hac scientia determinatur | Doubts about the things this science determines
        P 11.2.1 | 11.2.1 | - | Et primo de substantiis | Doubts about substances
          A 11.2.1 | 11.2.1 | - | quarum prima est | First doubt
          A 11.2.3 | 11.2.3 | etenim | Secundam dubitationem ponit | Second doubt
        P 11.2.1 | 11.2.8 | adhuc autem siquidem est | Secundo de principiis | Doubts about principles
          P 11.2.8 | 11.2.8 | - | Et primo qualia sunt | What kind the principles are: whether one principle of corruptible and incorruptible things
          P 11.2.8 | 11.2.10 | si autem rursus aliquid | Secundo quae sunt | Which things the principles are
            P 11.2.10 | 11.2.10 | - | Et primo quaerit de opinione illorum, qui posuerunt principia unum et ens | The opinion that the one and being are principles
              A 11.2.11 | 11.2.11 | - | Sed ex eorum opinione consurgit duplex dubitatio. Quarum una est | First doubt
              A 11.2.12 | 11.2.12 | - | Adhuc autem secunda dubitatio quam ponit | Second doubt
            P 11.2.13 | 11.2.13 | si vero | Secundo ibi, si vero prosequitur aliam opinionem de principiis | The opinion that lines and surfaces are principles
            P 11.2.16 | 11.2.16 | exhibet autem | movet quaestionem de substantiis | Questions about substances as principles
              P 11.2.16 | 11.2.16 | - | Et primo quaerit utrum substantiae sint principia | Whether substances are principles
              P 11.2.18 | 11.2.18 | adhuc utrum | secundo quaerit, utrum sit aliquod principium praeter synolon | Whether there is a principle besides the composite
          P 11.2.8 | 11.2.20 | adhuc autem primum principium | Tertio quomodo se habeant adinvicem | How the principles stand to one another: the same in number or in species
    B 11.1.1 | 11.3.1 | quoniam autem philosophi scientia | quae et hic secundo loco recolligit | Summary of what belongs to the consideration of this science, from Book IV
      B 11.3.1 | 11.3.1 | - | In prima ostendit de quibus haec scientia considerat | What this science considers
        B 11.3.1 | 11.3.1 | - | In prima ostendit quod ad hanc scientiam pertinet considerare de omnibus entibus | All beings as considered by this science
          P 11.3.1 | 11.3.1 | - | Primo ostendit quod omnium est reductio aliqualiter ad unum | The reduction of all beings to one
            P 11.3.1 | 11.3.1 | - | Primo ostendit, quod necessarium est ad praesentem considerationem inquirere, utrum omnia reducantur aliqualiter ad unum | The need to inquire whether all things are reduced to one
            P 11.3.2 | 11.3.2 | - | Videtur itaque ostendit quod omnia reducuntur ad aliquid unum | Proof that all things are reduced to one
              P 11.3.2 | 11.3.2 | - | Primo ostendit propositum | The reduction of all to one shown
                P 11.3.2 | 11.3.2 | - | In prima ostendit quod omnium reductio est ad unum | That all are reduced to one
                  P 11.3.2 | 11.3.2 | - | Primo ostendit quod omnia entia reducuntur ad aliquod unum commune ens | All beings reduced to one common being
                  P 11.3.2 | 11.3.5 | quoniam autem contraria omnia | Secundo, quod omnes contrarietates reducuntur ad unam contrarietatem | All contrarieties reduced to one first contrariety
                P 11.3.2 | 11.3.6 | differt autem nihil | In secunda ostendit ad quod omnia reducantur | That to which all are reduced: being or the one
              P 11.3.2 | 11.3.7 | quoniam autem fiunt | Secundo manifestat quoddam quod poterat esse dubium | A doubt made clear: how contraries with a middle are said by privation
          P 11.3.1 | 11.3.9 | quemadmodum autem | Secundo ostendit quod de omnibus reductis ad unum est consideratio huius scientiae | All things reduced to one as considered by this science
            P 11.3.9 | 11.3.9 | - | Primo exemplo geometriae ostendit, quod ad unam scientiam pertinet considerare omnia quae reducuntur ad ens | Shown by the example of geometry
            P 11.3.11 | 11.3.11 | huic enim | Secundo ibi, huic enim ostendit cuius scientiae sit praedicta considerare | Which science considers these: first philosophy, not natural science or dialectic
            P 11.3.12 | 11.3.12 | quoniam autem | Tertio ibi, quoniam autem ex dictis infert conclusionem principaliter intentam | Conclusion: one science of things many and different in genus
        B 11.3.1 | 11.4.1 | quoniam autem | In secunda, quod ad hanc pertinet considerare de principiis demonstrativis | The principles of demonstration as considered by this science
          B 11.4.1 | 11.4.1 | - | In prima ostendit quod ad hanc scientiam pertinet considerare de his | Proof that the principles of demonstration belong to this science
            P 11.4.1 | 11.4.1 | - | Primo ostendit propositum ex consideratione scientiae mathematicae | Proof from mathematics
            P 11.4.1 | 11.4.4 | eodem autem | Secundo ex consideratione scientiae naturalis | Proof from natural science
          B 11.4.1 | 11.5.1 | est autem quoddam | In secunda determinat de quodam principio demonstrationis quod est inter alia primum | The first principle of demonstration
            B 11.5.2 | 11.5.2 | - | In prima determinat veritatem circa illud principium | The truth about the first principle
              P 11.5.2 | 11.5.2 | - | Primo dicit quod est quoddam principium demonstrativum in entibus circa quod non contingit mentiri | A principle about which one cannot be deceived: the same cannot be and not be
              P 11.5.3 | 11.5.3 | - | Et de talibus secundo dicit, quod de praedicto principio et similibus non potest esse simpliciter demonstratio | No demonstration of this principle _simpliciter_, but only against the man
            B 11.5.2 | 11.5.4 | ad dicentem autem | In secunda excludit errorem | Refutation of the error of those who deny the first principle
              B 11.5.4 | 11.5.4 | - | Primo disputat contra negantes hoc principium | Disputation against those who deny the first principle
                P 11.5.4 | 11.5.4 | - | Primo disputat contra negantes hoc principium simpliciter | Disputation against the deniers in general
                  P 11.5.4 | 11.5.4 | - | Primo ponit modum disputandi contra hunc errorem | The way of disputing against this error
                  P 11.5.5 | 11.5.5 | futuros itaque | Futuros itaque secundo procedit ad disputandum contra praedictum errorem | Arguments against the error
                    A 11.5.5 | 11.5.5 | - | Quarum prima est | First argument
                    A 11.5.8 | 11.5.8 | adhuc autem | Secundam rationem ponit | Second argument
                    A 11.5.9 | 11.5.9 | adhuc autem | Tertiam rationem ponit | Third argument
                P 11.5.4 | 11.5.11 | cito autem | Secundo descendit ad speciales opiniones | Disputation against particular opinions
                  P 11.5.11 | 11.5.12 | - | Et primo ad Heraclitum | Objections to Heraclitus's opinion
                    P 11.5.12 | 11.5.12 | - | Primo ergo inducit rationem contra primum | Objection to his first position: affirmation and negation true together
                    P 11.5.12 | 11.5.13 | adhuc autem | Secundo contra secundum | Objection to his second position: a middle between affirmation and negation
                  P 11.5.11 | 11.5.14 | simile autem | Secundo ad Protagoram | Objections to Protagoras's opinion that man is the measure of all things
              B 11.5.4 | 11.6.1 | solvetur autem | Secundo ostendit quomodo ad hanc opinionem possit responderi | How the opinion can be answered
                P 11.6.1 | 11.6.1 | - | In prima ostendit propositum | Removal of the opinion from the minds of its holders
                  P 11.6.1 | 11.6.1 | - | In prima ostendit quomodo praedicta ratio in aliquibus solvi possit | How the reasoning behind the opinion can be resolved
                    P 11.6.1 | 11.6.1 | - | Primo proponit modum quo praedicta ratio in aliquibus solvi possit | The way: to consider where the position took its beginning
                    P 11.6.2 | 11.6.2 | videtur enim | Secundo ibi, videtur enim assignat duplex principium praedictae positionis | The two beginnings of the position
                    P 11.6.3 | 11.6.3 | nihil enim | Tertio ibi, nihil enim manifestat quomodo ex praemissis duobus principiis dicta opinio sequatur, et quomodo solvatur | How the opinion follows from these two beginnings, and how it is resolved
                      P 11.6.3 | 11.6.3 | - | Et primo quomodo sequatur ex opinione naturalium physicorum | The opinion as following from the natural philosophers' teaching that nothing comes from non-being
                      P 11.6.3 | 11.6.5 | sed et similiter | Secundo quomodo sequatur dicta opinio ex eo quod creditur, quodcumque videtur esse verum | The opinion as following from the belief that whatever appears is true
                        P 11.6.5 | 11.6.5 | - | Et primo, removet hoc principium | Removal of this beginning
                        P 11.6.5 | 11.6.8 | totaliter autem | Et secundo causam eius | Removal of its cause: the change of sensible things
                          A 11.6.9 | 11.6.9 | - | Quarum prima talis est | First argument
                          A 11.6.10 | 11.6.10 | adhuc autem | Secundam rationem ponit | Second argument
                          A 11.6.11 | 11.6.11 | et si secundum | Tertiam rationem ponit | Third argument
                          A 11.6.13 | 11.6.13 | adhuc propter | Quartam rationem ponit | Fourth argument
                          A 11.6.14 | 11.6.14 | adhuc si | Quintam rationem ponit | Fifth argument
                  P 11.6.1 | 11.6.17 | ad habentes quidem igitur | In secunda ostendit in quibus possit solvi, et in quibus non | In whom the opinion can be removed, and in whom not
                P 11.6.1 | 11.6.19 | quare manifestum | In secunda inducit quaedam corollaria ex dictis | Corollaries from the first principle
                  A 11.6.19 | 11.6.19 | - | Quorum primum est | First corollary
                  A 11.6.21 | 11.6.21 | neque enim | Secundum corollarium ponit | Second corollary
                  A 11.6.22 | 11.6.22 | similiter autem | Tertium corollarium ponit | Third corollary
      B 11.3.1 | 11.7.1 | omnis autem scientia | In secunda comparat hanc scientiam ad alias | This science compared with the other sciences
        P 11.7.1 | 11.7.1 | - | Primo ostendit quid sit proprium particularium scientiarum | What is proper to the particular sciences
          P 11.7.1 | 11.7.1 | - | Dicit ergo primo, quod omnis scientia particularis quaerit aliqua principia et causas, circa proprium scibile | A particular science as about some determinate genus of being
          P 11.7.3 | 11.7.3 | dictarum autem | Secundo ibi, dictarum autem ponit aliud pertinens ad particulares scientias | A particular science as not demonstrating what a thing is
        P 11.7.1 | 11.7.6 | quoniam autem est quaedam | Secundo ostendit differentiam particularium scientiarum adinvicem | Difference of the particular sciences from one another
          P 11.7.6 | 11.7.6 | - | Et primo scientiae naturalis ad scientias operativas | Natural science as differing from the practical sciences
          P 11.7.6 | 11.7.10 | quoniam autem quod quid est | Secundo scientiae mathematicae ad naturalem | Mathematics as differing from natural science
        P 11.7.1 | 11.7.13 | quoniam autem est quaedam entis scientia | Tertio comparat istam ad alias | This science compared with the particular sciences
          P 11.7.13 | 11.7.13 | - | Primo comparat istam scientiam ad alias scientias particulares, quantum ad modum separationis | This science compared with the others as to the mode of separation
          P 11.7.13 | 11.7.19 | optimum quidem genus | Secundo quantum ad nobilitatem | This science compared with the others as to nobility
          P 11.7.13 | 11.7.20 | dubitabit autem | Tertio quantum ad universalitatem | This science compared with the others as to universality
    B 11.1.1 | 11.8.1 | quoniam autem simpliciter ens | Et de his in tertio loco hic recolligit | Summary of imperfect being: being per accidens, motion, and the infinite
      B 11.8.1 | 11.8.1 | - | Et primo de ente per accidens | Being per accidens
        P 11.8.1 | 11.8.1 | - | Primo ponit ea quae dicta sunt de ente per accidens | What was said of being per accidens
          P 11.8.1 | 11.8.1 | - | Primo dicit de quo est intentio | The intention: being per accidens
          P 11.8.2 | 11.8.2 | quod quidem | secundo prosequitur quod proposuit | The treatment of being per accidens pursued
            P 11.8.2 | 11.8.2 | - | Primo ostendit quod ad nullam scientiam pertinet considerare de ente per accidens | Being per accidens as belonging to no science
              P 11.8.2 | 11.8.2 | - | Primo ostendit quod nulla scientia considerat de ente per accidens | That no science considers being per accidens
                P 11.8.2 | 11.8.2 | - | Primo inducendo manifestat quod nulla scientia considerat de ente per accidens | Shown by induction from the sciences
                P 11.8.5 | 11.8.5 | neque inquantum | Secundo ibi, neque inquantum assignat causam quare nulla scientia considerat ea quae per accidens sunt | The cause: what is per accidens as more non-being than being
              P 11.8.2 | 11.8.9 | quod autem neque contingens | Secundo, quod nec considerare potest | That no science can consider being per accidens
                P 11.8.9 | 11.8.9 | - | Primo ex definitione de ente per accidens | Shown from the definition of being per accidens
                P 11.8.13 | 11.8.13 | quod autem | Secundo ibi, quod autem inducit, ad idem manifestandum, quod ens per accidens non habet causas et principia talia, qualia habet ens per se | Shown from its causes, unlike those of being per se
            P 11.8.2 | 11.8.16 | quod autem ut vere | Secundo removet huiusmodi ens, et ens quod significat veritatem propositionis, a consideratione huius scientiae | Being per accidens and being as true removed from this science
        P 11.8.1 | 11.8.17 | quod autem gratiae huius | Secundo ea quae dicta sunt de causa per accidens | What was said of the cause per accidens: fortune
          P 11.8.17 | 11.8.17 | - | Primo quid sit | What fortune is
          P 11.8.18 | 11.8.18 | propter quod | Secundo ibi, propter quod ostendit in quibus sit fortuna | In what things fortune is
          P 11.8.19 | 11.8.19 | causae autem | Tertio ibi, causae autem ostendit, quod fortuna est incerta | Fortune as uncertain
          P 11.8.20 | 11.8.20 | bona autem | Quarto ibi, bona autem ostendit qualiter fortuna dicitur bona vel mala | How fortune is called good or bad
          P 11.8.21 | 11.8.21 | quoniam autem | Quinto ibi, quoniam autem ostendit quod fortuna non est prima causa rerum | Fortune as not the first cause of things
      B 11.8.1 | 11.9.1 | est autem | Secundo de motu | Motion
        B 11.9.1 | 11.9.1 | - | In prima determinat de motu secundum se | Motion in itself
          P 11.9.1 | 11.9.1 | - | In prima ostendit quid sit motus | What motion is
            P 11.9.1 | 11.9.1 | - | Primo praemittit quaedam quasi necessaria ad definiendum motum | Premises needed for defining motion
              A 11.9.1 | 11.9.1 | - | Quorum primum est | First premise
              A 11.9.2 | 11.9.2 | - | Secundum est | Second premise
              A 11.9.3 | 11.9.3 | - | Tertium est | Third premise
              A 11.9.4 | 11.9.4 | - | Quartum est | Fourth premise
              A 11.9.5 | 11.9.5 | - | Ex his quatuor concludit quintum | Fifth, concluded from the four
            P 11.9.1 | 11.9.6 | diviso autem | Secundo distinguit ipsum | The definition of motion
              P 11.9.6 | 11.9.6 | - | Et primo ponit definitionem ipsam | The definition stated: the act of what is in potency, as such
              P 11.9.7 | 11.9.7 | quod autem | Secundo ibi, quod autem exponit positam definitionem | The definition explained
                P 11.9.7 | 11.9.7 | - | Primo exponit id quod ponitur in definitione ex parte subiecti motus | What the definition puts on the side of the subject of motion
                  P 11.9.7 | 11.9.7 | - | Primo exponit hanc particulam eius, quod est in potentia | The phrase "of what is in potency"
                  P 11.9.7 | 11.9.8 | dico autem inquantum | Secundo hanc, inquantum huiusmodi | The phrase "as such"
                P 11.9.7 | 11.9.9 | quod quidem enim est | Secundo id quod ponitur in definitione quasi genus motus | What the definition puts as the genus of motion: act
            P 11.9.1 | 11.9.11 | quod autem bene | Tertio probat definitionem bene esse assignatam | Proof that the definition of motion is well assigned
              P 11.9.11 | 11.9.11 | - | Et primo ponit probationem in generali | The proof in general
              P 11.9.12 | 11.9.12 | palam autem | Secundo ibi, palam autem ponit ea quae alii dixerunt de motu | Others' definitions of motion: otherness, inequality, non-being
              P 11.9.13 | 11.9.13 | quorum nullum | Tertio ibi, quorum nullum ostendit praedictas definitiones non esse convenientes | Others' definitions of motion shown unfitting
              P 11.9.14 | 11.9.14 | causa autem | Quarto ibi, causa autem ostendit quare praedicto modo definierunt motum | Why others defined motion so
              P 11.9.16 | 11.9.16 | cur autem | Quinto ibi, cur autem dicit causam, quare motus inter indeterminata ponatur | Why motion is placed among the indeterminate
          P 11.9.1 | 11.9.20 | et quod est in mobili | In secunda ostendit in quo sit | Where motion is
            P 11.9.20 | 11.9.20 | - | et primo ostendit quod in mobili | Motion as in the mobile
            P 11.9.21 | 11.9.21 | et motivi actus | Secundo ibi, et motivi actus ostendit qualiter se habeat motus ad movens | How motion stands to the mover: one act of both
            P 11.9.22 | 11.9.22 | et motivum | Tertio ibi, et motivum primum eorum duorum probat | Proof that motion is the act of the mover
            P 11.9.23 | 11.9.23 | sed est activum | Quarto ibi, sed est activum probat secundum propositorum | Proof that the act of mover and mobile is one motion
            P 11.9.24 | 11.9.24 | quemadmodum eadem | Quinto ibi, quemadmodum eadem manifestat hoc per exempla | The same shown by examples
        B 11.9.1 | 11.10.1 | infinitum autem | In secunda de infinito quod est quaedam passio motus et aliorum continuorum | The infinite, a property of motion and of continuous things
          P 11.10.1 | 11.10.1 | - | Primo distinguit quot modis dicitur infinitum | The ways the infinite is said
            P 11.10.1 | 11.10.1 | - | Primo ostendit quot modis dicitur infinitum in actu | The ways of the infinite in act
              A 11.10.2 | 11.10.2 | - | quorum primus est | First way
              A 11.10.3 | 11.10.3 | - | Secundo modo dicitur infinitum | Second way
              A 11.10.4 | 11.10.4 | - | Tertius modus est | Third way
              A 11.10.5 | 11.10.5 | - | Quartus modus est | Fourth way
            P 11.10.1 | 11.10.6 | adhuc autem appositione | Secundo quot modus dicitur infinitum in potentia | The ways of the infinite in potency
              A 11.10.6 | 11.10.6 | - | dicitur infinitum uno modo appositione | First way
              A 11.10.7 | 11.10.7 | - | Alius modus | Second way
              A 11.10.8 | 11.10.8 | - | Tertius modus contingit utrinque | Third way
          P 11.10.1 | 11.10.9 | separabile quidem | Secundo ostendit quod non est infinitum actu | Proof that there is no infinite in act
            P 11.10.9 | 11.10.9 | - | Primo ergo ostendit quod non est infinitum separatum | Proof that there is no separate infinite
              A 11.10.9 | 11.10.9 | - | Quarum prima est | First argument
              A 11.10.10 | 11.10.10 | adhuc quomodo | Secundam rationem ponit | Second argument
              A 11.10.11 | 11.10.11 | adhuc si | Tertiam rationem ponit | Third argument
            P 11.10.9 | 11.10.14 | quod autem in sensibilibus | Secundo, quod non est infinitum actu in sensibilibus | Proof that there is no infinite in act among sensible things
              P 11.10.14 | 11.10.14 | - | Et primo probat hoc per rationes probabiles | Proof by probable arguments
                P 11.10.14 | 11.10.14 | - | Dicit ergo primo, quod in sensibilibus non est corpus infinitum | No infinite body
                P 11.10.15 | 11.10.15 | neque numerus | Secundo ibi, neque numerus dicit quod in sensibilibus non est numerus infinitus | No infinite number
              P 11.10.14 | 11.10.17 | naturaliter autem | Secundo per rationes naturales | Proof by natural arguments
                P 11.10.17 | 11.10.17 | - | Et primo ex parte activi et passivi | Natural arguments from the active and the passive
                  P 11.10.18 | 11.10.18 | - | Et primo ostendit, quod corpus compositum non possit esse infinitum | No infinite composite body
                  P 11.10.22 | 11.10.22 | neque unum | Secundo ibi, neque unum ostendit, quod non potest esse aliquod corpus simplex infinitum | No infinite simple body
                P 11.10.17 | 11.10.26 | adhuc sensibile | Secundo ex parte loci et locati | Natural arguments from place and what is in place
                  A 11.10.26 | 11.10.26 | - | Circa quarum primam praemittit duo necessaria | First argument
                  A 11.10.37 | 11.10.37 | totaliter autem | secundam rationem ponit | Second argument
                  A 11.10.39 | 11.10.39 | adhuc omne | ponit tertiam rationem | Third argument
                  A 11.10.40 | 11.10.40 | totaliter autem | Quartam rationem ponit | Fourth argument
          P 11.10.1 | 11.10.41 | infinitum autem | Tertio quomodo infinitum invenitur in diversis | How the infinite is found in diverse things: magnitude, motion, and time
        B 11.9.1 | 11.11.1 | permutatur autem | In tertia determinat de divisione motus in suas species | The division of motion into its species
          B 11.11.1 | 11.11.1 | - | In prima dividit motum in suas partes | Motion divided into its parts
            B 11.11.1 | 11.11.1 | - | Prima dividitur in partes tres, secundum tres divisiones motus | First division: motion per accidens, by a part, and per se
              P 11.11.1 | 11.11.1 | - | Primo dividit motum ex parte mobilis | First division on the side of the mobile
                A 11.11.1 | 11.11.1 | - | tribus modis aliquid permutatur | First way
                A 11.11.2 | 11.11.2 | - | Secundo modo dicitur aliquid permutari | Second way
                A 11.11.3 | 11.11.3 | - | Tertio modo dicitur aliquid moveri | Third way
              P 11.11.1 | 11.11.4 | est autem aliquid | Secundo ex parte moventis | First division on the side of the mover
                A 11.11.4 | 11.11.4 | - | Uno modo movens secundum accidens | First way
                A 11.11.5 | 11.11.5 | - | Alio modo secundum partem | Second way
                A 11.11.6 | 11.11.6 | - | Tertio modo per se | Third way
            B 11.11.7 | 11.11.7 | est autem | ponit secundam divisionem motus, seu mutationis | Second division: change into generation, corruption, and motion
              P 11.11.7 | 11.11.7 | - | Primo praemittit quaedam quae sunt necessaria ad divisionem motus accipiendam | Premises: the five things in every change, and change divided by its terms
              P 11.11.7 | 11.11.9 | quae autem non secundum accidens | Secundo dividit motionem | Change per se divided into three by its terms
              P 11.11.7 | 11.11.12 | quae quidem igitur non ex subiecto | Tertio manifestat divisionem mutationis | The three changes made clear
                P 11.11.12 | 11.11.12 | - | Primo ostendit quod duae earum sunt generatio et corruptio | Two of the changes as generation and corruption
                P 11.11.12 | 11.11.14 | si itaque non ens | Secundo ostendit quod neutra earum est motus | Neither generation nor corruption a motion
                  P 11.11.14 | 11.11.14 | - | Et primo ostendit hoc de generatione | Generation as not a motion
                  P 11.11.14 | 11.11.20 | neque itaque corruptio motus | Secundo de corruptione | Corruption as not a motion
                P 11.11.12 | 11.11.21 | quoniam autem omnis motus | Tertio concludit quae mutatio dicatur motus | Conclusion: change from subject to subject as motion
            B 11.12.1 | 11.12.1 | - | hic subdividit alterum membrum divisionis, scilicet motum, secundum genera in quibus potest esse motus | Third division: motion by the genera in which it is
              P 11.12.1 | 11.12.1 | - | Primo ostendit in quibus generibus possit esse motus | The genera in which there can be motion
                P 11.12.1 | 11.12.1 | - | Primo proponit quod intendit | The proposition: motion in quality, quantity, and place
                P 11.12.1 | 11.12.3 | secundum substantiam autem | Secundo probat propositum | Proof that motion is in these genera alone
                  P 11.12.3 | 11.12.3 | - | Primo ostendit quod non sit motus in substantia | No motion in substance
                  P 11.12.3 | 11.12.10 | neque ad aliquid | Secundo quod non sit motus in ad aliquid | No motion in relation
                  P 11.12.3 | 11.12.11 | neque facientis et patientis | Tertio quod non est motus in agere et pati | No motion in action and passion
                    A 11.12.11 | 11.12.11 | - | quarum prima talis est | First argument
                    A 11.12.18 | 11.12.18 | et adhuc | secundam rationem ponit | Second argument
                    A 11.12.20 | 11.12.20 | adhuc eiusdem | tertiam rationem ponit | Third argument
                    A 11.12.22 | 11.12.22 | adhuc oportet | quartam rationem ponit | Fourth argument
                P 11.12.1 | 11.12.24 | quoniam autem neque | Tertio concludit principalem intentionem | Conclusion: motion only in quality, quantity, and place
              P 11.12.1 | 11.12.26 | immobile autem quod | Secundo ostendit quot modis dicitur immobile | The ways the immobile is said
                A 11.12.26 | 11.12.26 | - | quorum primus est | First way
                A 11.12.27 | 11.12.27 | - | Secundus modus est | Second way
                A 11.12.28 | 11.12.28 | - | Tertius modus est | Third way
          B 11.11.1 | 11.13.1 | simul secundum locum | In secunda manifestat concomitantia motum et partes eius | What accompanies motion and its parts
            P 11.13.1 | 11.13.1 | - | Et primo notificat ea | The terms defined: together, apart, touching, between, contrary in place, next, contiguous, continuous
            P 11.13.1 | 11.13.10 | quare palam | Secundo inducit quaedam corollaria ex dictis | Corollaries on the next, the contiguous, and the continuous
              A 11.13.10 | 11.13.10 | - | Quorum primum est | First corollary
              A 11.13.11 | 11.13.11 | - | Secundum corollarium est | Second corollary
              A 11.13.12 | 11.13.12 | - | Tertium corollarium est | Third corollary
  B 12.1.1 | 12.1.1 | - | intendit recolligere quae dicta sunt de ente simpliciter id est, de substantia, tam in septimo et in octavo huius, quam etiam in primo physicorum, et addere id quod deest ad complendam considerationem de substantiis | Summary and completion of the consideration of substance | 11.1.1 announces this as the second summary, "In secunda recolligit ea quae ad considerationem substantiae pertinent, ibi ... de substantia quidem theorica", ending it at XII.5
    B 12.1.1 | 12.1.1 | - | In prima ostendit quod ad istam scientiam pertinet considerare praecipue de substantia | Substance as the chief consideration of this science
      P 12.1.1 | 12.1.1 | - | Primo proponit quod intendit | The proposition: this science chiefly about substance
      P 12.1.2 | 12.1.2 | etenim et si | probat propositum quatuor modis | Proof that this science is chiefly about substance
        A 12.1.2 | 12.1.2 | - | Primo per hoc quod substantia est prior aliis entibus | First way
        A 12.1.4 | 12.1.4 | similiter autem | secundo modo probat idem | Second way
        A 12.1.7 | 12.1.7 | amplius nihil | tertio modo probat | Third way
        A 12.1.8 | 12.1.8 | testantur autem | quarto probat idem | Fourth way
    B 12.1.1 | 12.2.1 | substantiae vero tres | In secunda de substantia determinat | Determination of substance
      B 12.2.1 | 12.2.1 | - | In prima dividit substantiam | Division of substance: sensible corruptible, sensible eternal, and immobile
      B 12.2.1 | 12.2.5 | sensibilis vero substantia | In secunda de partibus divisionis determinat | The parts of the division determined
        B 12.2.5 | 12.2.5 | - | Et primo de substantia sensibili | Sensible substance
          B 12.2.5 | 12.2.5 | - | In prima inquirit principia substantiae sensibilis | The principles of sensible substance
            B 12.2.5 | 12.2.5 | - | Primo inquirit de materia | Matter
              P 12.2.5 | 12.2.5 | - | Primo determinat veritatem de materia | The truth about matter
                P 12.2.5 | 12.2.5 | - | Primo enim manifestat materiam esse in sensibilibus, et quale ens sit | Matter in sensible things
                  P 12.2.5 | 12.2.5 | - | Primo quod dictum est | Matter as in sensible things, and what kind of being it is
                    P 12.2.5 | 12.2.5 | - | Primo ostendit materiam esse in sensibilibus | Matter as in sensible things
                      A 12.2.6 | 12.2.6 | - | Primo quidem, quia unum contrariorum non transmutatur in alterum | First proof
                      A 12.2.7 | 12.2.7 | - | Alio modo probat idem | Second proof
                    P 12.2.5 | 12.2.8 | si itaque transmutationes | Secundo vero ostendit quale ens sit materia | What kind of being matter is
                  P 12.2.5 | 12.2.9 | quoniam autem duplex | Secundo solvit argumentum ex quo aliqui antiqui negaverunt generationem | Solution to the argument by which some ancients denied generation
                    P 12.2.9 | 12.2.9 | - | Primo solvit dubitationem | Solution: how a thing comes to be from being and from non-being
                    P 12.2.9 | 12.2.12 | et hoc est Anaxagorae | Secundo ostendit quomodo aliqui antiqui dixerunt simile praedictae solutioni | Ancient opinions that meant something like this solution
                P 12.2.5 | 12.2.13 | omnia vero materiam habent | Secundo, quomodo diversimode invenitur in diversis substantiis sensibilibus | Matter as found diversely in diverse sensible substances
              P 12.2.5 | 12.2.14 | dubitabit autem aliquis ex quo | Secundo solvit dubitationem | Solution to the doubt from what non-being generation comes
            B 12.2.5 | 12.3.1 | tres vero causae et tria principia | Secundo de forma | Form
              P 12.3.1 | 12.3.1 | - | Primo determinat de ea secundum se | Form in itself
                P 12.3.1 | 12.3.1 | - | Primo proponit formam esse principium | Form as a principle, with privation and matter
                P 12.3.2 | 12.3.2 | postea quia | Secundo ibi, postea quia ostendit, quod forma non generatur, sicut nec materia | Form, like matter, not generated
                P 12.3.4 | 12.3.4 | postea quia | Postea quia tertio dicit, quod res acquirunt formam ex agentibus similibus | Form acquired from like agents
              P 12.3.1 | 12.3.6 | substantiae autem tres sunt | Secundo per comparationem ad substantiam compositam | Form compared with the composite substance
                P 12.3.6 | 12.3.6 | - | Primo dividit substantiam in materiam et formam et compositum | Substance divided into matter, form, and composite
                P 12.3.7 | 12.3.7 | in quibusdam | Secundo ibi, in quibusdam dicit, quod in aliquibus formis manifestum est, quod non sunt praeter substantiam compositam | Some forms manifestly not apart from the composite substance
                P 12.3.10 | 12.3.10 | moventes quidem | Tertio ibi, moventes quidem ostendit, quod formae universales non sunt praeter substantiam compositam | Universal forms not apart from the composite substance
                  P 12.3.10 | 12.3.10 | - | Primo manifestat propositum, assignans differentiam inter causas formales et causas moventes | Shown from the difference of formal and moving causes
                  P 12.3.14 | 12.3.14 | - | Palam itaque secundo excludit rationem propter quam ponebant ideas separatas | Removal of the reason for positing separate Ideas
          B 12.2.5 | 12.4.1 | causae vero et principia | In secunda inquirit utrum sint eadem principia substantiae et aliorum generum | Whether the principles of substance and of the other genera are the same
            P 12.4.1 | 12.4.1 | - | Primo proponit veritatem | The truth proposed: the principles other in a way, and the same universally and by proportion
            P 12.4.1 | 12.4.2 | dubitabit autem quis | Secundo subiungit inquisitionem de veritate proposita | Inquiry into the truth proposed
              P 12.4.2 | 12.4.2 | - | Primo movet dubitationem | The doubt whether the principles of substance and of the other genera are the same
              P 12.4.2 | 12.4.4 | sed si eadem, inconveniens | Secundo obiicit ad quaestionem | Arguments that the principles of substance and of the other genera are not the same
                A 12.4.4 | 12.4.4 | - | Quarum prima talis est | First argument
                A 12.4.7 | 12.4.7 | amplius quomodo | Secundam rationem ponit | Second argument
              P 12.4.2 | 12.4.10 | at ut dicimus | Tertio determinat veritatem | The truth: the same principles of all by proportion and universally
                P 12.4.10 | 12.4.10 | - | Primo ostendit, quod eadem sunt principia omnium proportionaliter | The principles of all the same by proportion
                  P 12.4.10 | 12.4.10 | - | Prima pars dividitur in duas partes, secundum quod duos modos assignat | First way of sameness by proportion: the causes
                    P 12.4.10 | 12.4.10 | - | Primo ostendit quomodo proportionaliter sunt eadem | How the principles are the same by proportion
                      P 12.4.10 | 12.4.10 | - | Primo ostendit, quod proportionaliter sunt eadem principia omnium quantum ad causas intrinsecas | The same by proportion as to the intrinsic causes
                      P 12.4.10 | 12.4.14 | quoniam autem non solum | Secundo quantum ad causas intrinsecas et extrinsecas simul | The same by proportion as to the intrinsic and extrinsic causes together
                        P 12.4.14 | 12.4.14 | - | Primo enim ostendit quod computando tam causas intrinsecas quam extrinsecas, sunt quatuor proportionaliter omnium | Four causes of all by proportion
                        P 12.4.14 | 12.4.19 | quoniam vero movens | Secundo, quomodo reducuntur ad tres | The four causes reduced to three
                    P 12.4.10 | 12.4.20 | amplius autem praeter haec | Secundo quomodo et simpliciter sint eadem principia omnium prima | How the first principles of all are the same _simpliciter_
                      A 12.4.20 | 12.4.20 | - | Primo quidem quantum ad hoc quod inter causas quatuor assignatas, movens est causa prima | First way
                      A 12.4.21 | 12.4.21 | quoniam autem | Secundo ibi, quoniam autem ostendit idem secundum aliud | Second way
                      A 12.4.22 | 12.4.22 | deinde erunt | Tertio ibi, deinde erunt ostendit ulterius | Third way
                  P 12.4.10 | 12.4.23 | amplius autem alio modo | Secunda incipit | Second way of sameness by proportion: act and potency
                P 12.4.10 | 12.4.28 | adhuc autem videre | Secundo, quod eadem sunt universaliter | The principles of all the same universally
            P 12.4.1 | 12.4.30 | quaerere | Tertio recapitulando recolligit veritatem | Summary of the truth about the principles of all
        B 12.2.5 | 12.5.1 | sed quoniam tres sunt | Secundo de substantiis immobilibus | Immobile substances | 11.1.1 makes this a part of its own, the inquiry into the separate substances themselves (ibi, sed quoniam tres sunt substantiae), set against XI.1-XII.4 as summary
          B 12.5.1 | 12.5.1 | - | In prima determinat de huiusmodi substantiis secundum propriam opinionem | The proper opinion on immobile substances | Its sibling, the opinions of others, is Book XIII ("sequenti libro"), which Aquinas did not reach
            B 12.5.1 | 12.5.1 | - | In prima ostendit esse aliquam substantiam sempiternam, immobilem, a materia separatam | Proof that there is an eternal, immobile substance separate from matter
              P 12.5.1 | 12.5.1 | - | Primo ostendit esse aliquam substantiam sempiternam | Proof that there is an eternal substance
                P 12.5.1 | 12.5.1 | - | Primo ostendit, quod necesse est ponere aliquam substantiam sempiternam | The need to posit an eternal substance, from the eternity of motion and time
                P 12.5.1 | 12.5.5 | sed si fuerit motivum | Secundo ostendit qualem oportet esse illam substantiam | What kind this eternal substance must be
                  P 12.5.5 | 12.5.5 | - | Primo, quod ad sempiternitatem motus sustinendam, necesse est ponere substantiam sempiternam semper moventem vel agentem | A substance always moving or acting
                  P 12.5.7 | 12.5.7 | adhuc neque | Secundo ibi, adhuc neque ostendit ulterius | A substance whose substance is act
                  P 12.5.8 | 12.5.8 | amplius igitur | Tertio ibi, amplius igitur concludit ulterius, quod oportet huiusmodi substantiam esse immaterialem | An immaterial substance
              P 12.5.1 | 12.6.1 | quamvis dubitatio | In secunda pertractat quamdam quaestionem ex dictis occasionatam | The question whether act is prior to potency _simpliciter_
                P 12.6.1 | 12.6.1 | - | Primo ponit rationem ad ostendendum falsum, scilicet quod potentia sit prior actu | Argument for the false side: potency prior to act
                P 12.6.1 | 12.6.2 | at vero si hoc, nihil erit | Secundo ponit rationem in contrarium | Argument to the contrary: act prior to potency
                  P 12.6.2 | 12.6.2 | - | Primo ponit rationem ducentem ad impossibile | The argument leading to the impossible: nothing would be
                  P 12.6.5 | 12.6.5 | propter quod | Secundo ibi, propter quod ostendit quomodo huic rationi quidam physici consenserunt | Philosophers who agreed with this argument: Leucippus and Plato
                P 12.6.1 | 12.6.7 | potentiam quidem igitur | Tertio solvit dubitationem | Solution to the question of the priority of act
                  P 12.6.7 | 12.6.7 | - | Primo remittit ad hoc quod determinatum est in nono de ordine potentiae ad actum | Referral to Book IX on the order of potency and act
                  P 12.6.8 | 12.6.8 | quod autem | Secundo ibi, quod autem confirmat solutionem per positiones quorumdam philosophorum | The solution confirmed by the positions of some philosophers
              P 12.5.1 | 12.6.9 | quare non fuit infinito tempore | Tertio ex solutione quaestionis motae procedit ad manifestationem veritatis prius inventae | The truth found before made clear from the solution
                P 12.6.9 | 12.6.9 | - | Primo concludit ex praemissis perpetuitatem generationis | The perpetuity of generation
                P 12.6.9 | 12.6.11 | si itaque quidem semper | Secundo ex perpetuitate generationis concludit perpetuitatem motus caeli | The perpetuity of the heaven's motion
                P 12.6.9 | 12.6.18 | est igitur aliquid et quod movet | Tertio ex perpetuitate motus caeli concludit perpetuitatem primi moventis immobilis | The perpetuity of the first immobile mover
            B 12.5.1 | 12.7.1 | movet autem | In secunda inquirit conditionem huius substantiae | The condition of this substance
              B 12.7.1 | 12.7.1 | - | Primo inquirit de perfectione huius substantiae | Perfection of this substance
                P 12.7.1 | 12.7.1 | - | Primo ostendit perfectionem praedictae substantiae | This substance as perfect
                  P 12.7.1 | 12.7.1 | - | Primo ostendit perfectionem dictae substantiae | Its perfection shown
                    P 12.7.1 | 12.7.1 | - | Primo ostendit secundum quem modum movens immobile moveat | How the immobile mover moves: as desirable and intelligible
                    P 12.7.1 | 12.7.5 | intelligibilis autem altera | Secundo ex hoc ostendit ea quae ad perfectionem eius pertinent | What belongs to its perfection
                      P 12.7.5 | 12.7.5 | - | Primo enim ostendit ex ratione intelligibilis et appetibilis perfectionem ipsius secundum se | Its perfection in itself, as intelligible and desirable
                        P 12.7.5 | 12.7.5 | - | Primo ostendit perfectionem primi moventis ex eo quod est intelligibile | Its perfection as intelligible
                        P 12.7.5 | 12.7.8 | at vero quod bonum | Secundo ex eo quod est appetibile | Its perfection as desirable
                      P 12.7.5 | 12.7.11 | movet autem ut amatum | Secundo per comparationem ad primum mobile | Its perfection compared with the first mobile
                      P 12.7.5 | 12.8.1 | deductio autem | Tertio per comparationem ad id quod appetit et intelligit ipsum | Its perfection compared with what desires and understands it
                        P 12.8.1 | 12.8.1 | - | Primo ostendit delectationem sequi animam caeli desiderantem et intelligentem ex primo movente desiderato et intellecto | Delight in the soul of the heaven that desires and understands it
                        P 12.8.4 | 12.8.4 | seipsum autem | ostendit, quod in primo intelligibili est adhuc perfectior intelligentia et delectatio | More perfect understanding and delight in the first intelligible itself
                        P 12.8.9 | 12.8.9 | et vita autem | tertio, quia dixerat quod Deo competit consideratio, ostendit quomodo se habeat ad eam | God as life itself, eternal and best
                  P 12.7.1 | 12.8.10 | quicumque autem putant | Secundo excludit opinionem contrariam | Refutation of the opinion that the best is not in the first principle
                P 12.7.1 | 12.8.13 | ostensum autem est | Secundo ostendit eam esse incorpoream | This substance as incorporeal
                  P 12.8.13 | 12.8.13 | - | Et primo ostendit, quod est incorporea | This substance as without magnitude
                  P 12.8.16 | 12.8.16 | - | At vero secundo | This substance as unalterable
              B 12.7.1 | 12.9.1 | utrum vero una ponenda | Secundo de unitate et pluralitate ipsius | Unity and plurality of this substance
                P 12.9.1 | 12.9.1 | - | Primo ostendit necessitatem pertractandi hanc quaestionem | The need to treat the question, others having said nothing determinate
                P 12.9.1 | 12.9.3 | nobis autem ex suppositis | Secundo ostendit quod sunt plures | Proof that there are many such substances
                  P 12.9.3 | 12.9.3 | - | Primo resumit quod ostensum est de primo principio | What was shown of the first principle resumed
                  P 12.9.4 | 12.9.4 | videmus autem | secundo ostendit, quod post primum principium necesse est ponere plures substantias immateriales sempiternas | Many eternal immaterial substances after the first, from the motions of the planets
                P 12.9.1 | 12.9.11 | pluralitatem vero lationum | Tertio ostendit quot sunt | How many such substances there are
                  P 12.9.11 | 12.9.11 | - | In prima inquirit primo numerum motuum caelestium | The number of heavenly motions
                    P 12.9.11 | 12.9.11 | - | Primo ostendit unde accipiendus sit numerus motuum caelestium | Whence the number of heavenly motions is taken: astronomy
                    P 12.9.11 | 12.10.1 | Eudoxus quidem | Secundo ponit circa hoc opiniones diversas | Diverse opinions on the number of heavenly motions
                      P 12.10.1 | 12.10.1 | - | Et primo opinionem Eudoxi | Eudoxus's opinion
                      P 12.10.1 | 12.10.12 | Calippus autem | Secundo opinionem Calippi | Callippus's opinion
                  P 12.9.11 | 12.10.20 | quare et substantia et principium | In secunda ex hoc concludit numerum substantiarum moventium | The number of moving substances concluded
                    P 12.10.20 | 12.10.20 | - | Primo concludit propositum | The conclusion: as many immaterial substances as heavenly motions
                    P 12.10.20 | 12.10.21 | si autem nullam possibile | Secundo excludit quaedam, quae possent debilitare illationem praemissam | Removal of what could weaken the conclusion
                      A 12.10.21 | 12.10.21 | - | Quorum primum est | First objection
                      A 12.10.24 | 12.10.24 | sed alias | removet secundum | Second objection
                      A 12.10.27 | 12.10.27 | - | excludit tertium | Third objection
                    P 12.10.20 | 12.10.31 | tradita autem sunt | Tertio comparat id quod ostensum est de substantiis separatis, ad opiniones antiquas, et ad opiniones vulgares | What was shown of the separate substances compared with ancient and popular opinions
              B 12.7.1 | 12.11.1 | quae vero circa intellectum | Tertio de operatione eius | Operation of this substance
                B 12.11.1 | 12.11.1 | - | In prima determinat quaedam dubia circa primam immaterialem substantiam, quantum ad hoc quod est bonum intelligibile et intellectus | The first substance as intelligible good and intellect
                  P 12.11.1 | 12.11.1 | - | Primo assignat rationem dubitationis circa intellectum primae substantiae | The reason for doubt about the intellect of the first substance
                  P 12.11.1 | 12.11.2 | nam si non intelligat | Secundo dubitationem movet et determinat | The doubts about the first intellect raised and determined
                    P 12.11.2 | 12.11.2 | - | Primo movet dubitationes | The doubts raised
                      P 12.11.2 | 12.11.2 | - | Primo movet quaestiones principaliter intentas | The principal questions
                        A 12.11.2 | 12.11.3 | - | Prima est, quomodo intellectus primi moventis se habeat ad suum intelligere | First question
                        A 12.11.2 | 12.11.4 | amplius autem sive intellectus | Secunda, quomodo se habeat ad suum intelligibile | Second question
                      P 12.11.2 | 12.11.5 | ergo utrum differt | Secundo movet quamdam quaestionem incidentem | An incidental question: whether it matters to the intellect what it understands
                    P 12.11.2 | 12.11.7 | palam ergo quod divinissimum | Secundo praemittit quaedam, quae sunt praenecessaria ad determinationem omnium quaestionum motarum | Premises needed for settling the questions
                      A 12.11.7 | 12.11.7 | - | quorum primum concludit ex solutione interpositae quaestionis | First premise
                      A 12.11.8 | 12.11.8 | - | Secundum, quod determinata est solutio | Second premise
                    P 12.11.2 | 12.11.9 | primum quidem | Tertio solvit dubitationes | Solution to the questions about the first intellect
                      P 12.11.9 | 12.11.9 | - | Et primo ponit veritatem primae | Solution to the first question: the first substance its own understanding
                      P 12.11.9 | 12.11.12 | deinde palam | Secundo veritatem secundae | Solution to the second question: the first substance understanding itself
                        P 12.11.12 | 12.11.12 | - | Primo determinat veritatem secundae quaestionis | The truth of the second question
                        P 12.11.12 | 12.11.18 | et est intelligentia | Secundo obiicit in contrarium | Objections to this truth
                          A 12.11.18 | 12.11.18 | - | Primo quidem sic | First objection
                          A 12.11.19 | 12.11.19 | amplius si | secundo obiicit alio modo | Second objection
                        P 12.11.12 | 12.11.20 | aut in quibusdam | Tertio solvit | Solution to the objections: in things without matter, the understanding and the understood the same
                    P 12.11.22 | 12.11.22 | adhuc autem | movet tertiam dubitationem praeter duas prius determinatas | A third doubt: whether what the first understands is composite | Not in the plan of 12.11.2; Aquinas calls it a third doubt beside the two settled
                      A 12.11.23 | 12.11.23 | - | Primo quidem sic | First argument
                      A 12.11.24 | 12.11.24 | aut indivisibile | secundam rationem ponit | Second argument
                      A 12.11.27 | 12.11.27 | aut quod | tertiam rationem ponit | Third argument
                B 12.11.1 | 12.12.1 | perscrutandum est autem qualiter habet | In secunda quantum ad hoc quod est bonum appetibile | The first substance as desirable good
                  P 12.12.1 | 12.12.1 | - | Primo ostendit qualiter se habeat bonum in universo secundum opinionem propriam | How the good is in the universe, in the proper opinion
                    P 12.12.1 | 12.12.1 | - | Primo movet quaestionem | The question: whether the universe has its good as something separate or in its order
                    P 12.12.1 | 12.12.3 | aut utroque modo | Secundo solvit eam | Solution to the question of the good of the universe
                      P 12.12.3 | 12.12.3 | - | Primo enim ostendit, quod universum habet bonum separatum, et bonum ordinis | The universe as having both a separate good and the good of order
                      P 12.12.3 | 12.12.6 | omnia vero coordinata | Secundo ostendit qualiter partes universi se habent ad ordinem | How the parts of the universe stand to the order
                  P 12.12.1 | 12.12.12 | quaecumque vero impossibilia | Secundo secundum opinionem aliorum | How the good is in the universe, in the opinion of others
                    P 12.12.12 | 12.12.12 | - | Primo manifestat de quo est intentio | The intention: to say what others hold of the good of the universe
                    P 12.12.13 | 12.12.13 | omnes enim | prosequitur suam intentionem | Others' opinions on the principles examined
                      P 12.12.13 | 12.12.13 | - | Primo ponit opinionem illorum, qui posuerunt principia esse contraria | Objections to the opinion that the principles are contraries
                        P 12.12.13 | 12.12.13 | - | Primo proponit in quo deficiant illi, qui dicunt principia esse contraria | The three failings of those who say the principles are contraries
                        P 12.12.14 | 12.12.14 | impassibilia namque | Secundo ibi, impassibilia namque manifestat quomodo in praedictis tribus defecerunt | How they failed in these three
                          P 12.12.14 | 12.12.14 | - | Et primo quomodo defecerunt in hoc, quod posuerunt esse res ex contrariis | Their failing in making things from contraries
                          P 12.12.14 | 12.12.17 | amplius autem omnia pravi participatione | Secundo in hoc quod posuerunt omnia esse ex contrariis | Their failing in making all things from contraries
                            P 12.12.17 | 12.12.17 | - | Primo ostendit inconveniens, quod ex hac positione sequitur | The absurdity: all things sharing in evil
                            P 12.12.18 | 12.12.18 | alii autem | Secundo ibi, alii autem ostendit quod positio ponentium omnia ex contrariis, non convenit positioni quorumdam philosophorum | This position at odds with that of some philosophers
                            P 12.12.19 | 12.12.19 | alii vero | Tertio ibi, alii vero ostendit quomodo in ponendo bonum esse principium, defecerunt etiam illi | The failing of those who posited the good as principle | 12.12.17 says "duo facit" but the exposition counts a third
                              P 12.12.19 | 12.12.19 | - | Et hoc ostendit primo in communi | Their failing in general
                              P 12.12.20 | 12.12.20 | inconvenienter autem | Secundo ibi, inconvenienter autem descendit ad speciales opiniones | Their failing in particular opinions
                                P 12.12.20 | 12.12.20 | - | et primo ad opinionem Empedoclis | Objections to Empedocles's opinion
                                P 12.12.22 | 12.12.22 | Anaxagoras autem | Tertio ibi, Anaxagoras autem descendit ad opinionem Anaxagorae | Objections to Anaxagoras's opinion | Aquinas writes "Tertio"; taken as the second of the particular opinions
                          P 12.12.14 | 12.12.24 | omnes autem contraria dicentes | Tertio quomodo defecerunt in hoc quod non dixerunt quomodo ex contrariis res sint | Their failing to say how things come from contraries
                            A 12.12.25 | 12.12.25 | et quare haec quidem | Et primo cum dicit, et quare haec quidem | First failing
                            A 12.12.26 | 12.12.26 | amplius propter | Secundo ibi, amplius propter ostendit quod etiam in alio deficiunt | Second failing
                            A 12.12.27 | 12.12.27 | et duo principia | tertium ponit, in quo deficiunt | Third failing
                            A 12.12.29 | 12.12.29 | et aliis | ponit quartum inconveniens | Fourth failing
                      P 12.12.13 | 12.12.30 | Amplius si non erunt | Secundo eorum qui posuerunt principia esse naturas quasdam separatas | Objections to the opinion that the principles are separate natures
                        P 12.12.30 | 12.12.30 | - | Et primo ostendit quod inconveniens sequitur non ponentibus eas | The absurdity for those who posit no separate substances
                        P 12.12.31 | 12.12.31 | - | Si autem ostendit quod inconveniens sequitur ponentibus naturas quasdam separatas | The absurdities for those who posit separate natures
                          P 12.12.31 | 12.12.31 | - | Et primo quantum ad eos qui ponebant in huiusmodi naturis connexionem quamdam originis | Absurdities for those who posited a connection of origin among these natures
                            A 12.12.31 | 12.12.31 | - | quorum primum est | First absurdity
                            A 12.12.32 | 12.12.32 | adhuc quomodo | Secundo ibi, adhuc quomodo ducit ad aliud inconveniens | Second absurdity
                            A 12.12.33 | 12.12.33 | at vero | Tertium ponit | Third absurdity
                            A 12.12.34 | 12.12.34 | adhuc quomodo | Quartum ponit | Fourth absurdity
                          P 12.12.31 | 12.12.35 | dicentes autem numerum | Secundo quantum ad eos qui hoc non ponebant | The absurdity for those who posited them unconnected: many rulers of the universe
"""


def flat(s):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', s)).strip().lower()


def main():
    paras = json.load(open(HERE.parent / 'in/Meta.json', encoding='utf-8'))
    lec = {p['k']: p['lectio'] for p in paras}
    text = {p['k']: flat(p['la']) for p in paras}
    out, stack, counts, top = [], [], {}, 0
    for line in OUTLINE.strip('\n').split('\n'):
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        depth = (len(line) - len(line.lstrip(' '))) // 2
        kind, rest = line.strip().split(' ', 1)
        f = [x.strip() for x in rest.split(' | ')]
        said, first, ibi, la, en = f[:5]
        unsure = f[5] if len(f) > 5 else None
        del stack[depth:]
        if depth == 0:
            kind, parent = kind.split('@')
            top += 1
            nid = f'{TAG}{top}'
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
    (HERE / 'Meta-4.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(len(out), 'nodes')


if __name__ == '__main__':
    main()
