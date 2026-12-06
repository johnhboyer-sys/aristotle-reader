"""Builds out/Phys-2.json (Aquinas on the Physics, Books V-VIII) from the outline below.

One node a line:  id | said [first] | ibi or ~ | la | en | flags
id without the "P2:" tag; parent = id less its last segment; top level -> TOP below.
first defaults to said. flags: B broad, A listed member, U=<note> unsure. lectio is read from first.
Run: python3 -I out/Phys-2.py
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
TAG = 'P2:'
# Phys-1 left two empty broad slots: Books V-VI hang under P1:3.1.2, Books VII-VIII under P1:3.2.
TOP = {'1': 'P1:3.1.2', '2': 'P1:3.1.2', '3': 'P1:3.2', '4': 'P1:3.2'}

OUTLINE = r"""
# ---------------- Book V ----------------
1 | 5.1.1 | ~ | In prima agit de divisione motus secundum quod dividitur in species | Motion as divided into species | B
1.1 | 5.1.1 | ~ | In prima agit de divisione motus in suas species | The species of motion | B
1.1.1 | 5.1.1 | ~ | In prima distinguit motum per se a motu per accidens; in secunda dividit motum per se in suas species | Motion per se and motion per accidens | B
1.1.1.1 | 5.1.1 5.1.2 | ~ | In prima distinguit motum per se a motu per accidens; in secunda praetermittendum | Distinction of motion per se from motion per accidens
1.1.1.1.1 | 5.1.1 5.1.2 | ~ | primo distinguit motum per se a motu per accidens; secundo epilogat | The distinction drawn in three ways
1.1.1.1.1.1 | 5.1.1 5.1.2 | ~ | primo quidem ex parte mobilis | The distinction on the part of the mobile
1.1.1.1.1.2 | 5.1.1 5.1.3 | est autem et in movente | secundo ex parte moventis | The distinction on the part of the mover
1.1.1.1.1.3 | 5.1.1 5.1.4 | quoniam autem est aliquid | tertio ex parte termini | The distinction on the part of the term
1.1.1.1.1.3.1 | 5.1.4 | ~ | primo praemittit quaedam praeambula | Preliminaries to the distinction on the part of the term
1.1.1.1.1.3.1.1 | 5.1.4 | ~ | primo ponit quot requirantur ad motum | The five things motion requires
1.1.1.1.1.3.1.2 | 5.1.4 5.1.5 | alterum enim est quod | secundo comparat ea ad invicem | The things motion requires compared with each other
1.1.1.1.1.3.1.2.1 | 5.1.5 | ~ | primo mobile ad duos terminos motus | The mobile compared with the two terms of motion
1.1.1.1.1.3.1.2.2 | 5.1.5 5.1.6 | magis autem in quod | secundo duos terminos motus ad invicem | The two terms of motion compared with each other
1.1.1.1.1.3.1.3 | 5.1.4 5.1.7 | quid quidem igitur | tertio solvit quandam dubitationem | Solution to the doubt whether passible qualities are motions
1.1.1.1.1.3.1.3.1 | 5.1.7 | ~ | Primo praemittit duo quae ex praemissis sunt manifesta | Two points already plain: what motion is, and that its terms are not moved
1.1.1.1.1.3.1.3.2 | 5.1.7 | et dubitabit aliquis | ponit tertium, de quo est dubitatio | The doubt whether passible qualities are motions
1.1.1.1.1.3.1.3.3 | 5.1.7 | erit enim ad motum | ducit ad inconveniens, si hoc ponatur | The absurdity if passible qualities are motions
1.1.1.1.1.3.2 | 5.1.4 5.1.8 | est autem et in illis | secundo ponit divisionem | The distinction on the part of the term stated
1.1.1.1.2 | 5.1.1 5.1.9 | quomodo quidem | secundo epilogat praedicta | Summary of the distinction
1.1.1.2 | 5.1.1 5.1.10 | secundum quidem igitur accidens | in secunda praetermittendum docet motum per accidens, et determinandum esse de motu per se | Motion per accidens set aside, motion per se to be treated
1.1.1.2.1 | 5.1.10 | ~ | primo ostendit propositum | Change per se as only between contraries, intermediates, and contradictories
1.1.1.2.2 | 5.1.10 5.1.11 | ex medio autem | secundo manifestat quoddam quod dixerat | Motion from an intermediate made plain
1.1.2 | 5.1.1 5.2.1 | quoniam autem omnis mutatio | in secunda dividit motum per se in suas species | Division of motion per se into its species | B
1.1.2.1 | 5.2.1 | ~ | in prima dividit mutationem in suas species, quarum una est motus | Division of change into generation, corruption, and motion | B
1.1.2.1.1 | 5.2.1 5.2.2 | ~ | primo ponit divisionem mutationis | The division of change stated
1.1.2.1.1.1 | 5.2.1 5.2.2 | ~ | primo praemittit quaedam necessaria ad divisionem mutationis | Preliminaries to the division of change
1.1.2.1.1.2 | 5.2.1 5.2.3 | quare necesse est | secundo concludit ex praemissis mutationis divisionem | The division of change concluded
1.1.2.1.1.3 | 5.2.1 5.2.4 | quae enim est ex non subiecto | tertio excludit quandam obiectionem | Exclusion of an objection: no change from non-subject to non-subject
1.1.2.1.2 | 5.2.1 5.2.5 | ex non subiecto quidem | secundo manifestat partes divisionis | The parts of the division of change made plain
1.1.2.1.2.1 | 5.2.5 5.2.6 | ~ | primo manifestat duas partes divisionis | Generation and corruption
1.1.2.1.2.1.1 | 5.2.5 5.2.6 | ~ | primo manifestat unam partem divisionis | Generation: change from non-subject to subject
1.1.2.1.2.1.2 | 5.2.5 5.2.7 | quae vero ex subiecto in non | secundo aliam | Corruption: change from subject to non-subject
1.1.2.1.2.2 | 5.2.5 5.2.8 | si igitur quod non est | secundo ostendit quod neutra earum est motus | Proof that neither generation nor corruption is motion
1.1.2.1.2.2.1 | 5.2.8 | ~ | primo quod generatio non sit motus | Proof that generation is not motion
1.1.2.1.2.2.1.a1 | 5.2.8 | ~ | Quarum prima talis est | First argument | A
1.1.2.1.2.2.1.a2 | 5.2.9 | et si omne | Secundam rationem ponit | Second argument | A
1.1.2.1.2.2.2 | 5.2.8 5.2.10 | neque iam corruptio | secundo quod neque corruptio | Proof that corruption is not motion
1.1.2.1.2.3 | 5.2.5 5.2.11 | quoniam autem motus | tertio concludit quod residua pars divisionis est motus | Conclusion: motion as change from subject to subject
1.1.2.2 | 5.2.1 5.3.1 | si igitur praedicamenta | in secunda subdividit motum in suas species | Subdivision of motion into its species | B
1.1.2.2.1 | 5.3.1 5.3.2 | ~ | primo assignat species motus | Assignment of the species of motion
1.1.2.2.1.1 | 5.3.1 5.3.2 | ~ | primo ponit quandam conditionalem, per quam accipitur divisio motus in suas partes | The conditional from which the species of motion are taken
1.1.2.2.1.2 | 5.3.1 5.3.3 | secundum substantiam autem | secundo manifestat conditionalem praemissam | The conditional made plain
1.1.2.2.1.2.1 | 5.3.3 | ~ | primo ostendit quod in aliis generibus a tribus praedictis, non potest esse motus | No motion in the other genera
1.1.2.2.1.2.1.1 | 5.3.3 | ~ | primo ostendit quod in genere substantiae non est motus | No motion in substance
1.1.2.2.1.2.1.2 | 5.3.3 5.3.7 | neque est in ad aliquid | secundo quod nec in genere ad aliquid | No motion in relation
1.1.2.2.1.2.1.3 | 5.3.3 5.3.9 | neque agentis neque patientis | tertio quod nec in genere actionis et passionis | No motion in action and passion
1.1.2.2.1.2.1.3.1 | 5.3.9 | ~ | primo proponit quod intendit | The proposition: no motion of motion, no change of change
1.1.2.2.1.2.1.3.2 | 5.3.9 5.3.10 | primum quidem enim contingit | secundo probat propositum | Proof that there is no change of change
1.1.2.2.1.2.1.3.2.a1 | 5.3.10 | ~ | Quarum prima est | First argument | A
1.1.2.2.1.2.1.3.2.a2 | 5.3.13 | amplius autem in infinitum | Secundam rationem ponit | Second argument | A
1.1.2.2.1.2.1.3.2.a3 | 5.3.14 | amplius eiusdem motus | Tertiam rationem ponit | Third argument | A
1.1.2.2.1.2.1.3.2.a4 | 5.3.15 | amplius oportet materiam | Quartam rationem ponit | Fourth argument | A
1.1.2.2.1.2.1.3.2.a5 | 5.3.16 | similiter autem | Quintam rationem ponit | Fifth argument | A
1.1.2.2.1.2.1.3.2.a6 | 5.3.17 | amplius, si tres species | Sextam rationem ponit | Sixth argument | A
1.1.2.2.1.2.1.3.3 | 5.3.9 5.3.18 | omnino autem quoniam movetur | tertio ponit quandam distinctionem ad propositi manifestationem | How there can be change of change: a distinction
1.1.2.2.1.2.2 | 5.3.3 5.4.1 | quoniam autem neque substantiae | secundo ostendit quomodo in istis tribus generibus motus sit | Motion in the three genera of quantity, quality, and place
1.1.2.2.1.2.2.1 | 5.4.1 | ~ | primo inducit conclusionem intentam | Conclusion: motion only in quantity, quality, and place
1.1.2.2.1.2.2.2 | 5.4.1 5.4.2 | motus quidem igitur | secundo ostendit qualiter sit motus in unoquoque trium generum | How motion is in each of the three genera
1.1.2.2.1.2.2.2.1 | 5.4.2 | ~ | primo qualiter sit in qualitate | Motion in quality: alteration
1.1.2.2.1.2.2.2.2 | 5.4.2 5.4.3 | qui vero secundum | secundo qualiter in quantitate | Motion in quantity: increase and decrease
1.1.2.2.1.2.2.2.3 | 5.4.2 5.4.4 | qui autem est secundum locum | tertio qualiter in ubi | Motion in place: local motion
1.1.2.2.1.2.2.3 | 5.4.1 5.4.5 | quae autem est in eadem specie | tertio removet quandam dubitationem | Removal of a doubt: change by more and less in one species
1.1.2.2.2 | 5.3.1 5.4.6 | immobile autem | secundo ostendit quot modis immobile dicatur | The ways in which the immobile is said
1.1.2.2.2.a1 | 5.4.6 | ~ | Primo enim dicitur immobile illud quod nullo modo est aptum natum moveri | First mode | A
1.1.2.2.2.a2 | 5.4.6 | ~ | Secundo modo dicitur immobile, quod difficile est moveri | Second mode | A
1.1.2.2.2.a3 | 5.4.6 | ~ | Tertio modo dicitur aliquid immobile | Third mode | A
1.2 | 5.1.1 5.5.1 | post haec autem dicamus quid est simul | in secunda agit de unitate et oppositione motus | Unity and opposition of motions | B
1.2.1 | 5.5.1 | ~ | primo praemittit quaedam necessaria ad sequentia | Definitions needed for what follows | B
1.2.1.1 | 5.5.1 | ~ | primo dicit de quo est intentio | The intention: the terms to be defined
1.2.1.2 | 5.5.1 5.5.2 | simul igitur | secundo exequitur propositum | The terms defined and compared
1.2.1.2.1 | 5.5.2 | ~ | Ea primo definit quae praemissa sunt | Definitions of together, touching, successive, and continuous
1.2.1.2.1.1 | 5.5.2 | ~ | primo definit ea quae pertinent ad tangere | Together, apart, and touching
1.2.1.2.1.2 | 5.5.2 5.5.3 | medium vero | secundo ea quae pertinent ad hoc quod est consequenter | Intermediate, successive, and contiguous
1.2.1.2.1.2.1 | 5.5.3 | ~ | primo definit medium, quod ponitur in definitione eius quod est consequenter | The intermediate
1.2.1.2.1.2.2 | 5.5.3 5.5.6 | consequenter autem est | secundo definit hoc quod est consequenter | The successive and the contiguous
1.2.1.2.1.2.3 | 5.5.3 5.5.7 | quoniam autem omnis mutatio | tertio infert quoddam corollarium ex dictis | Corollary: every intermediate as between contraries
1.2.1.2.1.3 | 5.5.2 5.5.8 | continuum autem | tertio ea quae pertinent ad continuum | The continuous
1.2.1.2.2 | 5.5.2 5.5.9 | manifestum autem et quod primum | secundo comparat ea ad invicem | The successive, the touching, and the continuous compared
1.2.1.2.2.1 | 5.5.9 | ~ | primo comparat consequenter se habens ad contactum | The successive compared with the touching
1.2.1.2.2.2 | 5.5.9 5.5.10 | et si continuum | secundo contactum ad continuum | The touching compared with the continuous
1.2.1.2.2.3 | 5.5.9 5.5.11 | quare si est unitas | tertio infert quoddam corollarium ex dictis | Corollary: the unit and the point not the same
1.2.1.3 | 5.5.1 5.5.11 | quid quidem igitur | tertio recapitulat | Recapitulation of the definitions
1.2.2 | 5.5.1 5.6.1 | unus autem motus | secundo prosequitur principale propositum | Unity, diversity, and contrariety of motions | B
1.2.2.1 | 5.6.1 | ~ | primo determinat de unitate et diversitate motus | Unity and diversity of motion | B
1.2.2.1.1 | 5.6.1 5.6.2 | ~ | primo distinguit unitatem motus secundum tres communes modos | Three common modes of unity of motion
1.2.2.1.1.1 | 5.6.1 5.6.2 | ~ | primo ostendit quomodo motus dicatur unus genere | Motion one in genus
1.2.2.1.1.2 | 5.6.1 5.6.3 | specie autem unus est | secundo quomodo dicatur unus specie | Motion one in species
1.2.2.1.1.2.1 | 5.6.3 | ~ | primo ostendit propositum | What motion one in species is
1.2.2.1.1.2.2 | 5.6.3 5.6.4 | dubitabit autem aliquis | secundo movet quandam dubitationem | The doubt whether a repeated change between the same terms is one in species
1.2.2.1.1.3 | 5.6.1 5.6.5 | simpliciter autem unus | tertio quomodo dicatur unus numero | Motion one in number
1.2.2.1.1.3.1 | 5.6.5 | ~ | primo manifestat quis motus sit unus numero | Which motion is one in number
1.2.2.1.1.3.2 | 5.6.5 5.6.6 | Socratem autem | secundo circa hoc movet quasdam dubitationes | Doubts about motion one in number
1.2.2.1.1.3.2.1 | 5.6.6 | ~ | primo ponit id quod videtur in primo aspectu de unitate motus secundum numerum | What first appears: a repeated alteration as one in number
1.2.2.1.1.3.2.2 | 5.6.6 5.6.7 | habet autem dubitationem | secundo movet dubitationem circa hoc | The doubt whether one health remains in a body in flux
1.2.2.1.1.3.2.3 | 5.6.6 5.6.8 | eadem enim ratio est | tertio determinat veritatem | The truth determined
1.2.2.1.2 | 5.6.1 5.7.1 | quoniam autem continuus est | secundo alterum eorum subdividit | Motion one _simpliciter_, further distinguished
1.2.2.1.2.1 | 5.7.1 | ~ | hic hoc probare intendit | Proof of what a motion one _simpliciter_ requires: continuity
1.2.2.1.2.1.a1 | 5.7.2 | ~ | Quorum primum est unitas speciei | First requirement | A
1.2.2.1.2.1.a2 | 5.7.3 | ~ | Secundo requiritur ad continuitatem motus | Second requirement | A
1.2.2.1.2.1.a3 | 5.7.4 | ~ | Tertio requiritur ad continuitatem motus et unitatem | Third requirement | A
1.2.2.1.2.2 | 5.7.5 | amplius autem dicitur unus et perfectus | hic ponit duos alios modos secundarios | Two secondary modes of unity of motion
1.2.2.1.2.2.1 | 5.7.5 | ~ | Dicit ergo primo, quod sive motus dicatur unus | Motion one as complete
1.2.2.1.2.2.2 | 5.7.5 5.7.6 | amplius autem aliter | Secundum ponit | Motion one as regular
1.2.2.1.2.2.2.1 | 5.7.6 | ~ | primo ponit hunc modum unitatis, secundum quod regularis motus dicitur unus | Regular motion as one
1.2.2.1.2.2.2.2 | 5.7.6 5.7.7 | est autem et in omni motu | secundo ostendit in quibus inveniatur regularitas et irregularitas | Motions in which regularity and irregularity are found
1.2.2.1.2.2.2.3 | 5.7.6 5.7.8 | irregularitatis autem | tertio ostendit modos irregularitatis | Irregular motion
1.2.2.1.2.2.2.3.1 | 5.7.8 | ~ | primo assignat modos irregularitatis | The modes of irregularity
1.2.2.1.2.2.2.3.1.1 | 5.7.8 | ~ | primo assignat duos modos irregularitatis in motu | Two modes of irregularity in motion
1.2.2.1.2.2.2.3.1.1.a1 | 5.7.8 | ~ | differentia quae facit irregularitatem motus, aliquando est ex parte rei in qua movetur | First mode | A
1.2.2.1.2.2.2.3.1.1.a2 | 5.7.9 | ~ | Secunda differentia irregularitatem faciens est | Second mode | A
1.2.2.1.2.2.2.3.1.2 | 5.7.8 5.7.10 | unde neque species | secundo infert quasdam conclusiones ex dictis | Corollaries from the modes of irregularity
1.2.2.1.2.2.2.3.2 | 5.7.8 5.7.11 | unus igitur | secundo ostendit quomodo motus irregularis sit unus | How irregular motion is one
1.2.2.1.2.2.2.3.2.1 | 5.7.11 | ~ | Dicit ergo primo, quod motus irregularis potest dici unus, inquantum est continuus | Irregular motion as one by continuity, but less than regular motion
1.2.2.1.2.2.2.3.2.2 | 5.7.11 5.7.12 | si autem omnem | secundo infert quoddam corollarium ex dictis | Corollary: motions diverse in species cannot be continuous
1.2.2.2 | 5.6.1 5.8.1 | amplius autem determinandum | secundo de contrarietate, quae est quaedam diversitatis species | Contrariety of motions and rests | B
1.2.2.2.1 | 5.8.1 | ~ | primo ostendit qualiter accipienda est contrarietas in motu, et etiam in quiete | How contrariety is taken in motion and in rest | B
1.2.2.2.1.1 | 5.8.1 | ~ | primo determinat de contrarietate motus | Contrariety of motion | B
1.2.2.2.1.1.1 | 5.8.1 5.8.2 | ~ | primo distinguit diversos modos, secundum quos videri posset quod acciperetur contrarietas in motu | The modes in which contrariety of motion might be taken
1.2.2.2.1.1.2 | 5.8.1 5.8.3 | est autem qui est | secundo removet quosdam illorum | Exclusion of two of the modes
1.2.2.2.1.1.2.1 | 5.8.3 | ~ | primo quartum, qui accipiebatur secundum contrarietatem termini a quo, ad terminum ad quem | Exclusion of the mode from one contrary as against the mode to the other
1.2.2.2.1.1.2.2 | 5.8.3 5.8.4 | neque qui est ex contrario | secundo secundum modum, qui est secundum contrarietatem terminorum, ex quibus incipit motus | Exclusion of the mode from contrary starting points
1.2.2.2.1.1.2.2.a1 | 5.8.4 | ~ | Et hoc tribus rationibus, quarum prima talis est | First argument | A
1.2.2.2.1.1.2.2.a2 | 5.8.5 | sed magis in contrarium mutari | Secundam rationem ponit | Second argument | A
1.2.2.2.1.1.2.2.a3 | 5.8.6 | et dicitur autem unusquisque | Tertiam rationem ponit | Third argument | A
1.2.2.2.1.1.2.3 | 5.8.3 5.8.7 | relinquitur igitur | tertio concludit quomodo se habeant duo modi reliqui ad invicem | The two remaining modes compared
1.2.2.2.1.1.3 | 5.8.1 5.8.8 | quoniam autem differt | tertio assignat verum modum contrarietatis in motu et mutatione | The true mode of contrariety in motion and change
1.2.2.2.1.1.3.1 | 5.8.8 | ~ | primo secundum quod motus est ad contrarium | Contrariety in motion toward a contrary
1.2.2.2.1.1.3.1.1 | 5.8.8 | ~ | primo ostendit quid facit contrarietatem in motibus | What makes motions contrary
1.2.2.2.1.1.3.1.1.1 | 5.8.8 | ~ | primo ostendit propositum syllogismo | Proof by syllogism: motion from contrary to contrary
1.2.2.2.1.1.3.1.1.2 | 5.8.8 5.8.9 | manifestum est autem | secundo inductione | Proof by induction
1.2.2.2.1.1.3.1.2 | 5.8.8 5.8.10 | qui autem est in contrarium | secundo quid in mutationibus | What makes changes contrary
1.2.2.2.1.1.3.1.2.1 | 5.8.10 | ~ | primo ostendit quomodo accipiatur contrarietas mutationum in rebus, in quibus invenitur contrarietas | Contrariety of changes where there are contraries
1.2.2.2.1.1.3.1.2.2 | 5.8.10 5.8.11 | quibus autem non est contrarium | secundo quomodo accipiatur in rebus, in quibus non est contrarietas | Contrariety of changes where there are no contraries: approach and withdrawal
1.2.2.2.1.1.3.2 | 5.8.8 5.8.12 | qui autem ad medium | secundo prout motus est ad medium | Contrariety in motion toward an intermediate
1.2.2.2.1.2 | 5.8.1 5.9.1 | quoniam autem motui | secundo de contrarietate quietis | Contrariety of rest | B
1.2.2.2.1.2.1 | 5.9.1 | ~ | Et primo in motibus | Contrariety of rest in motions
1.2.2.2.1.2.1.1 | 5.9.1 | ~ | primo ostendit quod quies sit contraria motui | Rest as contrary to motion
1.2.2.2.1.2.1.2 | 5.9.1 5.9.2 | qualis autem | secundo quae cui | Which rest is contrary to which motion
1.2.2.2.1.2.1.2.1 | 5.9.2 | ~ | primo movet quaestionem | The question raised
1.2.2.2.1.2.1.2.2 | 5.9.2 5.9.3 | manifestum igitur est | secundo determinat veritatem | The truth determined
1.2.2.2.1.2.1.2.2.1 | 5.9.3 | ~ | primo quantum ad contrarietatem motus ad quietem | Contrariety of motion to rest
1.2.2.2.1.2.1.2.2.2 | 5.9.3 5.9.4 | simul autem | secundo quantum ad contrarietatem quietum ad invicem | Contrariety of rests to each other
1.2.2.2.1.2.1.2.3 | 5.9.2 5.9.5 | motui autem ei | tertio probat | Proof of the contrariety of rest to motion
1.2.2.2.1.2.2 | 5.9.1 5.9.6 | quibus autem non sunt contraria | secundo in mutationibus | Contrariety of rest in changes
1.2.2.2.1.2.2.1 | 5.9.6 | ~ | primo resumit quod dictum est de contrarietate mutationum | Contrariety of changes recalled
1.2.2.2.1.2.2.2 | 5.9.6 5.9.7 | quies quidem horum | secundo ostendit quod mutationi non opponitur quies, sed non mutatio | Non-change, not rest, as opposed to change
1.2.2.2.1.2.2.2.1 | 5.9.7 | ~ | primo proponit quod intendit | The proposition: no rest opposed to generation and corruption
1.2.2.2.1.2.2.2.2 | 5.9.7 5.9.8 | et si quidem aliquid erit | secundo interserit quandam dubitationem | A doubt inserted: non-change in being and in non-being
1.2.2.2.1.2.2.2.3 | 5.9.7 5.9.9 | si autem hoc | tertio probat propositum | Proof that rest is not opposed to generation and corruption
1.2.2.2.1.2.2.3 | 5.9.6 5.9.10 | simile autem aliquid est | tertio ostendit quomodo non mutatio contrarietur mutationi | How non-change is contrary to change
1.2.2.2.2 | 5.8.1 5.10.1 | dubitabit autem aliquis | in secunda movet quasdam quaestiones circa contrarietatem praedictam | Questions about the contrariety of motions and rests | B
1.2.2.2.2.1 | 5.10.1 | ~ | primo ponit dubitationes et solvit eas | Three doubts and their solution
1.2.2.2.2.1.1 | 5.10.1 5.10.2 | ~ | Prima pars dividitur in tres, secundum tres dubitationes quas movet | First doubt: why natural and unnatural motions seem found in local motion alone
1.2.2.2.2.1.1.1 | 5.10.1 5.10.2 | ~ | primo movet dubitationem | The first doubt raised
1.2.2.2.2.1.1.2 | 5.10.1 5.10.4 | at si est quod violentia fit | secundo solvit | Solution to the first doubt
1.2.2.2.2.1.1.2.1 | 5.10.4 | ~ | primo ostendit quod in quolibet genere motus invenitur secundum naturam et extra naturam | Natural and unnatural in every genus of motion
1.2.2.2.2.1.1.2.1.1 | 5.10.4 | ~ | primo determinat veritatem | The truth determined
1.2.2.2.2.1.1.2.1.2 | 5.10.4 5.10.5 | erunt igitur corruptiones | secundo removet obiectionem | Removal of an objection: corruption contrary to corruption
1.2.2.2.2.1.1.2.2 | 5.10.4 5.10.6 | omnino quidem | secundo ostendit quomodo haec duo in motibus et quietibus contrarientur | How natural and unnatural motions and rests are contrary
1.2.2.2.2.1.2 | 5.10.7 | habet autem dubitationem | movet secundam dubitationem | Second doubt: whether every rest that has not always been has a generation
1.2.2.2.2.1.2.a1 | 5.10.7 | ~ | Et videtur determinare in partem negativam per duas rationes | First argument | A
1.2.2.2.2.1.2.a2 | 5.10.8 | amplius videtur ipsum stare | Secundam rationem ponit | Second argument | A
1.2.2.2.2.1.3 | 5.10.9 | habet autem dubitationem si contraria | movet tertiam quaestionem | Third doubt: whether what leaves a term rests in that term
1.2.2.2.2.1.3.1 | 5.10.9 | ~ | movet tertiam quaestionem de hoc quod supra dictum est | The third doubt raised
1.2.2.2.2.1.3.2 | 5.10.10 | aut aliquo modo quiescit | Solvit autem hanc dubitationem cum dicit | Solution to the third doubt: rest in the term left, in part
1.2.2.2.2.2 | 5.10.1 5.10.11 | dubitabit autem quis | secundo manifestat quaedam, quae in illis dubitationibus possent esse dubia | Additions making plain what was doubtful in the doubts | U=Aquinas notes these words are not in the Greek copies; kept as parts since he divides them
1.2.2.2.2.2.1 | 5.10.11 | ~ | Quorum primum pertinet ad quaestionem quam supra movit de generatione quietis non naturalis | Generation of unnatural rest
1.2.2.2.2.2.2 | 5.10.12 | quoniam autem est quibusdam | ponit secundum, ad explanationem eius quod dictum est de contrarietate motus naturalis et violenti | Contrariety of natural and violent motion
1.2.2.2.2.2.3 | 5.10.13 | forte autem quieti | ponit tertium, ad manifestandum id quod dictum est de contrarietate quietis ad motum | Contrariety of rest to motion
# ---------------- Book VI ----------------
2 | 5.1.1 6.1.1 | si autem est continuum | in secunda de divisione motus in partes quantitativas | Motion as divided into quantitative parts | B
2.1 | 6.1.1 | ~ | In prima ostendit motum, sicut et omne continuum, esse divisibilem | Divisibility of motion, as of every continuum | B
2.1.1 | 6.1.1 | ~ | Prima autem pars dividitur in duas: in prima ostendit nullum continuum ex indivisibilibus componi | No continuum composed of indivisibles | B
2.1.1.1 | 6.1.1 | ~ | in prima ostendit nullum continuum ex indivisibilibus componi; in secunda parte | Proof that no continuum is composed of indivisibles | B
2.1.1.1.1 | 6.1.1 6.1.2 | ~ | primo resumit quasdam definitiones supra positas | Definitions recalled: the continuous, the touching, and the successive
2.1.1.1.2 | 6.1.1 6.1.3 | neque enim unum sunt | secundo probat propositum | The proof
2.1.1.1.2.1 | 6.1.3 | ~ | primo inducit rationes duas ad probandum propositum | Two arguments that no continuum is composed of indivisibles
2.1.1.1.2.1.1 | 6.1.3 | ~ | Circa primam rationem duo facit | Argument from the definitions of the continuous, the touching, and the successive
2.1.1.1.2.1.1.1 | 6.1.3 | ~ | primo ostendit quod ex indivisibilibus non componitur aliquod continuum, neque per modum continuationis, neque per modum contactus | No continuum of indivisibles by continuity or by contact
2.1.1.1.2.1.1.1.a1 | 6.1.3 | ~ | Circa primum ponit duas rationes, quarum prima talis est | First argument | A
2.1.1.1.2.1.1.1.a2 | 6.1.4 | amplius necesse est | Secundam rationem ponit | Second argument | A
2.1.1.1.2.1.1.2 | 6.1.3 6.1.5 | at vero neque consequenter | secundo quod neque per modum consequenter se habentium | No continuum of indivisibles by succession
2.1.1.1.2.1.2 | 6.1.6 | amplius dividerentur | Secundam rationem principalem ponit | Argument from the continuous as divisible without end
2.1.1.1.2.2 | 6.1.3 6.1.7 | nullum autem aliud genus | secundo manifestat quaedam quae poterant esse dubia in suis probationibus | Points doubtful in the proofs made plain
2.1.1.1.2.2.1 | 6.1.7 | ~ | Quorum primum fuit, quod inter duo puncta sit linea media | A line between any two points, a time between any two nows
2.1.1.1.2.2.2 | 6.1.8 | manifestum autem | manifestat secundum, quod supposuerat | Every continuum divisible into divisibles
2.1.1.2 | 6.1.1 6.2.1 | eiusdem autem rationis est | ostendit quod eadem ratio est de magnitudine, motu et tempore | The same account for magnitude, motion, and time | B
2.1.1.2.1 | 6.2.1 | ~ | primo proponit intentum | The proposition: magnitude, time, and motion alike composed of indivisibles, or none
2.1.1.2.2 | 6.2.1 6.2.2 | manifestum est autem ex his | secundo probat propositum | Proof that magnitude, motion, and time are alike in composition and division | B
2.1.1.2.2.1 | 6.2.2 | ~ | primo quantum ad magnitudinem et motum | Magnitude and motion | B
2.1.1.2.2.1.1 | 6.2.2 | ~ | primo ponit propositum | The proposition: motion over a magnitude of indivisibles composed of indivisibles
2.1.1.2.2.1.2 | 6.2.2 6.2.3 | ut si ipsa abc | secundo exemplificat | An example: the line abc
2.1.1.2.2.1.3 | 6.2.2 6.2.3 | si igitur praesentis motus | tertio probat | Proof
2.1.1.2.2.1.3.1 | 6.2.3 6.2.4 | ~ | primo praemittit quaedam necessaria ad propositi probationem | Preliminaries: two suppositions
2.1.1.2.2.1.3.2 | 6.2.3 6.2.5 | secundum a igitur | secundo probat quod si magnitudo componitur ex punctis, quod motus componitur non ex motibus, sed ex momentis | Motion over a magnitude of points as composed of momenta, not of motions
2.1.1.2.2.1.3.3 | 6.2.3 6.2.6 | et motum esse aliquid | tertio ostendit esse impossibile quod motus componatur ex momentis | Proof that motion cannot be composed of momenta
2.1.1.2.2.1.3.3.a1 | 6.2.6 | ~ | Quorum primum est | First absurdity | A
2.1.1.2.2.1.3.3.a2 | 6.2.7 | si igitur necesse est | ducit ad secundum inconveniens | Second absurdity | A
2.1.1.2.2.1.3.3.a3 | 6.2.8 | et si indivisibilia | Tertium inconveniens ponit | Third absurdity | A
2.1.1.2.2.2 | 6.2.2 6.3.1 | similiter autem necesse | secundo quantum ad tempus et magnitudinem | Time and magnitude | B
2.1.1.2.2.2.1 | 6.3.1 | ~ | in prima ostendit quod ad divisionem magnitudinis sequitur divisio temporis, et e converso | Division of time following division of magnitude, and conversely | B
2.1.1.2.2.2.1.1 | 6.3.1 | ~ | primo ponit propositum | The proposition
2.1.1.2.2.2.1.2 | 6.3.1 6.3.2 | si enim omnis | secundo demonstrat | Proof of the proposition
2.1.1.2.2.2.1.2.1 | 6.3.2 | ~ | quarum prima sumitur per aeque velocia | Proof from equally swift mobiles
2.1.1.2.2.2.1.2.2 | 6.3.2 6.3.3 | quoniam autem omnis | secunda per velocius et tardius | Proof from the swifter and the slower
2.1.1.2.2.2.1.2.2.1 | 6.3.3 | ~ | primo praemittit quaedam necessaria ad propositum ostendendum | Preliminaries: how the swifter compares with the slower
2.1.1.2.2.2.1.2.2.1.1 | 6.3.3 | ~ | primo ostendit quomodo velocius se habet ad tardius in hoc quod moveatur per maiorem magnitudinem | The swifter as moved over a greater magnitude
2.1.1.2.2.2.1.2.2.1.1.1 | 6.3.3 6.3.4 | ~ | primo proponit propositum, resumens quoddam ex superioribus | The proposition, with every magnitude divisible into magnitudes
2.1.1.2.2.2.1.2.2.1.1.2 | 6.3.3 6.3.5 | sit enim ipsum | secundo demonstrat propositum | Demonstration
2.1.1.2.2.2.1.2.2.1.1.2.1 | 6.3.5 | ~ | primo quod velocius in aequali tempore per maius spatium moveatur | A greater distance in an equal time
2.1.1.2.2.2.1.2.2.1.1.2.2 | 6.3.5 6.3.6 | at vero et in minori | secundo quod etiam in minori tempore per maius spatium movetur | A greater distance in a lesser time
2.1.1.2.2.2.1.2.2.1.2 | 6.3.3 6.3.7 | manifestum autem ex his | secundo quomodo se habeat ad ipsum quantum ad hoc quod est moveri per aequalem magnitudinem | The swifter as moved over an equal magnitude in less time
2.1.1.2.2.2.1.2.2.1.2.1 | 6.3.7 | ~ | primo proponit intentum | The proposition
2.1.1.2.2.2.1.2.2.1.2.2 | 6.3.7 | quoniam enim maiorem | probat propositum duabus rationibus | Proof of the proposition
2.1.1.2.2.2.1.2.2.1.2.2.a1 | 6.3.7 | ~ | probat propositum duabus rationibus | First argument | A
2.1.1.2.2.2.1.2.2.1.2.2.a2 | 6.3.8 | amplius autem si omne | Secundam rationem ponit | Second argument | A
2.1.1.2.2.2.1.2.2.2 | 6.3.3 6.3.9 | quoniam autem omnis quidem motus | secundo probat propositum | Proof that time and magnitude are divided alike
2.1.1.2.2.2.1.2.2.2.1 | 6.3.9 | ~ | primo praemittit quaedam quae sunt necessaria ad sequentem probationem | Preliminaries: all motion in time, and motion possible in any time
2.1.1.2.2.2.1.2.2.2.2 | 6.3.9 6.3.10 | haec autem cum sint | secundo ponit propositum | The proposition
2.1.1.2.2.2.1.2.2.2.3 | 6.3.9 6.3.10 | quoniam enim ostensum est | tertio probat | Proof by alternate division of time and magnitude
2.1.1.2.2.2.1.2.3 | 6.3.2 6.3.11 | amplius autem et ex consuetis | tertia per idem mobile | Proof from one and the same mobile
2.1.1.2.2.2.2 | 6.3.1 6.4.1 | et si quodcumque infinitum est | in secunda ostendit quod ex infinitate unius sequitur infinitas alterius | Infinity of time following infinity of magnitude, and conversely | B
2.1.1.2.2.2.2.1 | 6.4.1 6.4.2 | ~ | primo ponit propositum | The proposition: time and magnitude alike infinite
2.1.1.2.2.2.2.2 | 6.4.1 6.4.3 | unde et Zenonis ratio | secundo ex hoc solvit dubitationem | Solution to Zeno's argument from the infinity of time and magnitude
2.1.1.2.2.2.2.3 | 6.4.1 6.4.4 | neque iam infinitum | tertio probat propositum | Proof of the proposition
2.1.1.2.2.2.2.3.1 | 6.4.4 | ~ | primo resumit propositum | The proposition restated
2.1.1.2.2.2.2.3.2 | 6.4.4 | sit enim magnitudo | secundo probat | Proof
2.1.1.2.2.2.2.3.2.1 | 6.4.4 6.4.5 | ~ | primo quod tempus non potest esse infinitum, si magnitudo sit finita | No infinite time for a finite magnitude
2.1.1.2.2.2.2.3.2.1.a1 | 6.4.5 | ~ | Primum autem ostendit duabus rationibus: quarum prima talis est | First argument | A
2.1.1.2.2.2.2.3.2.1.a2 | 6.4.6 | amplius autem | Secundam rationem ponit | Second argument | A
2.1.1.2.2.2.2.3.2.2 | 6.4.4 6.4.8 | eadem autem demonstratio est | secundo quod e converso, si longitudo sit infinita, tempus non potest esse finitum | No finite time for an infinite length
2.1.2 | 6.1.1 6.4.9 | manifestum igitur ex dictis est | in secunda ostendit nullum continuum indivisibile esse | Proof that no continuum is indivisible | B
2.1.2.1 | 6.4.9 | ~ | primo dicit quod inconveniens sequitur si hoc ponatur | The absurdity: the indivisible divided
2.1.2.2 | 6.4.9 6.4.10 | quoniam enim in omni tempore | secundo ponit demonstrationem ad illud inconveniens ducentem | Demonstration leading to the absurdity
2.2 | 6.1.1 6.5.1 | necesse est autem et ipsum nunc | in secunda ostendit qualiter motus dividatur | How motion is divided | B
2.2.1 | 6.5.1 | ~ | primo praemittit quaedam necessaria ad motus divisionem | Preliminaries to the division of motion | B
2.2.1.1 | 6.5.1 | ~ | primo ostendit quod in indivisibili temporis non contingit esse motum neque quietem | No motion or rest in the indivisible of time
2.2.1.1.1 | 6.5.1 | ~ | primo ostendit quod indivisibile temporis est ipsum nunc | The now as the indivisible of time
2.2.1.1.1.1 | 6.5.1 6.5.2 | ~ | primo ponit quod intendit | The proposition: the now per se indivisible and in every time
2.2.1.1.1.2 | 6.5.1 6.5.3 | est enim aliquid ultimum eius | secundo ponit ea ex quibus probari potest propositum | Grounds of the proof: the now as the last of the past and of the future
2.2.1.1.1.3 | 6.5.1 6.5.4 | necesse est igitur | tertio ostendit id quod ad haec consequitur | What follows: the now as one limit of past and future, and indivisible
2.2.1.1.1.3.1 | 6.5.4 | ~ | primo ostendit, supposito quod nunc sit indivisibile, quod oporteat idem nunc esse quod est terminus praeteriti et terminus futuri | The same now as limit of past and future
2.2.1.1.1.3.1.1 | 6.5.4 | ~ | primo concludit ex dictis | The conclusion
2.2.1.1.1.3.1.2 | 6.5.5 | si enim alterum est | Secundo ibi: si enim alterum est et cetera, probat | Proof of the conclusion
2.2.1.1.1.3.1.2.1 | 6.5.6 | si autem divisibile est | hic consequenter ostendit quod nunc sit indivisibile | Proof that the now is indivisible
2.2.1.1.1.3.1.2.1.a1 | 6.5.6 | ~ | Quarum prima est | First argument | A
2.2.1.1.1.3.1.2.1.a2 | 6.5.6 | simul autem | Secundam rationem ponit | Second argument | A
2.2.1.1.1.3.1.2.1.a3 | 6.5.6 | adhuc autem ipsius nunc | Tertiam rationem ponit | Third argument | A
2.2.1.1.1.3.2 | 6.5.4 6.5.7 | at vero si idem est | secundo ostendit quod e converso, si est idem utrumque nunc, oportet quod nunc sit indivisibile | Conversely, the one now as indivisible
2.2.1.1.2 | 6.5.1 6.5.8 | quod autem nihil in ipso nunc movetur | secundo quod in nunc nihil movetur aut quiescit | Nothing moved or at rest in the now
2.2.1.1.2.1 | 6.5.8 | ~ | primo ostendit de motu | Nothing moved in the now
2.2.1.1.2.2 | 6.5.8 6.5.9 | at vero neque quiescere | secundo de quiete | Nothing at rest in the now
2.2.1.1.2.2.a1 | 6.5.9 | ~ | ostendit idem de quiete tribus rationibus. Quarum prima talis est | First argument | A
2.2.1.1.2.2.a2 | 6.5.9 | amplius si idem | Secundam rationem ponit | Second argument | A
2.2.1.1.2.2.a3 | 6.5.9 | amplius autem quiescere | Tertiam rationem ponit | Third argument | A
2.2.1.2 | 6.5.1 6.5.10 | quod mutatur autem omne | secundo ostendit quod indivisibile non potest moveri | Proof that whatever is changed is divisible
2.2.2 | 6.5.1 6.6.1 | motus autem est divisibilis dupliciter | secundo de ipsa motus divisione determinat | The division of motion itself | B
2.2.2.1 | 6.6.1 | ~ | in prima agit de divisione motus; in secunda ex determinatis | Division of motion and of rest | B
2.2.2.1.1 | 6.6.1 | ~ | in prima determinat de divisione motus; in secunda de divisione quietis | Division of motion | B
2.2.2.1.1.1 | 6.6.1 | ~ | in prima agit de divisione motus; in secunda de finito et infinito circa motum | Division of motion and the order of its parts | B
2.2.2.1.1.1.1 | 6.6.1 | ~ | in prima ostendit quomodo motus dividitur | The ways motion is divided, and what is divided with it | B
2.2.2.1.1.1.1.1 | 6.6.1 6.6.2 | ~ | primo ponit duos modos quibus motus dividitur | The two ways in which motion is divided
2.2.2.1.1.1.1.1.1 | 6.6.1 6.6.2 | ~ | primo ponit modos quibus motus dividitur | The two ways stated: by time and by the motions of the parts of the mobile
2.2.2.1.1.1.1.1.2 | 6.6.1 6.6.3 | sit igitur ipsius quidem ab | secundo exponit eos | The two ways explained
2.2.2.1.1.1.1.1.2.1 | 6.6.3 | ~ | primo ostendit quod motus dividatur secundum partes mobilis | Motion divided by the parts of the mobile
2.2.2.1.1.1.1.1.2.1.a1 | 6.6.3 | ~ | Primum ostendit tribus rationibus: quarum prima talis est | First argument | A
2.2.2.1.1.1.1.1.2.1.a2 | 6.6.4 | amplius autem, si omnis motus | Secundam rationem ponit | Second argument | A
2.2.2.1.1.1.1.1.2.1.a3 | 6.6.5 | amplius autem, si est quidem | Tertiam rationem ponit | Third argument | A
2.2.2.1.1.1.1.1.2.2 | 6.6.3 6.6.6 | alius autem secundum tempus | secundo quod dividatur secundum partes temporis | Motion divided by the parts of time
2.2.2.1.1.1.1.2 | 6.6.1 6.6.7 | quoniam autem omne quod movetur, in aliquo | secundo ostendit quae sunt illa quae simul dividuntur cum motu | Things divided together with motion
2.2.2.1.1.1.1.2.1 | 6.6.7 | ~ | primo ponit quinque quae simul dividuntur | Five things divided together
2.2.2.1.1.1.1.2.1.1 | 6.6.7 | ~ | primo proponit quod intendit | The proposition: time, motion, being moved, the mobile, and that in which motion is
2.2.2.1.1.1.1.2.1.2 | 6.6.7 6.6.8 | accipiatur enim tempus | secundo manifestat propositum | The proposition made plain
2.2.2.1.1.1.1.2.1.2.1 | 6.6.8 | ~ | primo quantum ad hoc quod tempus et motus simul dividuntur | Time and motion divided together
2.2.2.1.1.1.1.2.1.2.1.1 | 6.6.8 | ~ | primo ostendit quod ad divisionem temporis dividitur motus | Motion divided as time is divided
2.2.2.1.1.1.1.2.1.2.1.2 | 6.6.8 | similiter autem et si motus | secundo quod e converso ad divisionem motus dividitur tempus | Time divided as motion is divided
2.2.2.1.1.1.1.2.1.2.2 | 6.6.8 6.6.9 | eodem autem modo | secundo quod motus et ipsum moveri simul dividuntur | Motion and being moved divided together
2.2.2.1.1.1.1.2.1.2.2.1 | 6.6.9 | ~ | primo ostendit quod ipsum moveri dividitur secundum divisionem motus | Being moved divided as motion is divided
2.2.2.1.1.1.1.2.1.2.2.2 | 6.6.9 | est autem et ponentem | secundo quod motus dividitur secundum divisionem eius quod est moveri | Motion divided as being moved is divided
2.2.2.1.1.1.1.2.1.2.3 | 6.6.8 6.6.10 | similiter autem demonstrabitur | tertio ostendit idem de motu et eo in quo est motus | Motion and that in which motion is divided together
2.2.2.1.1.1.1.2.2 | 6.6.7 6.6.11 | et in ipso finita esse | secundo ostendit quod in omnibus praedictis simul invenitur finitum et infinitum | Finite and infinite found together in all five
2.2.2.1.1.1.1.2.3 | 6.6.7 6.6.12 | secutum autem maxime est | tertio ostendit in quo horum primo invenitur divisio et infinitum | That in which division and the infinite are first found: the mobile
2.2.2.1.1.1.2 | 6.6.1 6.7.1 | quoniam autem omne quod mutatur, ex quodam | in secunda agit de ordine partium motus | Order of the parts of motion | B
2.2.2.1.1.1.2.1 | 6.7.1 | ~ | primo inquirit an sit primum in motu | Whether there is a first in motion | B
2.2.2.1.1.1.2.1.1 | 6.7.1 6.7.2 | ~ | primo ostendit quod id in quo primum mutatum est, est indivisibile | That in which something has first been changed as indivisible
2.2.2.1.1.1.2.1.1.1 | 6.7.1 6.7.2 | ~ | primo praemittit quoddam quod est necessarium ad propositi ostensionem | Preliminary: what has been changed as in the term to which
2.2.2.1.1.1.2.1.1.1.1 | 6.7.1 6.7.2 | ~ | primo proponit quod intendit | The proposition
2.2.2.1.1.1.2.1.1.1.2 | 6.7.1 6.7.2 | quod mutatur enim | secundo probat propositum | Proof of the proposition
2.2.2.1.1.1.2.1.1.1.2.a1 | 6.7.2 | ~ | Prima ratio talis est | First argument | A
2.2.2.1.1.1.2.1.1.1.2.a2 | 6.7.3 | amplius autem | Secundam rationem generalem ponit | Second argument | A
2.2.2.1.1.1.2.1.1.2 | 6.7.1 6.7.4 | in quo autem primo mutatum est | secundo ostendit propositum | Proof that the time in which something has first been changed is indivisible
2.2.2.1.1.1.2.1.2 | 6.7.1 6.7.5 | dicitur autem in quo primo mutatum est | secundo ostendit quomodo in motu possit inveniri primum, et quomodo non possit | How a first can and cannot be found in motion
2.2.2.1.1.1.2.1.2.1 | 6.7.5 | ~ | primo proponit veritatem | The truth: a first on the side of the end, none on the side of the beginning
2.2.2.1.1.1.2.1.2.2 | 6.7.5 6.7.6 | sit enim primum | secundo probat | Proof that there is no first on the side of the beginning
2.2.2.1.1.1.2.1.2.2.1 | 6.7.6 | ~ | primo ratione accepta ex parte temporis | Proof from time
2.2.2.1.1.1.2.1.2.2.2 | 6.7.6 6.7.7 | neque igitur in eo quod mutatum est | secundo ex parte mobilis | Proof from the mobile
2.2.2.1.1.1.2.1.2.2.3 | 6.7.6 6.7.8 | ipsum autem quod mutatur | tertio ex parte rei in qua est motus | Proof from that in which motion is
2.2.2.1.1.1.2.2 | 6.7.1 6.8.1 | quoniam autem omne quod mutatur, in tempore mutatur | secundo ostendit quomodo ea quae sunt in motu, praecedunt se invicem | How being changed and having been changed precede each other | B
2.2.2.1.1.1.2.2.1 | 6.8.1 6.8.2 | ~ | primo praemittit quoddam necessarium ad propositum ostendendum | Preliminary: what is changed first in a time is changed in every part of it
2.2.2.1.1.1.2.2.1.a1 | 6.8.2 | ~ | Primo quidem ex definitione eius quod dicitur primum | First argument | A
2.2.2.1.1.1.2.2.1.a2 | 6.8.2 | ~ | Secundo probat idem per rationem | Second argument | A
2.2.2.1.1.1.2.2.2 | 6.8.1 6.8.3 | ostenso autem hoc | secundo ostendit propositum | Proof that each precedes the other
2.2.2.1.1.1.2.2.2.1 | 6.8.3 6.8.4 | ~ | primo inducit demonstrationes ad propositum ostendendum | Demonstrations
2.2.2.1.1.1.2.2.2.1.1 | 6.8.3 6.8.4 | ~ | primo ostendit quod ante omne moveri praecedit mutatum esse | Having been changed as preceding all being changed
2.2.2.1.1.1.2.2.2.1.1.a1 | 6.8.4 | ~ | Primum ostendit tribus rationibus: quarum prima talis est | First argument | A
2.2.2.1.1.1.2.2.2.1.1.a2 | 6.8.5 | amplius autem et si in omni | Secundam rationem ponit | Second argument | A
2.2.2.1.1.1.2.2.2.1.1.a3 | 6.8.6 | amplius autem si id quod continue mutatur | Tertiam rationem ponit | Third argument | A
2.2.2.1.1.1.2.2.2.1.2 | 6.8.3 6.8.7 | non solum autem quod mutatur | secundo quod e converso ante quodlibet mutatum esse praecedit moveri | Being changed as preceding all having been changed
2.2.2.1.1.1.2.2.2.1.2.1 | 6.8.7 | ~ | primo ex parte temporis | Proof from time
2.2.2.1.1.1.2.2.2.1.2.1.1 | 6.8.7 | ~ | primo proponit propositum | The proposition
2.2.2.1.1.1.2.2.2.1.2.1.2 | 6.8.7 6.8.8 | omne enim quod ex quodam | secundo demonstrat quoddam necessarium ad probandum propositum | Preliminary: whatever changes from something to something changes in time
2.2.2.1.1.1.2.2.2.1.2.1.3 | 6.8.7 6.8.10 | quoniam igitur | tertio inducit probationem principalis propositi | Proof of the principal proposition
2.2.2.1.1.1.2.2.2.1.2.2 | 6.8.7 6.8.11 | amplius autem in magnitudine | secundo ex parte rei secundum quam est motus | Proof from that according to which there is motion
2.2.2.1.1.1.2.2.2.1.2.2.1 | 6.8.11 | ~ | primo quantum ad motus qui sunt in quantitate | In motions of quantity
2.2.2.1.1.1.2.2.2.1.2.2.2 | 6.8.11 6.8.12 | eadem enim demonstratio est | secundo quantum ad alias mutationes | In the other changes
2.2.2.1.1.1.2.2.2.2 | 6.8.3 6.8.13 | quare necesse est | secundo concludit veritatem determinatam | The truth concluded
2.2.2.1.1.1.2.2.2.2.1 | 6.8.13 | ~ | primo in communi | The truth concluded in general
2.2.2.1.1.1.2.2.2.2.2 | 6.8.13 6.8.14 | manifestum igitur | secundo specialiter quantum ad generationem et corruptionem | The truth concluded in generation and corruption
2.2.2.1.1.2 | 6.6.1 6.9.1 | quoniam autem omne quod movetur, in tempore movetur | in secunda de finito et infinito circa motum | Finite and infinite in motion | B
2.2.2.1.1.2.1 | 6.9.1 | ~ | primo ostendit quod infinitum similiter invenitur in magnitudine et tempore | Finite and infinite alike in magnitude and time
2.2.2.1.1.2.1.1 | 6.9.1 | ~ | primo ostendit quod si magnitudo est finita, tempus non potest esse infinitum | No infinite time over a finite magnitude
2.2.2.1.1.2.1.1.1 | 6.9.1 6.9.2 | ~ | primo proponit quod intendit | The proposition
2.2.2.1.1.2.1.1.2 | 6.9.1 6.9.3 | quod igitur si aliquid moveatur | secundo probat propositum | Proof of the proposition
2.2.2.1.1.2.1.1.2.1 | 6.9.3 | ~ | primo si detur mobile quod aeque velociter moveatur per totam magnitudinem | Proof for a mobile moved at equal speed
2.2.2.1.1.2.1.1.2.2 | 6.9.3 6.9.4 | sed si non sit | secundo si non uniformiter et regulariter moveatur | Proof for a mobile not moved uniformly
2.2.2.1.1.2.1.2 | 6.9.1 6.9.5 | eadem autem ratio | secundo quod e converso si tempus est finitum, quod magnitudo non potest esse infinita | No infinite magnitude in a finite time
2.2.2.1.1.2.2 | 6.9.1 6.9.6 | demonstratis autem his | secundo quod similiter cum his invenitur etiam in mobili | Finite and infinite alike in the mobile
2.2.2.1.1.2.2.1 | 6.9.6 | ~ | primo ostendit quod mobile non est infinitum, si tempus et magnitudo sint finita | No infinite mobile with finite time and magnitude
2.2.2.1.1.2.2.1.a1 | 6.9.6 | ~ | Primum ostendit duabus rationibus | First argument | A
2.2.2.1.1.2.2.1.a2 | 6.9.7 | quoniam autem finitum | Secundam rationem ponit | Second argument | A
2.2.2.1.1.2.2.2 | 6.9.6 6.9.8 | at vero neque infinitum | secundo quod mobile non est infinitum, si magnitudo sit infinita et tempus finitum | No infinite mobile with infinite magnitude and finite time
2.2.2.1.1.2.2.3 | 6.9.6 6.9.9 | amplius autem et tempore | tertio quod mobile non potest esse infinitum, si magnitudo sit finita et tempus infinitum | No infinite mobile with finite magnitude and infinite time
2.2.2.1.1.2.3 | 6.9.1 6.9.10 | quoniam autem neque finitum | tertio quod similiter invenitur in motu | Finite and infinite alike in motion
2.2.2.1.2 | 6.6.1 6.10.1 | quoniam autem omne aut movetur | in secunda de divisione quietis | Division of rest | B
2.2.2.1.2.1 | 6.10.1 | ~ | primo determinat ea quae pertinent ad stationem | Coming to rest
2.2.2.1.2.1.1 | 6.10.1 6.10.2 | ~ | primo ostendit quod omne quod stat, movetur | Whatever is coming to rest as being moved
2.2.2.1.2.1.2 | 6.10.1 6.10.3 | hoc autem demonstrato | secundo quod omne quod stat, stat in tempore | Whatever is coming to rest as coming to rest in time
2.2.2.1.2.1.2.a1 | 6.10.3 | ~ | quarum prima talis est | First argument | A
2.2.2.1.2.1.2.a2 | 6.10.3 | ~ | Secunda ratio est | Second argument | A
2.2.2.1.2.1.3 | 6.10.1 6.10.4 | in quo autem tempore | tertio ostendit quomodo primum dicatur in statione | How a first is said in coming to rest
2.2.2.1.2.1.3.1 | 6.10.4 | ~ | primo ostendit qualiter dicatur aliquid stare in aliquo tempore primo | Coming to rest first in a time: in every part of it
2.2.2.1.2.1.3.2 | 6.10.4 6.10.5 | sicut autem quod movetur | secundo ostendit quod in statione non est accipere aliquam primam partem | No first part in coming to rest
2.2.2.1.2.2 | 6.10.1 6.10.6 | neque igitur quiescens | secundo ea quae pertinent ad quietem | Rest
2.2.2.1.2.2.1 | 6.10.6 | ~ | primo ostendit quod non est accipere primum in quiete | No first in rest
2.2.2.1.2.2.1.a1 | 6.10.6 | ~ | Quarum prima est | First argument | A
2.2.2.1.2.2.1.a2 | 6.10.6 | ~ | Secunda ratio est | Second argument | A
2.2.2.1.2.2.2 | 6.10.6 6.10.7 | quoniam autem omne quod movetur | secundo ponit quandam considerationem, per quam motus a quiete distinguitur | What is moved as never in one and the same state through a time: motion distinguished from rest
2.2.2.1.2.2.2.1 | 6.10.7 | ~ | primo ponit eam | The point stated
2.2.2.1.2.2.2.2 | 6.10.7 6.10.8 | quiescere enim est | secundo probat | Proof
2.2.2.2 | 6.6.1 6.11.1 | Zeno autem male ratiocinatur | in secunda ex determinatis excludit quosdam errores circa motum | Errors about motion excluded | B
2.2.2.2.1 | 6.11.1 | ~ | primo solvit rationes Zenonis, negantis totaliter motum esse | Solution to Zeno's arguments against all motion | B
2.2.2.2.1.1 | 6.11.1 6.11.2 | ~ | primo ponit quandam rationem Zenonis et solvit eam | Zeno's argument from the arrow, and its solution
2.2.2.2.1.2 | 6.11.1 6.11.3 | quatuor autem sunt rationes | secundo explicat omnes rationes eius per ordinem | All Zeno's arguments in order, and their solution
2.2.2.2.1.2.1 | 6.11.3 6.11.4 | ~ | primo manifestat quomodo destruebat per suas rationes motum localem | Zeno's four arguments against local motion | U=a counted series, but the fourth is itself divided, so the four are parts, not listed members
2.2.2.2.1.2.1.1 | 6.11.4 | ~ | Quarum prima talis est | Zeno's first argument: the halving of the distance
2.2.2.2.1.2.1.2 | 6.11.5 | secunda autem vocata | Secundam rationem ponit | Zeno's second argument: the Achilles
2.2.2.2.1.2.1.3 | 6.11.7 | tertia autem | Tertiam rationem ponit | Zeno's third argument: the arrow in flight at rest
2.2.2.2.1.2.1.4 | 6.11.8 | quarta autem | Quartam rationem ponit | Zeno's fourth argument: equal masses passing in the stadium
2.2.2.2.1.2.1.4.1 | 6.11.8 | ~ | primo ponit rationem | The fourth argument stated
2.2.2.2.1.2.1.4.2 | 6.11.8 6.11.9 | est autem deceptio | secundo solutionem | Solution to the fourth argument
2.2.2.2.1.2.1.4.3 | 6.11.8 6.11.10 | ut sint stantes aequales magnitudines | tertio manifestat per exempla | The solution made plain by example
2.2.2.2.1.2.2 | 6.11.3 6.11.11 | neque igitur secundum mutationem | secundo quomodo destruebat alias species mutationum | Zeno's argument against change between contradictories, and its solution
2.2.2.2.1.2.3 | 6.11.3 6.11.12 | iterum autem in circulo | tertio quomodo destruebat specialiter motum circularem | Zeno's argument against circular motion, and its solution
2.2.2.2.2 | 6.11.1 6.12.1 | ostensis autem his | secundo ostendit quod indivisibile non movetur, contra Democritum | Proof against Democritus that the indivisible is not moved | B
2.2.2.2.2.1 | 6.12.1 | ~ | primo proponit intentionem | The intention: the impartible moved only per accidens
2.2.2.2.2.2 | 6.12.1 6.12.5 | mutetur enim ex ab in bc | secundo probat propositum | Proof that the impartible is not moved
2.2.2.2.2.2.a1 | 6.12.5 | ~ | probat propositum tribus rationibus. Quarum prima talis est | First argument | A
2.2.2.2.2.2.a2 | 6.12.6 | amplius autem ex his | Secundam rationem ponit | Second argument | A
2.2.2.2.2.2.a3 | 6.12.7 | amplius autem si omne | Tertiam rationem ponit | Third argument | A
2.2.2.2.3 | 6.11.1 6.13.1 | mutatio autem | tertio ostendit mutationem omnem esse finitam, contra Heraclitum | Proof against Heraclitus that every change is finite | B
2.2.2.2.3.1 | 6.13.1 6.13.2 | ~ | primo ostendit quod nulla mutatio est infinita secundum propriam speciem | No change infinite in its own species
2.2.2.2.3.1.1 | 6.13.1 6.13.2 | ~ | primo ostendit quod mutatio non est infinita secundum speciem in aliis mutationibus praeter motum localem | No infinite change other than local motion
2.2.2.2.3.1.2 | 6.13.1 6.13.3 | loci autem mutatio | secundo ostendit idem in motu locali | No infinite local motion
2.2.2.2.3.2 | 6.13.1 6.13.5 | sed si sic contingit | secundo ostendit quomodo possit esse infinita tempore | How motion can be infinite in time
# ---------------- Book VII ----------------
3 | 7.1.1 | ~ | In prima ostendit esse primum motum et primum motorem | Existence of a first motion and a first mover | B
3.1 | 7.1.1 | ~ | In prima parte ostendit esse primum motum et primum motorem | Proof that there is a first motion and a first mover | B
3.1.1 | 7.1.1 7.1.2 | ~ | primo praemittit quoddam quo indiget ad propositum ostendendum | Preliminary: whatever is moved is moved by another | B
3.1.1.1 | 7.1.2 | ~ | primo quidem excludendo illud, unde maxime videri posset quod aliquid non ab alio moveatur | Exclusion of what most makes a thing seem not moved by another
3.1.1.2 | 7.1.2 7.1.3 | amplius quod a seipso movetur | secundo directe ostendendo quod nihil potest a seipso moveri | Direct proof that nothing is moved by itself
3.1.2 | 7.1.1 7.2.1 | quoniam autem omne quod movetur | secundo ostendit propositum | Proof of a first mover from the impossibility of an infinite series of movers | B
3.1.2.1 | 7.2.1 | ~ | primo proponit quod intendit | The proposition: whatever is moved in place is moved by another, and there is a first mover
3.1.2.2 | 7.2.1 7.2.2 | si enim non est, sed in infinitum procedet | secundo probat propositum | Proof of the proposition
3.1.2.2.1 | 7.2.2 | ~ | primo inducit probationem | The proof: an infinite motion in a finite time
3.1.2.2.2 | 7.2.2 7.2.3 | sic igitur videtur | secundo ostendit probationem esse insufficientem | The proof as not yet sufficient
3.1.2.2.3 | 7.2.2 7.2.4 | sed si id quod movetur | tertio supplet quoddam per quod ratio fortificatur | The proof made sufficient: movers and moved touching or continuous
3.1.2.2.3.1 | 7.2.4 | ~ | primo quomodo habeat efficaciam ex suppositione facta | Force of the proof on the supposition made
3.1.2.2.3.2 | 7.2.4 7.2.5 | nihil autem differat | secundo quomodo habeat efficaciam simpliciter | Force of the proof _simpliciter_
3.1.3 | 7.1.1 7.3.1 | primum autem movens | tertio manifestat quoddam quod supposuerat | Proof that the mover and the moved are together | B
3.1.3.1 | 7.3.1 | ~ | primo ostendit propositum | Mover and moved together in each species of motion | B
3.1.3.1.1 | 7.3.1 | ~ | primo proponit intentum | The proposition: nothing between mover and moved
3.1.3.1.2 | 7.3.1 7.3.2 | quoniam autem tres sunt motus | secundo probat propositum | Proof of the proposition
3.1.3.1.2.1 | 7.3.2 | ~ | primo enumerat species motus | The three species of motion
3.1.3.1.2.2 | 7.3.2 7.3.3 | omne igitur quod fertur | secundo in singulis probat propositum | Proof in each species of motion
3.1.3.1.2.2.1 | 7.3.3 | ~ | primo in motu locali | Mover and moved together in local motion
3.1.3.1.2.2.1.1 | 7.3.3 | ~ | primo ostendit propositum in quibus magis est manifestum | In things moved by themselves
3.1.3.1.2.2.1.2 | 7.3.3 7.3.4 | quod autem ab alio movetur | secundo in quibus magis latet | In things moved by another
3.1.3.1.2.2.1.2.1 | 7.3.4 | ~ | primo distinguit modos quibus aliquid contingit ab altero moveri | The ways of being moved by another
3.1.3.1.2.2.1.2.1.1 | 7.3.4 | ~ | Primo dividit modos quibus aliquid movetur ab altero | The four ways: pushing, pulling, carrying, and twirling
3.1.3.1.2.2.1.2.1.2 | 7.3.5 | pulsionis igitur | Secundo ibi: pulsionis igitur et cetera, manifestat praemissos quatuor modos | The four ways made plain
3.1.3.1.2.2.1.2.1.2.1 | 7.3.5 | ~ | Et primo manifestat pulsionem | Pushing
3.1.3.1.2.2.1.2.1.2.2 | 7.3.6 | vectio autem | Secundo ibi: vectio autem et cetera, manifestat de vectione | Carrying
3.1.3.1.2.2.1.2.1.2.3 | 7.3.7 | tractio autem | Tertio ibi: tractio autem et cetera, manifestat tertium modum | Pulling
3.1.3.1.2.2.1.2.1.2.4 | 7.3.10 | vertigo autem | manifestat quid sit vertigo | Twirling
3.1.3.1.2.2.1.2.2 | 7.3.4 7.3.11 | manifestum igitur est | secundo reducit eos ad duos | The four ways reduced to pushing and pulling
3.1.3.1.2.2.1.2.3 | 7.3.4 7.3.12 | hoc autem manifestum | tertio in illis duobus probat propositum | Mover and moved together in pushing and pulling
3.1.3.1.2.2.1.2.3.1 | 7.3.12 | ~ | primo ponit duas rationes ad propositum ostendendum | Two arguments for mover and moved together in pushing and pulling
3.1.3.1.2.2.1.2.3.1.a1 | 7.3.12 | ~ | Prima autem ratio sumitur ex definitione utriusque motus | First argument | A
3.1.3.1.2.2.1.2.3.1.a2 | 7.3.12 | ~ | Secunda ratio sumitur ex congregatione et disgregatione | Second argument | A
3.1.3.1.2.2.1.2.3.2 | 7.3.12 7.3.13 | proiectio autem | secundo excludit obiectionem | Removal of an objection from things thrown
3.1.3.1.2.2.2 | 7.3.3 7.4.1 | at vero neque alterati | secundo in motu alterationis | Mover and moved together in alteration
3.1.3.1.2.2.2.1 | 7.4.1 | ~ | Et hoc probat primo per inductionem | Proof by induction
3.1.3.1.2.2.2.2 | 7.4.2 | quale enim alteratur | Secundo ibi: quale enim alteratur et cetera, probat idem per rationem | Proof by reason: alteration as by sensible qualities
3.1.3.1.2.2.3 | 7.3.3 7.4.4 | et quod augetur et augens | tertio in motu augmenti et decrementi | Mover and moved together in increase and decrease
3.1.3.2 | 7.3.1 7.5.1 | quoniam autem quae alterantur | secundo probat quoddam, quod in hac probatione supponit | Proof that all alteration is by sensible qualities | B
3.1.3.2.1 | 7.5.1 | ~ | primo proponit quod intendit | The proposition
3.1.3.2.2 | 7.5.1 7.5.2 | aliorum enim maxime | secundo probat propositum | Proof of the proposition
3.1.3.2.2.1 | 7.5.2 | ~ | Quod quidem primo ponit | The argument from the stronger case: changes of figure and habit as following on alteration
3.1.3.2.2.2 | 7.5.2 7.5.3 | ex quo quidem enim | secundo quaedam quae supponit probat | Proof of what the argument supposes
3.1.3.2.2.2.1 | 7.5.3 | ~ | primo quod non sit alteratio in quarta specie qualitatis | No alteration in the fourth species of quality: figure and shape
3.1.3.2.2.2.1.a1 | 7.5.3 | ~ | Circa primum ponit duas rationes: quarum prima sumitur ex modo loquendi | First argument | A
3.1.3.2.2.2.1.a2 | 7.5.4 | amplius et aliter | Secundam rationem ponit | Second argument | A
3.1.3.2.2.2.2 | 7.5.3 7.5.6 | neque enim in habitibus | secundo quod non sit in prima | No alteration in the first species of quality: habits and dispositions
3.1.3.2.2.2.2.1 | 7.5.6 | ~ | primo quantum ad habitus et dispositiones corporis | No alteration in habits and dispositions of the body
3.1.3.2.2.2.2.2 | 7.5.6 7.6.1 | neque itaque circa animae virtutes | secundo quantum ad habitus et dispositiones animae | No alteration in habits and dispositions of the soul
3.1.3.2.2.2.2.2.1 | 7.6.1 | ~ | primo quantum ad partem appetitivam | No alteration in the habits of the appetitive part
3.1.3.2.2.2.2.2.1.1 | 7.6.1 7.6.2 | ~ | primo ostendit quod non est alteratio primo et per se in transmutatione virtutis et malitiae | Change of virtue and vice as not alteration per se
3.1.3.2.2.2.2.2.1.2 | 7.6.1 7.6.3 | fit quidem igitur | secundo quod transmutatio virtutis et malitiae consequitur ad quandam alterationem | Change of virtue and vice as following on an alteration
3.1.3.2.2.2.2.2.1.2.1 | 7.6.3 | ~ | Et primo proponit quod intendit | The proposition
3.1.3.2.2.2.2.2.1.2.2 | 7.6.3 | quod autem alteretur | probat propositum | Proof of the proposition
3.1.3.2.2.2.2.2.1.2.2.a1 | 7.6.3 | ~ | Primo quidem secundum duas opiniones hominum de virtute et malitia | First argument | A
3.1.3.2.2.2.2.2.1.2.2.a2 | 7.6.4 | et totam moralem | Secundo ibi: et totam moralem et cetera, probat idem sic | Second argument | A
3.1.3.2.2.2.2.2.2 | 7.6.1 7.6.5 | at vero neque in intellectiva parte | secundo quantum ad partem intellectivam | No alteration in the intellective part
3.1.3.2.2.2.2.2.2.1 | 7.6.5 | ~ | primo probat hoc in generali | No alteration in the intellective part, in general
3.1.3.2.2.2.2.2.2.2 | 7.6.5 7.6.6 | neque igitur actus | secundo in speciali | No alteration in the intellective part, in particular
3.1.3.2.2.2.2.2.2.2.1 | 7.6.6 | ~ | primo quantum ad considerationem iam habentis scientiam | In the use of knowledge already had
3.1.3.2.2.2.2.2.2.2.2 | 7.6.6 7.6.7 | quae autem ex principio | secundo quantum ad primam scientiae acceptionem | In the first acquiring of knowledge
3.2 | 7.1.1 7.7.1 | dubitabit autem utique | in secunda parte determinat de comparatione motuum ad invicem | Comparison of motions with each other | B
3.2.1 | 7.7.1 | ~ | primo enim ostendit qui motus sint comparabiles ad invicem | Which motions are comparable with each other | B
3.2.1.1 | 7.7.1 | ~ | primo movet dubitationem | The doubt whether every motion is comparable with every other
3.2.1.2 | 7.7.1 7.7.2 | si ergo cum in aequali | secundo obiicit ad partes dubitationis | Arguments on the parts of the doubt
3.2.1.2.1 | 7.7.2 | ~ | primo quantum ad comparationem alterationis et loci mutationis | Alteration and local motion as not comparable
3.2.1.2.2 | 7.7.2 7.7.3 | in circulo autem et recto | secundo quantum ad comparationem motus circularis et recti | Circular and straight motion compared
3.2.1.2.2.1 | 7.7.3 | ~ | primo obiicit ad hoc quod motus circularis sit aeque velox motui recto | Objection to circular motion as equal in speed to straight motion
3.2.1.2.2.1.1 | 7.7.3 | ~ | primo obiicit ad propositum | The objection
3.2.1.2.2.1.2 | 7.7.3 7.7.4 | amplius nihil differt | secundo excludit cavillosam responsionem | Exclusion of a quibbling reply
3.2.1.2.2.2 | 7.7.3 7.7.5 | at vero si sunt comparabilia | secundo obiicit in contrarium | Objection to the contrary
3.2.1.3 | 7.7.1 7.7.6 | sed quaecumque non aequivoca | tertio dubitationem solvit | Solution to the doubt
3.2.1.3.1 | 7.7.6 7.7.7 | ~ | primo inquirit in communi quid cui sit comparabile | What is comparable with what, in general
3.2.1.3.1.1 | 7.7.6 7.7.7 | ~ | primo ponit unum quod requiritur ad comparationem | First requirement for comparison: things not equivocal
3.2.1.3.1.1.1 | 7.7.6 7.7.7 | ~ | primo ponit quid requiratur ad comparationem | Things not equivocal as comparable
3.2.1.3.1.1.2 | 7.7.6 7.7.8 | aut primum quidem | secundo obiicit in contrarium | Objection: things not equivocal yet not comparable
3.2.1.3.1.1.3 | 7.7.6 7.7.9 | aut et in his eadem ratio | tertio solvit | Solution to the objection
3.2.1.3.1.1.3.1 | 7.7.9 | ~ | primo ponit solutionem | The solution: "much" and "double" as equivocal
3.2.1.3.1.1.3.2 | 7.7.9 7.7.10 | quoniam propter quid | secundo confirmat eam, quandam quaestionem movendo | The solution confirmed by a question
3.2.1.3.1.2 | 7.7.6 7.7.10 | aut quia sunt in alio | secundo secundum | Second requirement for comparison: one first subject
3.2.1.3.1.2.1 | 7.7.10 | ~ | primo ponit secundum quod requiritur ad comparationem | The second requirement stated
3.2.1.3.1.2.2 | 7.7.10 7.7.11 | aut manifestum est | secundo ostendit quod nec istud sufficit | The second requirement as not enough
3.2.1.3.1.2.2.a1 | 7.7.11 | ~ | ostendit quod nec hoc sufficit, duabus rationibus. Quarum prima est | First argument | A
3.2.1.3.1.2.2.a2 | 7.7.11 | amplius susceptivum | Secunda ratio, quam ponit | Second argument | A
3.2.1.3.1.3 | 7.7.6 7.7.12 | sic ergo non solum oportet | tertio concludit tertium | Third requirement for comparison: no difference of species
3.2.1.3.2 | 7.7.6 7.8.1 | sic et circa motum | secundo adaptat ad propositum | Comparability applied to motions
3.2.1.3.2.1 | 7.8.1 | ~ | Et primo in communi | Comparable motions in general: one species
3.2.1.3.2.2 | 7.8.1 7.8.2 | si autem aliud | secundo comparando motus diversorum generum | Motions of different genera as not comparable
3.2.1.3.2.3 | 7.8.1 7.8.3 | quare si quae in aequali | tertio comparando motus unius generis ad invicem | Motions of one genus compared
3.2.1.3.2.3.1 | 7.8.3 | ~ | Et primo quantum ad loci mutationem | Local motions compared
3.2.1.3.2.3.1.1 | 7.8.3 7.8.4 | ~ | primo ostendit quid requiritur ad hoc quod duo motus locales sint ad invicem comparabiles | What two local motions require to be comparable
3.2.1.3.2.3.1.1.1 | 7.8.3 7.8.4 | ~ | primo concludit inconveniens quod sequeretur si omnes loci mutationes essent comparabiles | The absurdity if all local motions were comparable: straight equal to circular
3.2.1.3.2.3.1.1.2 | 7.8.3 7.8.5 | utrum ergo causa | secundo assignat causam quare non sint comparabiles | Why straight and circular motions are not comparable
3.2.1.3.2.3.1.2 | 7.8.3 7.8.6 | aliquando autem in quo | secundo excludit quoddam quod videbatur ad hoc requiri | Exclusion of a seeming requirement: sameness of the means of motion
3.2.1.3.2.3.1.3 | 7.8.3 7.8.7 | quare quae in aequali tempore | tertio concludit principale intentum | Conclusion on local motions equally swift
3.2.1.3.2.3.1.3.1 | 7.8.7 | ~ | primo concludit principale propositum | Local motions equally swift: equal magnitude, one in species, in equal time
3.2.1.3.2.3.1.3.2 | 7.8.7 7.8.8 | et significat ratio haec | secundo elicit quoddam consideratione dignum ex conclusione praemissa | A point worth noting: the genus not one _simpliciter_
3.2.1.3.2.3.1.3.3 | 7.8.7 7.8.9 | quando igitur altera est species | tertio inquirit de diversitate speciei | How difference of species is to be judged
3.2.1.3.2.3.2 | 7.8.3 7.8.10 | de alteratione autem quomodo | secundo quantum ad alterationem | Alterations compared
3.2.1.3.2.3.2.1 | 7.8.10 | ~ | primo ostendit quod una alteratio est aeque velox alteri | One alteration as equally swift with another
3.2.1.3.2.3.2.2 | 7.8.10 7.8.11 | sed quid alteratum est | secundo inquirit secundum quid aequalitas velocitatis attendatur in alteratione | What equal speed in alteration depends on
3.2.1.3.2.3.2.2.1 | 7.8.11 | ~ | primo ponit responsionem ad quaestionem | The answer: the same thing altered in equal time
3.2.1.3.2.3.2.2.2 | 7.8.12 | utrum ergo | Secundo ibi: utrum ergo et cetera, movet quaestionem circa positam solutionem | The question whether sameness is taken from the affection or from the subject
3.2.1.3.2.3.2.2.3 | 7.8.13 | hic igitur | solvit quaestionem quantum ad unam partem | Solution as to the affection: the same quality, equally present
3.2.1.3.2.3.2.2.4 | 7.8.14 | sed utrum oporteat | determinata una parte quaestionis quam moverat, quaerit de alia | The question as to the subject: equal alteration by equal parts altered
3.2.1.3.2.3.3 | 7.8.3 7.8.15 | et in generatione autem | tertio quantum ad generationem et corruptionem | Generations and corruptions compared
3.2.1.3.2.3.3.1 | 7.8.15 | ~ | primo secundum opinionem propriam | Generations compared by sameness of what is generated
3.2.1.3.2.3.3.2 | 7.8.15 7.8.16 | et si est numerus substantia | secundo secundum opinionem Platonis | Generations compared on Plato's opinion that number is substance
3.2.2 | 7.7.1 7.9.1 | quoniam autem movens movet | secundo qualiter motus ad invicem comparentur | How motions are compared | B
3.2.2.1 | 7.9.1 | ~ | primo in motu locali | How local motions are compared
3.2.2.1.1 | 7.9.1 | ~ | primo ponit ea secundum quae oportet comparari motus locales ad invicem | What local motions are compared by: mover, mobile, time, and distance
3.2.2.1.2 | 7.9.1 7.9.2 | si igitur a quod est movens | secundo accipit regulas comparationis secundum praedicta | The rules of comparison for local motions
3.2.2.1.2.1 | 7.9.2 | ~ | primo secundum divisionem mobilis | Rules by division of the mobile
3.2.2.1.2.2 | 7.9.2 7.9.3 | et si eadem potentia | secundo quando movens dividitur | Rules on the part of the mover
3.2.2.1.2.2.1 | 7.9.3 | ~ | primo secundum divisionem moventis | Rules by division of the mover
3.2.2.1.2.2.1.1 | 7.9.3 | ~ | primo ponit comparationem veram | The true comparison
3.2.2.1.2.2.1.2 | 7.9.3 7.9.4 | et si e ipsum z | secundo removet comparationes falsas | Two false comparisons removed
3.2.2.1.2.2.1.2.a1 | 7.9.4 | ~ | Quarum prima est, quod addatur ad mobile, et non addatur ad potentiam moventem | First false comparison | A
3.2.2.1.2.2.1.2.a2 | 7.9.4 | si vero a | Secunda falsa comparatio est | Second false comparison | A
3.2.2.1.2.2.1.3 | 7.9.3 7.9.5 | propter hoc Zenonis ratio | tertio ex hoc solvit rationem Zenonis | Solution to Zeno's argument about the grain of millet
3.2.2.1.2.2.2 | 7.9.3 7.9.6 | si vero duo et utrumque | secundo secundum oppositam congregationem | Rules by combination of movers
3.2.2.2 | 7.9.1 7.9.7 | sic igitur est in alteratione | secundo in aliis motibus | How the other motions are compared
3.2.2.2.1 | 7.9.7 | ~ | primo ostendit divisibilitatem eorum secundum quae attenduntur comparationes motuum | Divisibility of the things the comparison regards
3.2.2.2.2 | 7.9.7 7.9.8 | in duplo duplum | secundo ponit comparationes veras | The true comparisons
3.2.2.2.3 | 7.9.7 7.9.9 | si autem alterans | tertio removet comparationes falsas | A false comparison removed
# ---------------- Book VIII ----------------
4 | 7.1.1 8.1.1 | utrum autem factus sit aliquando | In secunda inquirit qualis sit motus primus et primus motor | What the first motion and the first mover are | B
4.1 | 8.1.1 | ~ | in prima praemittit quoddam quod est necessarium ad sequentem investigationem, scilicet motum esse sempiternum | Preliminary: motion as everlasting | B
4.1.1 | 8.1.1 | ~ | primo movet dubitationem | The question whether motion ever began and will ever cease | B
4.1.1.1 | 8.1.1 8.1.2 | ~ | primo proponit dubitationem | The question proposed
4.1.1.1.1 | 8.1.1 8.1.2 | ~ | primo proponit dubitationem de qua investigare intendit | The question stated
4.1.1.1.2 | 8.1.1 8.1.3 | esse quidem igitur | secundo respondet tacitae quaestioni | Reply to an unspoken question: motion as in things
4.1.1.2 | 8.1.1 8.1.4 | sed quanti quidem | secundo ponit opiniones ad utramque partem | Opinions on both sides of the question
4.1.1.2.1 | 8.1.4 | ~ | primo ponit opiniones dicentium motum semper esse | Opinions that motion always is
4.1.1.2.2 | 8.1.4 8.1.5 | quicumque autem | secundo opiniones ponentium motum non semper esse | Opinions that motion is not always
4.1.1.3 | 8.1.1 8.1.6 | considerandum igitur de hoc | tertio ostendit utilitatem huius considerationis | Usefulness of the question, for natural science and for the science of the first principle
4.1.2 | 8.1.1 8.2.1 | incipiemus autem primum | secundo ostendit veritatem secundum suam opinionem | Proof that motion is everlasting | B
4.1.2.1 | 8.2.1 | ~ | primo ponit rationes ad ostendendum sempiternitatem motus | Arguments that motion is everlasting | B
4.1.2.1.1 | 8.2.1 | ~ | primo ostendit quod motus semper fuit | Motion as having always been
4.1.2.1.1.1 | 8.2.1 8.2.2 | ~ | primo ostendit propositum ratione accepta ex parte motus | Argument from motion
4.1.2.1.1.1.1 | 8.2.1 8.2.2 | ~ | primo praemittit quoddam quod est necessarium ad probationem sequentem | Preliminary: motion requires things able to be moved and to move
4.1.2.1.1.1.2 | 8.2.1 8.2.6 | ergo et hoc necessarium est | secundo inducit probationem ad propositum ostendendum | The proof: a change before the first change
4.1.2.1.1.1.3 | 8.2.1 8.2.7 | alia quidem movent singulariter | tertio ostendit necessitatem rationis inductae | The necessity of the proof
4.1.2.1.1.1.3.1 | 8.2.7 | ~ | primo praemittit quoddam quod est necessarium ad propositum | Preliminary: movers that move in one way and movers that move to contraries
4.1.2.1.1.1.3.2 | 8.2.7 8.2.8 | sed igitur quaecumque possibilia sunt | secundo inducit propositam probationem | The necessity proved
4.1.2.1.1.2 | 8.2.1 8.2.9 | adhuc autem prius et posterius | secundo ratione accepta ex parte temporis | Argument from time
4.1.2.1.1.2.1 | 8.2.9 | ~ | Et primo praemittit duo quae sunt necessaria ad sequentem probationem | Two preliminaries: no before and after without time, no time without motion
4.1.2.1.1.2.2 | 8.2.10 | si igitur tempus | Secundo ibi: si igitur tempus et cetera, concludit quandam conditionalem | The conditional: if time always is, motion always is
4.1.2.1.1.2.3 | 8.2.11 | at vero de tempore | Tertio ibi: at vero de tempore et cetera, probat antecedens praedictae conditionalis dupliciter | Proof that time always is
4.1.2.1.1.2.3.1 | 8.2.11 | ~ | Primo quidem per opiniones aliorum | Proof from others' opinions
4.1.2.1.1.2.3.2 | 8.2.12 | si igitur impossibile | Secundo ibi: si igitur impossibile et cetera, probat idem per rationem | Proof by reason: every now a beginning and an end
4.1.2.1.2 | 8.2.1 8.2.15 | eadem autem ratio est | secundo quod semper erit | Motion as always going to be
4.1.2.2 | 8.2.1 8.3.1 | sed non aliquando | secundo ponit rationes contra opiniones philosophorum contrarium opinantium | Arguments against Empedocles and Anaxagoras, who held the contrary | B
4.1.2.2.1 | 8.3.1 | ~ | primo ponit rationem contra eorum positionem | Against their position: a fiction without reason
4.1.2.2.2 | 8.3.1 8.3.2 | similiter autem et dicere | secundo contra rationem quam supponebant | Against the reason they assumed: that it is so by nature
4.1.2.2.2.1 | 8.3.2 | ~ | primo ponit istam rationem esse inconvenientem | The reason as unfit
4.1.2.2.2.2 | 8.3.2 8.3.3 | at vero nihil inordinatum | secundo ostendit quod inconvenientior erat secundum positionem Anaxagorae, quam secundum positionem Empedoclis | The reason as less fit in Anaxagoras's position than in Empedocles's
4.1.2.2.2.3 | 8.3.2 8.3.4 | sed et oportet hoc dicentem | tertio ostendit quod nec secundum opinionem Empedoclis convenienter se habet | The reason as unfit in Empedocles's position too
4.1.2.2.2.3.1 | 8.3.4 | ~ | primo ostendit propositum | Need to assign a cause and give induction or demonstration
4.1.2.2.2.3.2 | 8.3.4 8.3.5 | omnino enim existimare | secundo excludit quandam falsam existimationem | Exclusion of a false opinion: what always is as having no cause
4.1.3 | 8.1.1 8.4.1 | contraria autem his | tertio solvit ea quae in contrarium obiici possunt | Solution to the objections against everlasting motion | B
4.1.3.1 | 8.4.1 | ~ | primo ponit rationes | Three objections that motion began
4.1.3.1.a1 | 8.4.1 | ~ | quarum prima est, qua supra probavit in sexto quod nulla mutatio est infinita | First objection | A
4.1.3.1.a2 | 8.4.2 | amplius videmus | Secunda ratio accipitur ex parte mobilis | Second objection | A
4.1.3.1.a3 | 8.4.3 | multo autem magis | tertiam rationem ponit ex parte animalium | Third objection | A
4.1.3.2 | 8.4.1 8.4.4 | horum autem primum | secundo solvit eas | Solution to the objections
4.1.3.2.a1 | 8.4.4 | ~ | In solutione ergo primae rationis dicit | First solution | A
4.1.3.2.a2 | 8.4.5 | moveri autem quod non movetur | solvit secundam rationem | Second solution | A
4.1.3.2.a3 | 8.4.6 | maxime autem | solvit tertiam rationem | Third solution | A
4.2 | 8.1.1 8.5.1 | principium autem considerationis | in secunda procedit ad investigationem propositi | Inquiry into the first motion and the first mover | B
4.2.1 | 8.5.1 | ~ | in prima ostendit quod primus motus est sempiternus, et quod primum movens est omnino immobile | The first motion as everlasting, and the first mover as wholly immobile | B
4.2.1.1 | 8.5.1 8.5.2 | ~ | in prima ponit sub quaestione quandam divisionem quinquemembrem | A fivefold division of beings as to motion and rest, put as a question | B
4.2.1.2 | 8.5.1 8.5.3 | omnia igitur quiescere | in secunda excludit tres partes propositae divisionis | Exclusion of three members of the division | B
4.2.1.2.1 | 8.5.3 | ~ | primo ponit quod non omnia quiescunt semper | Not all things always at rest
4.2.1.2.2 | 8.5.3 8.5.4 | fere autem adhuc | secundo quod non omnia moventur semper | Not all things always moved: against Heraclitus
4.2.1.2.2.1 | 8.5.4 | ~ | Et primo comparat hanc opinionem praecedenti opinioni | The opinion that all things are always moved, compared with the opinion that all are at rest
4.2.1.2.2.2 | 8.5.4 | et dicunt quidam | ostendit quomodo hanc secundam positionem aliqui posuerunt | How some held that all things are always moved
4.2.1.2.2.3 | 8.5.5 | neque enim augeri | Tertio ibi: neque enim augeri et cetera, ponit rationes contra opinionem praedictam | Arguments against the opinion that all things are always moved
4.2.1.2.2.3.1 | 8.5.5 | ~ | Et primo quantum ad motum augmenti | Against continual increase
4.2.1.2.2.3.2 | 8.5.5 8.5.6 | similiter autem et in alteratione | secundo quantum ad motum alterationis | Against continual alteration
4.2.1.2.2.3.2.a1 | 8.5.6 | ~ | et hoc tribus rationibus. Primo enim dicit | First argument | A
4.2.1.2.2.3.2.a2 | 8.5.7 | amplius cum infirmetur aliquis | Secundam rationem ponit | Second argument | A
4.2.1.2.2.3.2.a3 | 8.5.8 | atque lapis | Tertiam rationem ponit | Third argument | A
4.2.1.2.2.3.3 | 8.5.5 8.5.9 | et secundum quod fertur | Tertio quantum ad motum localem | Against continual local motion
4.2.1.2.2.3.3.a1 | 8.5.9 | ~ | Primo quidem, quia aliqui motus locales et quietes ita sunt manifesti | First argument | A
4.2.1.2.2.3.3.a2 | 8.5.10 | amplius autem terra | Secundo ibi: amplius autem terra et cetera, ratiocinatur sic | Second argument | A
4.2.1.2.3 | 8.5.3 8.6.1 | at vero neque alia quidem | tertio excludit tertium membrum | Not some things always moved and the rest always at rest
4.2.1.2.3.a1 | 8.6.1 | ~ | Primo quidem, sicut et praedictas duas positiones, ex eo quod repugnat sensui | First argument | A
4.2.1.2.3.a2 | 8.6.2 | et adhuc quia oppugnat | Secundo ibi: et adhuc quia oppugnat et cetera, reprobat idem | Second argument | A
4.2.1.3 | 8.5.1 8.6.3 | omnia autem velle aliquando quidem | tertio inquirit de duobus residuis membris, quod eorum sit verius | The two remaining members of the division: which is truer | B
4.2.1.3.1 | 8.6.3 | ~ | primo manifestat suam intentionem | The intention made plain
4.2.1.3.1.1 | 8.6.3 | ~ | primo ostendit ad quam positionem pertineat quartum membrum | The fourth member as belonging to the ancient arguments
4.2.1.3.1.2 | 8.6.3 8.6.4 | principium autem iterum faciendum | secundo ea quae dicta sunt in isto capitulo recolligit | Recapitulation of the division and its refutations
4.2.1.3.1.2.1 | 8.6.4 | ~ | primo resumit divisionem supra positam | The division restated
4.2.1.3.1.2.2 | 8.6.4 8.6.5 | quod quidem igitur non possibile | secundo reprobationem primae partis, qua ponitur omnia quiescere semper | Refutation of the first member restated: all things always at rest
4.2.1.3.1.2.3 | 8.6.4 8.6.6 | similiter autem et impossibile | tertio reprobationem aliorum duorum membrorum | Refutation of the other two members restated
4.2.1.3.1.3 | 8.6.3 8.6.7 | reliquum ergo considerandum | tertio ostendit quid restat dicendum | What remains: which of the two remaining members is truer
4.2.1.3.2 | 8.6.3 8.7.1 | moventium igitur et eorum quae moventur | secundo exequitur ipsam | Proof that something is wholly immobile and something always moved | B
4.2.1.3.2.1 | 8.7.1 | ~ | in prima ostendit primum movens esse immobile; in secunda ostendit primum mobile semper moveri | The first mover as immobile | B
4.2.1.3.2.1.1 | 8.7.1 | ~ | in prima ostendit primum movens esse immobile ex ordine moventium et mobilium | The first mover as immobile, from the order of movers and mobiles | B
4.2.1.3.2.1.1.1 | 8.7.1 | ~ | in prima ostendit primum movens esse immobile; in secunda ostendit ipsum esse perpetuum | Proof that the first mover is immobile | B
4.2.1.3.2.1.1.1.1 | 8.7.1 | ~ | primo ostendit quoddam quod est necessarium ad probationem sequentium, scilicet quod omne quod movetur ab alio moveatur | Preliminary: whatever is moved is moved by another | B
4.2.1.3.2.1.1.1.1.1 | 8.7.1 8.7.2 | ~ | in prima ponit divisionem moventium et mobilium | Division of movers and mobiles
4.2.1.3.2.1.1.1.1.1.1 | 8.7.1 8.7.2 | ~ | primo dividit moventia et mobilia | Three divisions: per accidens and per se, by itself and by another, by nature and by force
4.2.1.3.2.1.1.1.1.1.2 | 8.7.1 8.7.3 | quod enim ipsum a seipso | secundo manifestat positam divisionem | The division made plain: natural and unnatural motion in self-movers and in things moved by another
4.2.1.3.2.1.1.1.1.2 | 8.7.1 8.7.4 | et maxime moveri | in secunda manifestat propositum in singulis | Whatever is moved as moved by another, in each member
4.2.1.3.2.1.1.1.1.2.1 | 8.7.4 | ~ | primo ostendit in quibus sit manifestum | Where it is plain: things moved by force and things that move themselves
4.2.1.3.2.1.1.1.1.2.2 | 8.7.4 8.7.5 | maxime autem dubitatur | secundo ostendit de iis in quibus est dubium | Where it is doubtful: heavy and light things moved by nature
4.2.1.3.2.1.1.1.1.2.2.1 | 8.7.5 | ~ | primo ponit in quibus sit magis dubium | Where the doubt chiefly lies
4.2.1.3.2.1.1.1.1.2.2.2 | 8.7.5 8.7.6 | et namque ipsa a seipsis | secundo ostendit quod huiusmodi non movent seipsa | Proof that heavy and light things do not move themselves
4.2.1.3.2.1.1.1.1.2.2.2.a1 | 8.7.6 | ~ | probat quod huiusmodi non movent seipsa, quatuor rationibus. Quarum prima est | First argument | A
4.2.1.3.2.1.1.1.1.2.2.2.a2 | 8.7.7 | et facere stare | Secunda ratio ponitur | Second argument | A
4.2.1.3.2.1.1.1.1.2.2.2.a3 | 8.7.7 | quare si in ipso est | subiungit tertiam rationem | Third argument | A
4.2.1.3.2.1.1.1.1.2.2.2.a4 | 8.7.8 | amplius quomodo | Quartam rationem ponit | Fourth argument | A
4.2.1.3.2.1.1.1.1.2.2.3 | 8.7.5 8.8.1 | sed accidit et haec | tertio ostendit a quo moveantur | By what heavy and light things are moved
4.2.1.3.2.1.1.1.1.2.2.3.1 | 8.8.1 | ~ | primo ostendit a quo moveantur | Heavy and light things as moved by another
4.2.1.3.2.1.1.1.1.2.2.3.1.1 | 8.8.1 | ~ | primo ostendit quod naturaliter moventur ab aliquo | Heavy and light things as moved by something, though naturally
4.2.1.3.2.1.1.1.1.2.2.3.1.2 | 8.8.1 8.8.2 | quoniam autem quod potentia | secundo inquirit a quo moveantur | What moves heavy and light things
4.2.1.3.2.1.1.1.1.2.2.3.1.2.1 | 8.8.2 | ~ | primo distinguit potentiam | The ways of being in potency
4.2.1.3.2.1.1.1.1.2.2.3.1.2.1.1 | 8.8.2 | ~ | primo ostendit necessarium esse cognoscere quot modis aliquid dicitur esse in potentia | Need to know how many ways a thing is said to be in potency
4.2.1.3.2.1.1.1.1.2.2.3.1.2.1.2 | 8.8.2 8.8.3 | est autem potentia | secundo manifestat | The ways of being in potency made plain
4.2.1.3.2.1.1.1.1.2.2.3.1.2.1.2.1 | 8.8.3 | ~ | primo in intellectu | Potency in understanding: the learner and the one not considering
4.2.1.3.2.1.1.1.1.2.2.3.1.2.1.2.2 | 8.8.3 8.8.4 | similiter autem haec se habent | secundo in qualitate | Potency in quality
4.2.1.3.2.1.1.1.1.2.2.3.1.2.1.2.3 | 8.8.3 8.8.5 | similiter autem se habet | tertio in motu locali | Potency in the local motion of heavy and light things
4.2.1.3.2.1.1.1.1.2.2.3.1.2.1.3 | 8.8.2 8.8.6 | et tamen quaeritur | tertio solvit ex hoc quandam quaestionem | Solution to the question why heavy and light things move to their places
4.2.1.3.2.1.1.1.1.2.2.3.1.2.2 | 8.8.2 8.8.7 | potentia autem est leve | secundo ex hoc ostendit a quo huiusmodi moveantur | The generator as mover per se, the remover of a hindrance as mover per accidens
4.2.1.3.2.1.1.1.1.2.2.3.2 | 8.8.1 8.8.8 | si igitur omnia quae moventur | secundo concludit principale intentum | Conclusion: whatever is moved is moved by another
4.2.1.3.2.1.1.1.2 | 8.7.1 8.9.1 | hoc autem dupliciter | secundo ostendit propositum | Proof of a first mover that is immobile | B
4.2.1.3.2.1.1.1.2.1 | 8.9.1 | ~ | in prima ostendit quod necesse est devenire ad aliquod primum, quod vel sit immobile, vel moveat seipsum | Need to reach a first that is either immobile or moves itself | B
4.2.1.3.2.1.1.1.2.1.1 | 8.9.1 8.9.2 | ~ | primo ostendit quod non est possibile quod in infinitum aliquid ab alio moveatur | No infinite series of things moved by another
4.2.1.3.2.1.1.1.2.1.1.1 | 8.9.1 8.9.2 | ~ | primo ostendit propositum ascendendo in ordine mobilium et moventium | Proof by ascending in the order of mobiles and movers
4.2.1.3.2.1.1.1.2.1.1.1.1 | 8.9.1 8.9.2 | ~ | primo praemittit quaedam necessaria ad propositi ostensionem | Preliminaries to the proof
4.2.1.3.2.1.1.1.2.1.1.1.1.1 | 8.9.2 | ~ | quorum primum est divisio moventis | Division of the mover: moving of itself or as moved by another
4.2.1.3.2.1.1.1.2.1.1.1.1.2 | 8.9.3 | utraque igitur movere dicimus | ponit comparationem primi moventis et secundi | The first mover compared with the second
4.2.1.3.2.1.1.1.2.1.1.1.2 | 8.9.1 8.9.4 | si ergo necesse | secundo inducit rationem ad propositum ostendendum | The proof: in an infinite series there is no first
4.2.1.3.2.1.1.1.2.1.1.2 | 8.9.1 8.9.5 | amplius autem et sic ipsam | secundo descendendo | Proof by descending
4.2.1.3.2.1.1.1.2.1.2 | 8.9.1 8.9.6 | ad dicta autem | in secunda quod non est necessarium quod omne movens moveatur | Not every mover necessarily moved
4.2.1.3.2.1.1.1.2.1.2.1 | 8.9.6 | ~ | primo probat quod non omne movens movetur | Proof that not every mover is moved
4.2.1.3.2.1.1.1.2.1.2.1.1 | 8.9.6 | ~ | primo praemittit quandam divisionem | Division: the mover moved per accidens or per se
4.2.1.3.2.1.1.1.2.1.2.1.2 | 8.9.6 8.9.7 | primum quidem igitur | secundo destruit unam partem | Refutation of the mover as moved per accidens
4.2.1.3.2.1.1.1.2.1.2.1.2.a1 | 8.9.7 | ~ | destruit primum membrum tripliciter. Primo quidem tali ratione | First argument | A
4.2.1.3.2.1.1.1.2.1.2.1.2.a2 | 8.9.8 | et rationabiliter hoc accidit | probat idem alia probabili ratione | Second argument | A
4.2.1.3.2.1.1.1.2.1.2.1.2.a3 | 8.9.9 | unde Anaxagoras dicit | probat idem testimonio Anaxagorae | Third argument: Anaxagoras's testimony | A
4.2.1.3.2.1.1.1.2.1.2.1.3 | 8.9.6 8.9.10 | at vero si non secundum accidens | tertio destruit aliam partem | Refutation of the mover as moved per se
4.2.1.3.2.1.1.1.2.1.2.1.3.a1 | 8.9.10 | ~ | Et improbat hoc duabus rationibus: quarum prima talis est | First argument | A
4.2.1.3.2.1.1.1.2.1.2.1.3.a2 | 8.9.12 | amplius autem his magis irrationabile | Secundam rationem ponit | Second argument | A
4.2.1.3.2.1.1.1.2.1.2.2 | 8.9.6 8.9.13 | non ergo necesse semper moveri | secundo tam ex hoc quam ex superioribus rationibus concludit principale propositum | Conclusion: a first that is immobile or moves itself
4.2.1.3.2.1.1.1.2.2 | 8.9.1 8.10.1 | necesse igitur omne quod movetur | in secunda ostendit quod etiam si deveniatur ad aliquod primum quod moveat seipsum, necesse est tamen ulterius devenire ad aliquod primum movens immobile | Need to reach an immobile mover even within the first self-mover | B
4.2.1.3.2.1.1.1.2.2.1 | 8.10.1 | ~ | in prima ostendit quod movens seipsum dividitur in duas partes, quarum una movet et alia movetur | The self-mover as divided into a part that moves and a part that is moved | B
4.2.1.3.2.1.1.1.2.2.1.1 | 8.10.1 8.10.2 | ~ | primo ostendit quod in eo quod movet seipsum, una pars movet et alia movetur, ex hoc quod totum non potest se totum movere | The whole self-mover as not moving itself as a whole
4.2.1.3.2.1.1.1.2.2.1.1.1 | 8.10.1 8.10.2 | ~ | primo proponit quod movens seipsum non totum movet se totum | The proposition
4.2.1.3.2.1.1.1.2.2.1.1.2 | 8.10.1 8.10.3 | totum enim feretur | secundo probat propositum | Proof of the proposition
4.2.1.3.2.1.1.1.2.2.1.1.2.a1 | 8.10.3 | ~ | probat propositum duabus rationibus: quarum prima talis est | First argument | A
4.2.1.3.2.1.1.1.2.2.1.1.2.a2 | 8.10.4 | amplius determinatum est | Secundam rationem ponit | Second argument | A
4.2.1.3.2.1.1.1.2.2.1.1.3 | 8.10.1 8.10.4 | hoc quidem igitur movet | tertio concludit principale intentum | Conclusion: one part moves and the other is moved
4.2.1.3.2.1.1.1.2.2.1.2 | 8.10.1 8.10.5 | quod autem non contingat | in secunda excludit alios modos, quibus aliquis opinari posset quod esset aliquid movens seipsum | Exclusion of other ways in which a thing might be thought to move itself
4.2.1.3.2.1.1.1.2.2.1.2.1 | 8.10.5 | ~ | primo ostendit quod moventis seipsum non movetur utraque pars ab altera | Each part as not moved by the other
4.2.1.3.2.1.1.1.2.2.1.2.1.1 | 8.10.5 | ~ | primo proponit quod intendit | The proposition
4.2.1.3.2.1.1.1.2.2.1.2.1.2 | 8.10.5 8.10.6 | neque enim erit | secundo probat propositum | Proof of the proposition
4.2.1.3.2.1.1.1.2.2.1.2.1.2.a1 | 8.10.6 | ~ | probat propositum quatuor rationibus | First argument | A
4.2.1.3.2.1.1.1.2.2.1.2.1.2.a2 | 8.10.7 | amplius, non necesse est | sumit duas rationes ad idem | Second argument | A
4.2.1.3.2.1.1.1.2.2.1.2.1.2.a3 | 8.10.8 | amplius, non necesse est | ponit aliam rationem correspondentem secundae conclusioni | Third argument | A
4.2.1.3.2.1.1.1.2.2.1.2.1.2.a4 | 8.10.9 | amplius, si movet motum | ponit quartam rationem | Fourth argument | A
4.2.1.3.2.1.1.1.2.2.1.2.2 | 8.10.5 8.10.10 | at vero neque ipsius primo seipsum | secundo ostendit quod pars moventis seipsum non movet seipsam | A part of the self-mover as not moving itself
4.2.1.3.2.1.1.1.2.2.1.2.2.1 | 8.10.10 | ~ | primo proponit quod intendit | The proposition
4.2.1.3.2.1.1.1.2.2.1.2.2.2 | 8.10.10 8.10.11 | totum enim si movetur | secundo probat propositum | Proof of the proposition
4.2.1.3.2.1.1.1.2.2.1.2.2.2.a1 | 8.10.11 | ~ | probat propositum duabus rationibus: quarum prima talis est | First argument | A
4.2.1.3.2.1.1.1.2.2.1.2.2.2.a2 | 8.10.12 | amplius si tota | inducit secundam rationem | Second argument | A
4.2.1.3.2.1.1.1.2.2.2 | 8.10.1 8.11.1 | quoniam autem movet | in secunda ostendit quomodo huiusmodi partes se habeant ad invicem | How the parts of the self-mover are related | B
4.2.1.3.2.1.1.1.2.2.2.1 | 8.11.1 | ~ | primo proponit quod intendit | The proposition: an immobile mover and a moved part that moves nothing
4.2.1.3.2.1.1.1.2.2.2.2 | 8.11.1 8.11.2 | sit enim a movens | secundo ostendit propositum | Proof of the proposition
4.2.1.3.2.1.1.1.2.2.2.2.1 | 8.11.2 | ~ | primo ostendit propositum | How the two parts make a self-mover
4.2.1.3.2.1.1.1.2.2.2.2.1.1 | 8.11.2 | ~ | primo ostendit qualiter partes moventis seipsum se habeant ad invicem | The parts of the self-mover related to each other
4.2.1.3.2.1.1.1.2.2.2.2.1.1.1 | 8.11.2 | ~ | primo ostendit quod in movente seipsum sunt solae duae partes, quarum una movet et non movetur, alia movetur et non movet | Only two parts: one moving and unmoved, one moved and not moving
4.2.1.3.2.1.1.1.2.2.2.2.1.1.2 | 8.11.2 8.11.3 | contacta autem utraque | secundo quomodo hae duae partes ad invicem coniungantur | The two parts joined by contact
4.2.1.3.2.1.1.1.2.2.2.2.1.2 | 8.11.2 8.11.4 | si igitur continuum est | secundo qualiter secundum eas totum dicitur seipsum movere | How the whole is said to move itself by its parts
4.2.1.3.2.1.1.1.2.2.2.2.2 | 8.11.2 8.11.5 | dubitationem autem habet | secundo solvit quandam dubitationem | The doubt whether there is a first self-mover, and its solution
4.2.1.3.2.1.1.1.2.2.2.2.2.1 | 8.11.5 | ~ | primo movet eam | The doubt raised: a part removed, the rest still moving itself
4.2.1.3.2.1.1.1.2.2.2.2.2.2 | 8.11.5 8.11.6 | aut potentia quidem | secundo solvit | Solution to the doubt: divisible in potency, not in act
4.2.1.3.2.1.1.1.2.2.3 | 8.10.1 8.11.7 | manifestum igitur ex his | in tertia concludit ex praemissis quod necesse est devenire ad aliquod primum immobile | Conclusion: the first mover as immobile | U=8.11.1 counts this conclusion as the third part of 8.11; placed here by the plan of 8.10.1
4.2.1.3.2.1.1.2 | 8.7.1 8.12.1 | quoniam autem oportet | in secunda ostendit ipsum esse perpetuum | The first mover as everlasting | B
4.2.1.3.2.1.1.2.1 | 8.12.1 | ~ | primo proponit quod intendit | The proposition
4.2.1.3.2.1.1.2.1.1 | 8.12.1 | ~ | primo resumit ea quae supra ostensa sunt | What has been shown, restated: motion always, and a first mover
4.2.1.3.2.1.1.2.1.2 | 8.12.1 8.12.2 | unumquodque igitur | secundo praetermittit quoddam quod videbatur posse valere ad suum propositum | A point set aside: whether every immobile principle of motion is everlasting
4.2.1.3.2.1.1.2.1.3 | 8.12.1 8.12.3 | quoniam autem necessarium est esse | tertio exponit suum propositum | The proposition explained: a first mover immobile and free of all outward change
4.2.1.3.2.1.1.2.2 | 8.12.1 8.12.4 | sit autem si aliquis velit | secundo probat | Proof from self-movers that now are and now are not | U=8.12.4 makes the argument of 8.13 ("et iterum considerans") the second part of this proof; 8.7.1 makes it a part beside 8.7-8.12, which is followed here
4.2.1.3.2.1.1.2.2.1 | 8.12.4 8.12.5 | ~ | primo ostendit quod oportet esse aliquod primum movens perpetuum | Need for a first everlasting mover
4.2.1.3.2.1.1.2.2.1.1 | 8.12.4 8.12.5 | ~ | primo excludit quandam rationem, per quam aliquis posset niti ad probandum propositum | Exclusion of an argument one might use: the impartible coming to be without change
4.2.1.3.2.1.1.2.2.1.2 | 8.12.4 8.12.6 | manifestum est enim | secundo procedit ad propositum ostendendum | The proof: something above all that come to be and pass away, cause of their continual change
4.2.1.3.2.1.1.2.2.2 | 8.12.4 8.12.7 | unum autem magis | secundo quod tale movens magis debet esse unum quam plura | Such a mover as rather one than many
4.2.1.3.2.1.1.2.2.3 | 8.12.4 8.12.8 | manifestum igitur ex his | tertio ostendit utrumque simul, scilicet quod est unum primum movens et perpetuum | Conclusion: one first mover, and everlasting
4.2.1.3.2.1.2 | 8.7.1 8.13.1 | et iterum considerans | in secunda ex sempiternitate motus | The first mover as immobile, from the everlastingness of motion | B U=8.13.1 also counts the proof of everlasting first motion (8.13.7) and the solution at 8.13.9 within this argument; 8.7.1 makes 8.13.7 a part of its own, which is followed here
4.2.1.3.2.1.2.1 | 8.13.1 8.13.2 | ~ | primo commemorat ea quae dicta sunt a principio huius tractatus | Points recalled from the start of the treatise
4.2.1.3.2.1.2.1.1 | 8.13.2 | ~ | Circa primum tria resumit: primo destructionem quarundam improbabilium positionum | The improbable positions refuted
4.2.1.3.2.1.2.1.2 | 8.13.3 | quoniam autem huiusmodi | commemorat processum supra habitum ad investigandum primum motorem immobilem | The course taken to find the first immobile mover
4.2.1.3.2.1.2.1.3 | 8.13.4 | haec autem et opinionem | commemorat quandam obiectionem supra positam et solutam | The objection from animals that begin to move, and its solution
4.2.1.3.2.1.2.2 | 8.13.1 8.13.5 | ex quibus est scire | secundo ex praemissis accipit rationem ad propositum | The argument: a first mover not moved even per accidens, cause of continual motion
4.2.1.3.2.1.2.2.1 | 8.13.5 | ~ | primo ostendit propositum | Proof that the first mover of continual motion is not moved even per accidens
4.2.1.3.2.1.2.2.2 | 8.13.5 8.13.6 | non est autem idem moveri secundum accidens | secundo excludit quandam obiectionem | Removal of an objection: being moved per accidens by oneself and by another
4.2.1.3.2.2 | 8.7.1 8.13.7 | at vero si aliquod est | in secunda ostendit primum mobile semper moveri | The first mobile as always moved | B
4.2.1.3.2.2.a1 | 8.13.7 | ~ | probat quod primus motus est sempiternus. Et hoc duabus rationibus: quarum prima dependet ex praemissis | First argument | A
4.2.1.3.2.2.a2 | 8.13.8 | hoc autem est manifestum | Secundam rationem ponit | Second argument | A
4.2.1.3.2.2.1 | 8.13.1 8.13.9 | manifestum igitur factum est ex dictis | tertio concludit solutionem cuiusdam dubitationis supra motae | Solution to the earlier question why some things are always moved and others not
4.2.2 | 8.5.1 8.14.1 | at vero aliud facientibus principium | secundo ex hoc procedit ad ostendendum qualis sit primus motus, et qualis sit primus motor | What the first motion is and what the first mover is like | B
4.2.2.1 | 8.14.1 | ~ | in prima ostendit quis sit primus motus | Which motion is first | B
4.2.2.1.1 | 8.14.1 | ~ | primo dicit de quo est intentio | The intention: whether some motion can be continuous without end, and which is first
4.2.2.1.2 | 8.14.1 8.14.2 | tribus autem existentibus | secundo exequitur propositum | Which motion is first, shown by arguments and by the sayings of the ancients | B
4.2.2.1.2.1 | 8.14.2 | ~ | primo per rationes | Which motion is first, shown by arguments | B
4.2.2.1.2.1.1 | 8.14.2 | ~ | primo ostendit quod motus localis est primus | Local motion as first among motions | B
4.2.2.1.2.1.1.1 | 8.14.2 8.14.3 | ~ | primo quidem per proprietates motuum | Proof from the properties of the motions
4.2.2.1.2.1.1.1.a1 | 8.14.3 | ~ | Circa primum ponit duas rationes: circa quarum primam sic procedit | First argument | A
4.2.2.1.2.1.1.1.a2 | 8.14.4 | amplius autem omnium | Secundam rationem ponit | Second argument | A
4.2.2.1.2.1.1.2 | 8.14.2 8.14.5 | amplius et hinc considerantibus | secundo per distinctionem prioris et posterioris | Proof from the ways of being prior
4.2.2.1.2.1.1.2.1 | 8.14.5 | ~ | probat idem, distinguendo modos prioris et posterioris | The three ways of being prior: in being, in time, and in substance
4.2.2.1.2.1.1.2.2 | 8.14.6 | quare quoniam motum | probat motum localem esse primum tribus modis praedictis | Local motion as prior in all three ways
4.2.2.1.2.1.1.2.2.1 | 8.14.6 | ~ | et primo quantum ad primum | Local motion as prior in being: the others cannot be without it
4.2.2.1.2.1.1.2.2.2 | 8.14.6 8.14.7 | adhuc tempore | secundo quantum ad secundum | Local motion as prior in time
4.2.2.1.2.1.1.2.2.2.1 | 8.14.7 | ~ | primo ostendit quod simpliciter loquendo est prius tempore | Local motion prior in time _simpliciter_
4.2.2.1.2.1.1.2.2.2.2 | 8.14.8 | sed in uno quidem | excludit quandam obiectionem | Removal of an objection: local motion last in one thing generated
4.2.2.1.2.1.1.2.2.3 | 8.14.6 8.14.9 | omnino autem videtur | tertio quantum ad tertium | Local motion as prior in perfection
4.2.2.1.2.1.1.2.2.3.a1 | 8.14.9 | ~ | Et hoc ostendit dupliciter. Primo sic | First argument | A
4.2.2.1.2.1.1.2.2.3.a2 | 8.14.10 | et quia nequaquam | Secundo ibi: et quia nequaquam et cetera, ostendit idem sic | Second argument | A
4.2.2.1.2.1.1.3 | 8.14.2 8.14.11 | maxime autem manifestum est | tertio per ordinem mobilium | Proof from the order of mobiles: self-movers moved most by local motion
4.2.2.1.2.1.2 | 8.14.2 8.15.1 | quae autem loci mutatio | secundo quis motus localis | Which local motion is first | B U=8.15.1 makes "quod autem lationum circularis" (8.19.6) a second part beside the three below; 8.19.1 places it inside the third, which is followed here
4.2.2.1.2.1.2.1 | 8.15.1 | ~ | in prima ostendit quod nullus motus potest esse continuus nisi localis | No motion continuous except local motion | B
4.2.2.1.2.1.2.1.1 | 8.15.1 | ~ | primo proponit quod intendit | The proposition: which local motion is first, and that one can be continuous
4.2.2.1.2.1.2.1.2 | 8.15.1 8.15.2 | omnes enim ex oppositis | secundo probat propositum | Proof of the proposition
4.2.2.1.2.1.2.1.2.1 | 8.15.2 | ~ | primo ostendit quod nulla alia species mutationis praeter localem potest esse continua et perpetua, una et eadem existens | No change but local motion one and continuous for ever
4.2.2.1.2.1.2.1.2.1.1 | 8.15.2 | ~ | primo ostendit propositum | The proposition shown
4.2.2.1.2.1.2.1.2.1.1.1 | 8.15.2 | ~ | primo ostendit propositum in motibus | In motions: alteration, increase, and decrease
4.2.2.1.2.1.2.1.2.1.1.2 | 8.15.2 8.15.3 | similiter autem et in mutationibus | secundo in mutationibus | In changes: generation and corruption
4.2.2.1.2.1.2.1.2.1.2 | 8.15.2 8.15.4 | nihil enim differt | secundo excludit quasdam obiectiones | Three objections removed
4.2.2.1.2.1.2.1.2.1.2.a1 | 8.15.4 | ~ | Primo quia posset aliquis dicere | First objection | A
4.2.2.1.2.1.2.1.2.1.2.a2 | 8.15.5 | neque si non necesse | Secundam obiectionem excludit | Second objection | A
4.2.2.1.2.1.2.1.2.1.2.a3 | 8.15.6 | non oportet autem turbari | Tertiam obiectionem excludit | Third objection | A
4.2.2.1.2.1.2.1.2.2 | 8.15.2 8.15.7 | amplius in generatione | secundo quod nec duae mutationes aliae oppositae possunt sibi succedere sine interpositione quietis | Opposite changes as not succeeding each other without time between
4.2.2.1.2.1.2.2 | 8.15.1 8.16.1 | quoniam autem contingit esse quendam | in secunda quod nullus motus localis potest esse continuus praeter circularem | No local motion continuous except circular motion | B
4.2.2.1.2.1.2.2.1 | 8.16.1 | ~ | primo ostendit propositum demonstrative | Proof by demonstration | B
4.2.2.1.2.1.2.2.1.1 | 8.16.1 | ~ | Circa primum duo facit: primo ostendit propositum | The proposition shown | B
4.2.2.1.2.1.2.2.1.1.1 | 8.16.1 | ~ | Circa primum tria facit: primo dicit quid principaliter intendat | The intention: a motion one and continuous without end, and that it is circular
4.2.2.1.2.1.2.2.1.1.2 | 8.16.2 | omne quidem enim movetur | Secundo ibi: omne quidem enim movetur et cetera, ostendit quomodo procedendum sit | How to proceed: the simple motions, straight and circular
4.2.2.1.2.1.2.2.1.1.3 | 8.16.3 | quod autem quod fertur | Tertio ibi: quod autem quod fertur et cetera, ostendit quod motus rectus | Proof that straight motion over a finite magnitude cannot be continuous without end
4.2.2.1.2.1.2.2.1.1.3.a1 | 8.16.3 | ~ | Ostendit autem hoc duplici ratione: quarum prima talis est | First argument | A
4.2.2.1.2.1.2.2.1.1.3.a2 | 8.16.5 | maxime autem manifestum | ponit secundam rationem | Second argument | A
4.2.2.1.2.1.2.2.1.2 | 8.16.1 8.17.1 | unde et ad dubitationem | secundo ex veritate demonstrata solvit quasdam dubitationes | Doubts solved from the truth demonstrated | B
4.2.2.1.2.1.2.2.1.2.1 | 8.17.1 | ~ | Et dividitur in partes tres, secundum tres dubitationes quas ex praemissis solvit | The first doubt: whether continuous motion is made of rests
4.2.2.1.2.1.2.2.1.2.1.1 | 8.17.1 8.17.2 | ~ | primo ponit dubitationem | The first doubt stated
4.2.2.1.2.1.2.2.1.2.1.2 | 8.17.1 8.17.3 | non ergo ponendum est | secundo solvit eam | Solution to the first doubt
4.2.2.1.2.1.2.2.1.2.2 | 8.17.1 8.17.4 | eodem autem modo obviandum est | secunda pars incipit | The second doubt: Zeno's argument from halving
4.2.2.1.2.1.2.2.1.2.2.1 | 8.17.4 | ~ | primo movet dubitationem | The second doubt raised
4.2.2.1.2.1.2.2.1.2.2.2 | 8.17.4 8.17.5 | in primis igitur | secundo excludit quandam solutionem supra in sexto positam | Rejection of the solution given in the sixth book
4.2.2.1.2.1.2.2.1.2.2.2.1 | 8.17.5 | ~ | primo recitat eam | The solution of the sixth book recalled
4.2.2.1.2.1.2.2.1.2.2.2.2 | 8.17.5 8.17.6 | sed haec solutio | secundo excludit | The solution of the sixth book as not enough
4.2.2.1.2.1.2.2.1.2.2.3 | 8.17.4 8.17.7 | sed verum dicendum | tertio ponit veram solutionem | The true solution: points in a line in potency only
4.2.2.1.2.1.2.2.1.2.3 | 8.17.1 8.17.8 | manifestum autem | tertia ibi | The third doubt: whether what comes to be is and is not at once
4.2.2.1.2.1.2.2.1.2.3.1 | 8.17.8 | ~ | primo ponit dubitationem et solutionem | The third doubt and its solution
4.2.2.1.2.1.2.2.1.2.3.2 | 8.17.8 8.17.9 | sit tempus | secundo manifestat utrumque per exempla | Doubt and solution made plain by example
4.2.2.1.2.1.2.2.1.2.3.2.1 | 8.17.9 | ~ | et primo obiectionem | The doubt made plain
4.2.2.1.2.1.2.2.1.2.3.2.2 | 8.17.10 | non ergo dandum est | Secundo ibi: non ergo dandum est et cetera, manifestat solutionem | The solution made plain
4.2.2.1.2.1.2.2.1.2.3.3 | 8.17.8 8.17.11 | si autem quodcumque | tertio infert quoddam corollarium ex dictis | Corollary: time not divided into indivisible times
4.2.2.1.2.1.2.2.2 | 8.16.1 8.18.1 | rationabiliter autem | secundo logice | Proof by logical arguments | B
4.2.2.1.2.1.2.2.2.1 | 8.18.1 | ~ | primo dicit de quo est intentio | The intention
4.2.2.1.2.1.2.2.2.2 | 8.18.1 8.18.2 | omne enim quod movetur | secundo probat propositum | Proof of the proposition
4.2.2.1.2.1.2.2.2.2.1 | 8.18.2 | ~ | primo solum in motu reflexo locali | In reflected local motion
4.2.2.1.2.1.2.2.2.2.2 | 8.18.2 8.18.4 | amplius et ex his manifestum | secundo communiter in omnibus motibus | In every motion
4.2.2.1.2.1.2.2.2.2.2.a1 | 8.18.4 | ~ | probat idem universalius in quolibet genere motus, tribus rationibus | First argument | A
4.2.2.1.2.1.2.2.2.2.2.a2 | 8.18.5 | amplius autem et haec ratio | Secundam rationem ponit | Second argument | A
4.2.2.1.2.1.2.2.2.2.2.a3 | 8.18.6 | amplius non si continuum | Tertiam rationem ponit | Third argument | A
4.2.2.1.2.1.2.3 | 8.15.1 8.19.1 | qui autem in circulari | in tertia ostendit quod motum circularem contingit esse continuum | Circular motion as able to be continuous, and first | B
4.2.2.1.2.1.2.3.1 | 8.19.1 | ~ | Et primo ostendit hoc per proprias rationes | Proof by proper arguments | B
4.2.2.1.2.1.2.3.1.1 | 8.19.1 8.19.2 | ~ | primo ostendit quod motus circularis sit continuus | Circular motion as continuous
4.2.2.1.2.1.2.3.1.1.1 | 8.19.1 8.19.2 | ~ | primo ponit duas rationes ad ostendendum quod motus circularis potest esse continuus | Two arguments that circular motion can be continuous
4.2.2.1.2.1.2.3.1.1.1.a1 | 8.19.2 | ~ | prima ratione sic probat | First argument | A
4.2.2.1.2.1.2.3.1.1.1.a2 | 8.19.3 | et qui quidem | ponit secundam rationem | Second argument | A
4.2.2.1.2.1.2.3.1.1.2 | 8.19.1 8.19.4 | manifestum autem et ex hac divisione | secundo ex eisdem rationibus concludit quod nullus alius motus potest esse continuus | No other motion continuous
4.2.2.1.2.1.2.3.1.1.2.1 | 8.19.4 | ~ | primo ostendit propositum | No continuous motion in the other genera
4.2.2.1.2.1.2.3.1.1.2.2 | 8.19.4 8.19.5 | manifestum igitur ex his | secundo infert quoddam corollarium ex dictis | Corollary: the ancient natural philosophers wrong to say all things are always moved
4.2.2.1.2.1.2.3.1.2 | 8.19.1 8.19.6 | quod autem lationum | secundo quod sit primus | Circular motion as first
4.2.2.1.2.1.2.3.1.2.a1 | 8.19.6 | ~ | probat quod motus circularis sit primus motuum, duabus rationibus: quarum prima talis est | First argument | A
4.2.2.1.2.1.2.3.1.2.a2 | 8.19.7 | amplius prior | ponit secundam rationem | Second argument | A
4.2.2.1.2.1.2.3.2 | 8.19.1 8.20.1 | rationabiliter autem accidit | secundo per rationes logicas et communes | Proof by logical and common arguments | B
4.2.2.1.2.1.2.3.2.a1 | 8.20.1 | ~ | Et ponit tres rationes. Circa quarum primam dicit | First argument | A
4.2.2.1.2.1.2.3.2.a2 | 8.20.2 | accidit autem conversim | ponit secundam rationem | Second argument | A
4.2.2.1.2.1.2.3.2.a3 | 8.20.3 | amplius autem et regularem | Tertiam rationem ponit | Third argument | A
4.2.2.1.2.2 | 8.14.2 8.20.4 | quod autem secundum locum mutatio | secundo per antiquorum dicta | Local motion as first, shown by the sayings of the ancients | B
4.2.2.1.2.2.a1 | 8.20.4 | ~ | Et hoc primo ostendit per opinionem Empedoclis | First opinion | A
4.2.2.1.2.2.a2 | 8.20.4 | ~ | Secundo ostendit idem per opinionem Anaxagorae | Second opinion | A
4.2.2.1.2.2.a3 | 8.20.4 | ~ | Tertio ostendit idem per opinionem Democriti | Third opinion | A
4.2.2.1.2.2.a4 | 8.20.4 | ~ | Quarto ostendit idem per opiniones antiquorum naturalium | Fourth opinion | A
4.2.2.1.2.2.a5 | 8.20.4 | ~ | Quinto ostendit idem per opinionem Platonis | Fifth opinion | A
4.2.2.1.2.2.a6 | 8.20.4 | ~ | Sexto autem ostendit idem per ea quae communiter et vulgariter loquentes dicunt | Sixth opinion | A
4.2.2.1.2.3 | 8.20.5 | quod quidem igitur semper motus erat | epilogat quae dixerat | Summary of what has been shown of motion and the first mover | U=not in an announced division; Aquinas marks it only with "deinde cum dicit"
4.2.2.2 | 8.14.1 8.21.1 | quod autem hoc necesse est | in secunda quale sit primum movens | What the first mover is like: without parts or magnitude | B
4.2.2.2.1 | 8.21.1 | ~ | primo dicit de quo est intentio | The intention: the first mover as indivisible and without magnitude
4.2.2.2.2 | 8.21.1 8.21.2 | horum autem unum quidem | secundo exequitur propositum | Proof that the first mover has no magnitude | B
4.2.2.2.2.1 | 8.21.2 | ~ | primo praemittit quaedam quae sunt necessaria ad principalis propositi ostensionem | Preliminaries: infinite power, its subject, and the first mover as one | B
4.2.2.2.2.1.1 | 8.21.2 | ~ | primo ostendit quod ad motum infinitum requiritur potentia infinita | Infinite motion as requiring infinite power | B
4.2.2.2.2.1.2 | 8.21.2 8.21.6 | quod autem omnino in finita magnitudine | secundo quod potentia infinita non potest esse in magnitudine finita | Power in a magnitude as proportioned to the magnitude | B
4.2.2.2.2.1.2.1 | 8.21.6 | ~ | primo ostendit quod in magnitudine finita non potest esse potentia infinita | No infinite power in a finite magnitude
4.2.2.2.2.1.2.2 | 8.21.6 8.21.16 | nullum igitur finitum | secundo quod nec in magnitudine infinita potest esse potentia finita | No finite power in an infinite magnitude
4.2.2.2.2.1.2.2.1 | 8.21.16 | ~ | Et hoc duabus rationibus: circa quarum primam tria facit | First demonstration: from a finite power in a finite magnitude
4.2.2.2.2.1.2.2.1.1 | 8.21.16 | ~ | Primo ponit conclusionem intentam | The conclusion intended
4.2.2.2.2.1.2.2.1.2 | 8.21.17 | et tamen contingit | ponit quoddam per quod alicui videri posset quod in magnitudine infinita sit potentia finita | What might make it seem otherwise: a lesser magnitude with greater power
4.2.2.2.2.1.2.2.1.3 | 8.21.18 | sit igitur in quo est ab | ponit demonstrationem intentam | The demonstration
4.2.2.2.2.1.2.2.2 | 8.21.19 | est autem hoc demonstrare | ponit ad idem aliam demonstrationem | Second demonstration: from a finite power in a finite magnitude of the same kind
4.2.2.2.2.1.3 | 8.21.2 8.22.1 | de his autem quae feruntur | tertio quod primum motorem oportet esse unum, qui moveat motum continuum et sempiternum | The first mover as one | B
4.2.2.2.2.1.3.1 | 8.22.1 | ~ | primo enim ostendit quod propter diversitatem motorum, deficit continuitas vel unitas motus | Unity and continuity of motion failing through diverse movers: things thrown | B
4.2.2.2.2.1.3.1.1 | 8.22.1 | ~ | primo enim movet dubitationem de his quae proiiciuntur | The doubt about things thrown
4.2.2.2.2.1.3.1.1.1 | 8.22.1 | ~ | primo ponit dubitationem | The doubt stated: how a thrown thing is moved when the thrower no longer touches it
4.2.2.2.2.1.3.1.1.2 | 8.22.1 8.22.2 | si autem simul | secundo excludit quandam solutionem | Exclusion of a solution said to be Plato's
4.2.2.2.2.1.3.1.2 | 8.22.1 8.22.3 | necesse autem | secundo solvit dubitationem | Solution to the doubt: power to move given to the medium
4.2.2.2.2.1.3.1.3 | 8.22.1 8.22.4 | hic quidem igitur | tertio ostendit ex hoc quod motus corporis proiecti non est continuus | The motion of a thrown body as not continuous
4.2.2.2.2.1.3.2 | 8.22.1 8.23.1 | quoniam autem in his | secundo ostendit ex hoc quod primum motorem necesse est esse unum | The first mover as necessarily one | B
4.2.2.2.2.1.3.2.1 | 8.23.1 8.23.2 | ~ | primo ostendit propositum | The proposition shown
4.2.2.2.2.1.3.2.1.1 | 8.23.1 8.23.2 | ~ | primo ostendit unitatem primi motoris per continuitatem motus | Unity of the first mover from the continuity of motion
4.2.2.2.2.1.3.2.1.2 | 8.23.1 8.23.3 | si quidem igitur motus | secundo ostendit quomodo ab uno motore procedit motus continuus | How continuous motion comes from one mover
4.2.2.2.2.1.3.2.1.2.1 | 8.23.3 | ~ | primo enim ostendit quomodo ab uno motore possit esse motus semper continuus | Motion always continuous from an unmoved mover
4.2.2.2.2.1.3.2.1.2.2 | 8.23.3 8.23.4 | et regularis | secundo quomodo sit regularis | Motion from an immobile mover as regular
4.2.2.2.2.1.3.2.1.3 | 8.23.1 8.23.5 | necesse est autem | tertio ubi sit principium motus continui | Where the principle of continuous motion is: at the circumference
4.2.2.2.2.1.3.2.2 | 8.23.1 8.23.7 | habet autem dubitationem | secundo movet quandam dubitationem et solvit | The doubt whether a moved mover can cause continuous motion, and its solution
4.2.2.2.2.1.3.2.2.1 | 8.23.7 | ~ | Et primo movet eam | The doubt raised
4.2.2.2.2.1.3.2.2.2 | 8.23.7 8.23.8 | aut enim ipsum oportet | secundo solvit | Solution: no moved mover causes continuous motion
4.2.2.2.2.2 | 8.21.2 8.23.9 | determinatis autem his | secundo ostendit principale propositum | Conclusion: the first mover without parts and without magnitude | B
"""


def build():
    paras = json.load(open(HERE.parent / 'in/Phys.json', encoding='utf-8'))
    lect = {p['k']: p['lectio'] for p in paras}
    out = []
    for line in OUTLINE.strip().splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        f = [x.strip() for x in line.split(' | ')]
        nid, keys, ibi, la, en = f[:5]
        flags = f[5] if len(f) > 5 else ''
        keys = keys.split()
        said, first = keys[0], keys[-1]
        parts = nid.split('.')
        parent = TAG + '.'.join(parts[:-1]) if len(parts) > 1 else TOP[nid]
        head = flags.split('U=')[0].split()
        n = {'id': TAG + nid, 'parent': parent,
             'en': re.sub(r'"([^"]*)"', '“\\1”', en).replace("'", '’'),
             'la': la, 'said': said, 'first': first, 'ibi': None if ibi == '~' else ibi,
             'lectio': lect[first], 'broad': 'B' in head}
        if 'A' in head:
            n['arg'] = True
        if 'U=' in flags:
            n['unsure'] = flags.split('U=', 1)[1].strip()
        out.append(n)
    (HERE / 'Phys-2.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(len(out), 'nodes')


if __name__ == '__main__':
    build()
