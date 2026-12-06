"""Builds out/Phys-1.json (Aquinas on the Physics, Books I-IV) from the outline below.

One node a line:  id | said [first] | ibi or ~ | la | en | flags
id without the "P1:" tag; parent = id less its last segment (top level -> W). first defaults to said.
flags: B broad, A listed member, U=<note> unsure. lectio is read from first.
Run: python3 -I out/Phys-1.py
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
TAG = 'P1:'

OUTLINE = r"""
0 | 1.1.1 | ~ | Quia liber physicorum, cuius expositioni intendimus, est primus liber scientiae naturalis | Prooemium | B
1 | 1.1.5 | ~ | Huic autem libro praemittit philosophus prooemium, in quo ostendit ordinem procedendi in scientia naturali | Preface: the order of proceeding in natural science | B
1.1 | 1.1.5 | ~ | primo ostendit quod oportet incipere a consideratione principiorum | Need to begin from the principles
1.2 | 1.1.5 1.1.6 | innata autem | secundo quod inter principia oportet incipere a principiis universalioribus | Need to begin from the more universal principles
1.2.1 | 1.1.6 | ~ | primo ostendit hoc per rationem | Proof by reason that the more universal is first known to us
1.2.2 | 1.1.6 1.1.9 | totum enim | secundo per quaedam signa | Signs that the more universal is first known to us
1.2.2.a1 | 1.1.9 | ~ | Quorum primum sumitur a toto integrali sensibili | First sign | A
1.2.2.a2 | 1.1.10 | sustinent autem | ponit aliud signum | Second sign | A
1.2.2.a3 | 1.1.11 | et pueri | ponit tertium signum | Third sign | A

2 | 1.2.1 | ~ | in quarum prima determinat de principiis universalibus scientiae naturalis | The universal principles of natural science | B
2.1 | 1.2.1 | ~ | in prima determinat de principiis subiecti huius scientiae, id est de principiis entis mobilis inquantum huiusmodi | Principles of the subject: mobile being as such | B
2.1.1 | 1.2.1 | ~ | in prima prosequitur opiniones aliorum de principiis communibus entis mobilis | Other philosophers' opinions on the principles of mobile being | B
2.1.1.1 | 1.2.1 1.2.2 | ~ | primo ponit diversas opiniones antiquorum philosophorum de principiis communibus naturae | Statement of the ancient opinions on the principles of nature | B
2.1.1.1.1 | 1.2.1 1.2.2 | ~ | primo ponit diversas opiniones philosophorum de principiis naturae | The diverse opinions on the principles
2.1.1.1.2 | 1.2.1 1.2.3 | similiter autem quaerunt | secundo ostendit eandem diversitatem esse circa opiniones philosophorum de entibus | The same diversity in the opinions on beings
2.1.1.2 | 1.2.1 1.2.4 | id quidem igitur | secundo ostendit quod aliquas earum prosequi non pertinet ad naturalem | Opinions whose refutation does not belong to natural science | B
2.1.1.2.1 | 1.2.4 | ~ | primo ostendit quod improbare opinionem Parmenidis et Melissi non pertinet ad scientiam naturalem | Refutation of Parmenides's and Melissus's opinion as not belonging to natural science
2.1.1.2.1.1 | 1.2.4 | ~ | primo ostendit quod non pertinet ad scientiam naturalem improbare praedictam opinionem | Refuting the opinion itself as not belonging to natural science
2.1.1.2.1.1.a1 | 1.2.4 | ~ | Primum ostendit duabus rationibus | First argument | A
2.1.1.2.1.1.a2 | 1.2.4 1.2.5 | simile igitur | quarum secunda incipit ibi: simile igitur | Second argument | A
2.1.1.2.1.2 | 1.2.4 1.2.6 | aut solvere rationem | secundo quod non pertinet ad eam solvere rationes quae ad probandum ipsam inducuntur | Solving the arguments for the opinion as not belonging to natural science
2.1.1.2.1.2.a1 | 1.2.6 | ~ | Et hoc per duas rationes | First argument | A
2.1.1.2.1.2.a2 | 1.2.6 1.2.7 | nobis autem subiiciantur | quarum secunda ponitur ibi: nobis autem subiiciantur | Second argument | A
2.1.1.2.2 | 1.2.4 1.2.8 | sed quoniam de natura | secundo assignat rationem quare ad praesens est utile eam improbare | Reason why refuting the opinion is useful at present
2.1.1.3 | 1.2.1 1.3.1 | principium autem | tertio prosequitur opiniones improbando earum falsitatem | Refutation of the ancient opinions on the principles | B
2.1.1.3.1 | 1.3.1 | ~ | Et primo contra illos qui non naturaliter de natura locuti sunt | Objections to those who did not speak of nature naturally | B
2.1.1.3.1.1 | 1.3.1 1.3.2 | ~ | primo disputat contra positionem Melissi et Parmenidis | Objections to Parmenides's and Melissus's position that being is one | B
2.1.1.3.1.1.1 | 1.3.1 1.3.2 | ~ | primo disputat contra positionem hanc, ens est unum, per rationem sumptam ex parte entis | Argument from "being", the subject of the position
2.1.1.3.1.1.2 | 1.3.1 1.3.3 | amplius quoniam | secundo per rationem sumptam ex parte unius, quod est praedicatum | Argument from "one", the predicate of the position
2.1.1.3.1.1.2.1 | 1.3.3 | ~ | primo ponit rationem | The argument from "one" stated
2.1.1.3.1.1.2.1.1 | 1.3.3 | ~ | Primo ergo ostendit quod non possunt dicere quod omnia sunt unum continuatione | All things as not one by continuity
2.1.1.3.1.1.2.1.2 | 1.3.4 | at vero si est | ostendit quod omnia non possunt esse unum sicut indivisibile est unum | All things as not one as the indivisible is one
2.1.1.3.1.1.2.1.3 | 1.3.5 | at vero si ratione | ostendit quomodo non potest dici omnia esse unum secundum rationem | All things as not one in definition
2.1.1.3.1.1.2.1.3.a1 | 1.3.5 | ~ | Primum est quod contraria essent unum secundum rationem | First absurdity | A
2.1.1.3.1.1.2.1.3.a2 | 1.3.5 | ~ | Secundum inconveniens est quod eadem esset ratio boni et non boni | Second absurdity | A
2.1.1.3.1.1.2.1.3.a3 | 1.3.5 | ~ | Tertium inconveniens est quod diversa genera | Third absurdity | A
2.1.1.3.1.1.2.2 | 1.3.3 1.4.1 | conturbati sunt autem | secundo ostendit quomodo quidam erraverunt in solutione ipsius | Later philosophers' errors in solving the argument from "one"
2.1.1.3.1.2 | 1.3.1 1.5.1 | et ex quibus demonstrant | secundo contra rationes eorum | Solution to Parmenides's and Melissus's arguments | B
2.1.1.3.1.2.1 | 1.5.1 1.5.2 | ~ | primo ostendit quomodo rationes eorum sunt solvendae | How their arguments are to be solved
2.1.1.3.1.2.2 | 1.5.1 1.5.3 | quod quidem igitur | secundo solvit rationem Melissi | Solution to Melissus's argument
2.1.1.3.1.2.2.a1 | 1.5.4 | ~ | Hanc autem rationem improbat quantum ad quatuor. Primo quidem | First inference | A
2.1.1.3.1.2.2.a2 | 1.5.5 | postea et hoc inconveniens | Secundo, ibi: postea et hoc inconveniens | Second inference | A
2.1.1.3.1.2.2.a3 | 1.5.6 | postea propter quid | Tertio, ibi: postea propter quid | Third inference | A
2.1.1.3.1.2.2.a4 | 1.5.7 | at vero nec specie | Quarto, ibi: at vero nec specie | Fourth inference | A
2.1.1.3.1.2.3 | 1.5.1 1.6.1 | et ad Parmenidem | tertio solvit rationem Parmenidis | Solution to Parmenides's argument
2.1.1.3.1.2.3.1 | 1.6.1 1.6.2 | ~ | Et primo improbat eam | Refutation of Parmenides's argument
2.1.1.3.1.2.3.1.1 | 1.6.1 1.6.2 | ~ | primo ponit modos quibus obviandum est rationi Parmenidis | The ways of meeting Parmenides's argument
2.1.1.3.1.2.3.1.2 | 1.6.1 1.6.4 | falsa quidem | secundo illis modis eam solvit | Solution to Parmenides's argument by those ways
2.1.1.3.1.2.3.1.2.1 | 1.6.4 | ~ | Et primo primum | Parmenides's argument as assuming what is false
2.1.1.3.1.2.3.1.2.2 | 1.6.4 1.6.5 | non concluditur autem | secundo secundum | Parmenides's argument as not concluding
2.1.1.3.1.2.3.1.2.2.1 | 1.6.5 | ~ | Et primo ostendit in simili | The failure to conclude shown in a like case
2.1.1.3.1.2.3.1.2.2.2 | 1.6.5 1.6.6 | necesse est igitur | secundo adaptat ad propositum | The failure to conclude applied to being
2.1.1.3.1.2.3.1.2.2.2.1 | 1.6.6 1.6.7 | ~ | primo ostendit quod non sequitur ens esse unum simpliciter, propter hoc quod subiectum et accidens sunt diversa secundum rationem | Being as not one _simpliciter_, from the difference of subject and accident
2.1.1.3.1.2.3.1.2.2.2.1.1 | 1.6.6 1.6.7 | ~ | primo ostendit quod cum dicitur quidquid est praeter ens est non ens, hoc quod est ens non potest accipi pro accidente tantum | "Being" as not taken for accident alone
2.1.1.3.1.2.3.1.2.2.2.1.2 | 1.6.6 1.6.8 | si igitur quod vere | secundo quod non potest accipi pro substantia tantum | "Being" as not taken for substance alone
2.1.1.3.1.2.3.1.2.2.2.2 | 1.6.6 1.6.9 | neque igitur magnitudo | secundo propter multitudinem partium | Being as not one, from the multitude of parts
2.1.1.3.1.2.3.1.2.2.2.2.1 | 1.6.9 | ~ | Et primo quantum ad partes quantitativas | Quantitative parts
2.1.1.3.1.2.3.1.2.2.2.2.2 | 1.6.9 1.6.10 | quod autem dividitur | secundo quantum ad partes rationis | Parts of the definition
2.1.1.3.1.2.3.2 | 1.6.1 1.7.1 | quidam autem rationibus | secundo excludit dicta quorundam qui male obviabant rationi Parmenidis | Exclusion of a bad answer to Parmenides's argument
2.1.1.3.1.2.3.2.1 | 1.7.1 1.7.2 | ~ | primo ponit positionem eorum | The Platonists' position conceding the absurdities
2.1.1.3.1.2.3.2.2 | 1.7.1 1.7.4 | manifestum autem | secundo improbat eam | Refutation of the Platonists' position
2.1.1.3.1.2.3.2.2.1 | 1.7.4 1.7.5 | ~ | primo ostendendo quod non sequitur ex ratione Platonis quod non ens sit aliquid | Non-being as not following to be something
2.1.1.3.1.2.3.2.2.2 | 1.7.4 1.7.6 | dicere igitur | secundo quantum ad hoc quod dicebat, quod nisi hoc ponatur | All things as not following to be one, without that position
2.1.1.3.2 | 1.3.1 1.8.1 | sicut autem physici | secundo contra illos qui naturaliter de natura locuti sunt | The opinions of those who spoke of nature naturally | B
2.1.1.3.2.1 | 1.8.1 1.8.2 | ~ | primo ostendit diversitatem opinionum | Diversity of the natural philosophers' opinions | B
2.1.1.3.2.2 | 1.8.1 1.9.1 | videtur autem | secundo prosequitur unam earum | Anaxagoras's opinion and its refutation | B
2.1.1.3.2.2.1 | 1.9.1 1.9.2 | ~ | in prima ponit rationem ipsius | Anaxagoras's argument
2.1.1.3.2.2.1.1 | 1.9.1 1.9.2 | ~ | primo praemittit ea quae Anaxagoras supponebat, et ex quibus argumentabatur | Anaxagoras's suppositions
2.1.1.3.2.2.1.1.a1 | 1.9.2 | ~ | Quorum primum est quod etiam ab omnibus naturalibus philosophis supponebatur | First supposition | A
2.1.1.3.2.2.1.1.a2 | 1.9.4 | amplius ex eo | ponit secundum quod supponebat | Second supposition | A
2.1.1.3.2.2.1.2 | 1.9.1 1.9.5 | si enim omne quod fit | secundo ponit suae rationis processum | Process of Anaxagoras's argument
2.1.1.3.2.2.1.3 | 1.9.1 1.9.6 | apparere autem | tertio ponit eius responsionem ad quandam tacitam obiectionem | Anaxagoras's reply to a tacit objection
2.1.1.3.2.2.2 | 1.9.1 1.9.7 | si igitur infinitum | in secunda obiicit contra eam | Objections to Anaxagoras's opinion
2.1.1.3.2.2.2.1 | 1.9.7 | ~ | primo improbat eam absolute | Objections to Anaxagoras's opinion absolutely
2.1.1.3.2.2.2.1.1 | 1.9.7 | ~ | primo ponit rationes ad improbandum opinionem Anaxagorae | Arguments against Anaxagoras's opinion
2.1.1.3.2.2.2.1.1.a1 | 1.9.7 | ~ | Circa primum ponit quinque rationes | First argument | A
2.1.1.3.2.2.2.1.1.a2 | 1.9.8 | amplius autem si necesse est | Secundam rationem ponit | Second argument | A
2.1.1.3.2.2.2.1.1.a3 | 1.9.10 | amplius si omnia | Tertiam rationem ponit | Third argument | A
2.1.1.3.2.2.2.1.1.a4 | 1.9.13 | ad haec autem si omne | Quartam rationem ponit | Fourth argument | A
2.1.1.3.2.2.2.1.1.a5 | 1.9.14 | amplius autem in infinitis corporibus | Quintam rationem ponit | Fifth argument | A
2.1.1.3.2.2.2.1.2 | 1.9.7 1.9.15 | nequaquam | secundo improbat modum positionis | Objections to Anaxagoras's way of positing
2.1.1.3.2.2.2.1.2.1 | 1.9.15 | ~ | primo quia non intelligebat propriam positionem | Anaxagoras's failure to understand his own position
2.1.1.3.2.2.2.1.2.2 | 1.9.15 1.9.16 | non recte autem | secundo quia non habebat sufficiens motivum ad ponendum eam | Anaxagoras's lack of sufficient motive for his position
2.1.1.3.2.2.2.2 | 1.9.7 1.9.17 | melius autem | secundo comparat eam ad opinionem Empedoclis | Anaxagoras's opinion compared with Empedocles's

2.1.2 | 1.2.1 1.10.1 | omnes igitur contraria principia | in secunda inquirit veritatem de eis | The truth about the principles of mobile being | B
2.1.2.1 | 1.10.1 | ~ | Et primo inquirit eam per modum disputationis ex probabilibus procedendo | The truth sought by way of disputation from probable premises | B
2.1.2.1.1 | 1.10.1 | ~ | primo inquirit de contrarietate principiorum | Contrariety of the principles | B
2.1.2.1.1.1 | 1.10.1 1.10.2 | ~ | primo ponit opinionem antiquorum de contrarietate principiorum | The ancients' opinion on the contrariety of the principles
2.1.2.1.1.2 | 1.10.1 1.10.3 | et hoc rationabiliter | secundo inducit ad hoc rationem | Argument that the first principles are contraries
2.1.2.1.1.3 | 1.10.1 1.10.5 | usque quidem igitur | tertio ostendit quomodo philosophi se habebant in ponendo contraria principia | How the philosophers stood in positing contrary principles
2.1.2.1.1.3.1 | 1.10.5 | ~ | et primo quomodo se habuerunt quantum ad motivum positionis | Their motive for positing contrary principles
2.1.2.1.1.3.2 | 1.10.5 1.10.6 | differunt autem ab invicem | secundo quomodo se habuerunt quantum ad ipsam positionem | The position itself of contrary principles
2.1.2.1.1.3.2.1 | 1.10.6 | ~ | primo ostendit quomodo differebant in ponendo principia esse contraria | Their difference in positing contrary principles
2.1.2.1.1.3.2.2 | 1.10.6 1.10.7 | quare est eadem dicere | secundo quomodo simul differebant et conveniebant | Their difference and agreement together
2.1.2.1.2 | 1.10.1 1.11.1 | consequens autem utique | secundo de numero eorum | Number of the principles | B
2.1.2.1.2.1 | 1.11.1 | ~ | primo movet quaestionem | The question of the number of the principles
2.1.2.1.2.2 | 1.11.1 1.11.2 | unum quidem | secundo excludit ea quae non cadunt sub quaestione | Exclusion of what does not fall under the question
2.1.2.1.2.2.1 | 1.11.2 | ~ | et primo quod non sit tantum unum principium | Proof that there is not only one principle
2.1.2.1.2.2.2 | 1.11.2 1.11.3 | infinita autem non | secundo quod non sint infinita | Proof that the principles are not infinite
2.1.2.1.2.2.2.a1 | 1.11.3 | ~ | ostendit quod non sunt infinita principia quatuor rationibus | First argument | A
2.1.2.1.2.2.2.a2 | 1.11.4 | et est una contrarietas | Secundam rationem ponit | Second argument | A
2.1.2.1.2.2.2.a3 | 1.11.5 | et quod contingit | Tertiam rationem ponit | Third argument | A
2.1.2.1.2.2.2.a4 | 1.11.6 | amplius sunt alia | Quartam rationem ponit | Fourth argument | A
2.1.2.1.2.3 | 1.11.1 1.11.8 | quoniam autem finita | tertio prosequitur quaestionem | Pursuit of the question of the number of the principles
2.1.2.1.2.3.1 | 1.11.8 1.11.9 | ~ | primo ostendit quod non sunt duo tantum principia, sed tria | Proof that the principles are not two only but three
2.1.2.1.2.3.1.1 | 1.11.8 1.11.9 | ~ | primo ostendit per rationes non esse tantum duo principia, sed oportere addi tertium | Arguments for adding a third principle
2.1.2.1.2.3.1.1.a1 | 1.11.9 | ~ | Circa primum: ponit tres rationes | First argument | A
2.1.2.1.2.3.1.1.a2 | 1.11.10 | adhuc autem | Secundam rationem ponit | Second argument | A
2.1.2.1.2.3.1.1.a3 | 1.11.11 | amplius non esse | Tertiam rationem ponit | Third argument | A
2.1.2.1.2.3.1.2 | 1.11.8 1.11.12 | unde si aliquis priorem | secundo ostendit quod in hoc etiam antiqui philosophi convenerunt | Agreement of the ancient philosophers on three principles
2.1.2.1.2.3.1.2.1 | 1.11.12 | ~ | primo ostendit quomodo ponebant unum materiale principium | One material principle in the ancients' position
2.1.2.1.2.3.1.2.2 | 1.11.12 1.11.13 | sed omnes unum hoc | secundo quomodo ponebant praeter hoc duo principia contraria | Two contrary principles besides the material one
2.1.2.1.2.3.2 | 1.11.8 1.11.14 | plura autem tribus | secundo ostendit quod non sunt plura | Proof that the principles are not more than three
2.1.2.1.2.3.2.a1 | 1.11.14 | ~ | duabus rationibus: quarum prima talis est | First argument | A
2.1.2.1.2.3.2.a2 | 1.11.15 | simul autem | Secundam rationem ponit | Second argument | A
2.1.2.2 | 1.10.1 1.12.1 | sic igitur nos dicamus | secundo determinat veritatem per modum demonstrationis | The truth determined by way of demonstration | B
2.1.2.2.1 | 1.12.1 | ~ | in prima determinat veritatem | The truth about the principles of nature | B
2.1.2.2.1.1 | 1.12.1 | ~ | in prima ostendit quod in quolibet fieri naturali tria inveniuntur | Three things found in every natural becoming | B
2.1.2.2.1.1.1 | 1.12.1 1.12.2 | ~ | primo dicit de quo est intentio | The intention: becoming in general
2.1.2.2.1.1.2 | 1.12.1 1.12.3 | dicimus enim fieri | secundo prosequitur intentum | Pursuit of the intention: the three in becoming
2.1.2.2.1.1.2.1 | 1.12.3 1.12.4 | ~ | primo enim praemittit quaedam quae necessaria sunt ad propositum ostendendum | Preliminaries to the three in becoming
2.1.2.2.1.1.2.1.1 | 1.12.3 1.12.4 | ~ | primo praemittit quandam divisionem | Division of the terms of becoming into simple and composite
2.1.2.2.1.1.2.1.2 | 1.12.3 1.12.5 | horum autem | secundo ostendit differentias inter partes divisionis | Differences between the parts of the division
2.1.2.2.1.1.2.1.2.a1 | 1.12.5 | ~ | ostendit duas differentias | First difference | A
2.1.2.2.1.1.2.1.2.a2 | 1.12.5 | eorum autem quae fiunt | Secundam differentiam ponit | Second difference | A
2.1.2.2.1.1.2.2 | 1.12.3 1.12.6 | determinatis autem his | secundo ostendit propositum | Proof that three are found in every natural becoming
2.1.2.2.1.1.2.2.1 | 1.12.6 1.12.7 | ~ | primo enumerat duo quae inveniuntur in qualibet factione naturali | Two things found in every natural making
2.1.2.2.1.1.2.2.2 | 1.12.6 1.12.8 | et hoc quidem permanet | secundo probat quod supposuerat | Proof of what was supposed
2.1.2.2.1.1.2.2.2.1 | 1.12.8 | ~ | primo quod subiectum cui attribuitur fieri, sit duo ratione | The subject of becoming as two in definition
2.1.2.2.1.1.2.2.2.1.1 | 1.12.8 | ~ | Primo quidem per hoc quod in subiecto cui attribuitur fieri, est aliquid quod permanet | Proof from what remains and what does not remain
2.1.2.2.1.1.2.2.2.1.2 | 1.12.9 | sed ex aliquo | Secundo ibi: sed ex aliquo | Proof from the way of speaking: "from this comes this"
2.1.2.2.1.1.2.2.2.2 | 1.12.8 1.12.10 | multipliciter autem | secundo quod oporteat in quolibet fieri supponi subiectum | A subject as needed in every becoming
2.1.2.2.1.1.2.2.2.2.1 | 1.12.10 | ~ | et primo ex parte eorum quae fiunt | Induction from the things that come to be
2.1.2.2.1.1.2.2.2.2.2 | 1.12.10 1.12.11 | fiunt autem quae fiunt | secundo ex parte modorum fiendi | Induction from the ways of coming to be
2.1.2.2.1.1.2.2.3 | 1.12.6 1.12.12 | quare ostensum ex dictis | tertio concludit propositum | Conclusion: what comes to be as always composite
2.1.2.2.1.2 | 1.12.1 1.13.1 | manifestum igitur quod | in secunda ex hoc ostendit tria esse principia | Three principles of nature | B
2.1.2.2.1.2.1 | 1.13.1 1.13.2 | ~ | primo ostendit propositum | Proof of the three principles of nature
2.1.2.2.1.2.1.1 | 1.13.1 1.13.2 | ~ | primo ostendit tria naturae principia | The three principles shown
2.1.2.2.1.2.1.1.1 | 1.13.1 1.13.2 | ~ | primo ostendit veritatem de principiis naturae | The truth about the principles of nature
2.1.2.2.1.2.1.1.1.1 | 1.13.1 1.13.2 | ~ | primo ostendit duo esse principia naturae per se | Two per se principles: subject and form
2.1.2.2.1.2.1.1.1.2 | 1.13.1 1.13.3 | est autem subiectum | secundo ostendit tertium esse principium naturae per accidens | A third principle per accidens: privation
2.1.2.2.1.2.1.1.2 | 1.13.1 1.13.5 | unde est quod sicut duo | secundo ex veritate ostensa solvit praemissas de principiis dubitationes | Solution to the earlier doubts on the principles
2.1.2.2.1.2.1.1.3 | 1.13.1 1.13.6 | quot quidem igitur | tertio, quia ab antiquis dictum est quod principia sunt contraria, ostendit utrum semper requirantur contraria vel non | Whether contraries are always required
2.1.2.2.1.2.1.2 | 1.13.1 1.13.9 | subiecta autem natura | secundo notificat ea | The three principles made known
2.1.2.2.1.2.2 | 1.13.1 1.13.10 | primum quidem igitur dictum | secundo recapitulando ostendit quae dicta sunt, et quae restant dicenda | Summary of what has been said and what remains
2.1.2.2.2 | 1.12.1 1.14.1 | quod autem singulariter | in secunda ex veritate determinata excludit dubitationes et errores antiquorum | Exclusion of the ancients' doubts and errors by the truth determined | B
2.1.2.2.2.1 | 1.14.1 1.14.2 | ~ | Et primo dubitationes seu errores qui provenerunt ex ignorantia materiae | Doubts and errors from ignorance of matter | B
2.1.2.2.2.1.1 | 1.14.1 1.14.2 | ~ | primo ponit dubitationem et errorem in quem antiqui inciderunt ex ignorantia materiae | The ancients' doubt and error from ignorance of matter
2.1.2.2.2.1.2 | 1.14.1 1.14.3 | nos autem dicimus | secundo solvit eorum dubitationem per ea quae sunt determinata | Solution to the ancients' doubt from ignorance of matter
2.1.2.2.2.1.2.1 | 1.14.3 1.14.4 | ~ | primo solvit dupliciter praedictam obiectionem | Two solutions to the objection
2.1.2.2.2.1.2.1.a1 | 1.14.3 1.14.4 | ~ | Prima dividitur in duas secundum duas solutiones quas ponit | First solution | A
2.1.2.2.2.1.2.1.a2 | 1.14.3 1.14.8 | alius autem quoniam | secunda ibi: alius autem quoniam | Second solution | A
2.1.2.2.2.1.2.2 | 1.14.3 1.14.9 | quare secundum quod vere | secundo concludit principale propositum | Conclusion: all the ancients' doubts solved
2.1.2.2.2.2 | 1.14.1 1.15.1 | tangentes quidem igitur | secundo dubitationes seu errores qui provenerunt ex ignorantia privationis | Doubts and errors from ignorance of privation | B
2.1.2.2.2.2.1 | 1.15.1 1.15.2 | ~ | primo proponit errantium errores | The Platonists' errors on matter and privation
2.1.2.2.2.2.2 | 1.15.1 1.15.4 | sed hoc differt | secundo ostendit differentiam huius positionis ad veritatem supra ab ipso determinatam | Difference between the Platonists' position and the truth
2.1.2.2.2.2.2.1 | 1.15.4 | ~ | primo aperit intellectum suae opinionis | Meaning of the true opinion on matter and privation
2.1.2.2.2.2.2.2 | 1.15.4 1.15.5 | quidam autem quod non est | secundo ostendit quid alia opinio ponat | Meaning of the Platonic opinion on matter and privation
2.1.2.2.2.2.3 | 1.15.1 1.15.6 | subiecta quidem natura | tertio probat suam opinionem veram esse | Proof of the true opinion on matter and privation
2.1.2.2.2.2.3.1 | 1.15.6 1.15.7 | ~ | primo ostendit propositum, scilicet quod oporteat privationem distingui a materia | Privation as distinct from matter
2.1.2.2.2.2.3.1.1 | 1.15.6 1.15.7 | ~ | primo quidem ostensive | Ostensive proof that privation is distinct from matter
2.1.2.2.2.2.3.1.2 | 1.15.6 1.15.8 | aliud autem aptum natum | secundo ducendo ad impossibile | Proof by reduction to the impossible that privation is distinct from matter
2.1.2.2.2.2.3.2 | 1.15.6 1.15.11 | corrumpitur autem | secundo ostendit quomodo materia corrumpatur vel generetur | How matter is corrupted or generated
2.1.2.2.2.3 | 1.14.1 1.15.12 | de principio autem secundum speciem | tertio reservat alteri scientiae dubitationes quae accidunt circa formam | Doubts about form reserved to another science | B
2.2 | 1.2.1 2.1.1 | eorum quae sunt | in secunda de principiis doctrinae | Principles of the science itself | B
2.2.1 | 2.1.1 | ~ | in prima determinat de quibus sit consideratio scientiae naturalis | What natural science considers | B
2.2.1.1 | 2.1.1 | ~ | Prima dividitur in duas: in prima ostendit quid sit natura | Nature | B
2.2.1.1.1 | 2.1.1 | ~ | Prima dividitur in duas: in prima ostendit quid sit natura; in secunda quot | What nature is | B
2.2.1.1.1.1 | 2.1.1 2.1.2 | ~ | Prima dividitur in duas: in prima ostendit quid sit natura; in secunda excludit | Nature made known
2.2.1.1.1.1.1 | 2.1.1 2.1.2 | ~ | primo notificat naturam | Nature itself made known
2.2.1.1.1.1.1.1 | 2.1.1 2.1.2 | ~ | primo investigat definitionem naturae | Search for the definition of nature
2.2.1.1.1.1.1.2 | 2.1.1 2.1.5 | est igitur natura | secundo concludit eam | Conclusion of the definition of nature
2.2.1.1.1.1.1.3 | 2.1.1 2.1.5 | dico autem non secundum accidens | tertio exponit ipsam definitionem | Exposition of the definition of nature
2.2.1.1.1.1.2 | 2.1.1 2.1.6 | naturam autem habent | secundo ea quae denominantur a natura | What is named from nature
2.2.1.1.1.2 | 2.1.1 2.1.8 | quod autem est natura | in secunda excludit intentionem quorundam tentantium demonstrare quod natura sit | Exclusion of the attempt to demonstrate that nature exists
2.2.1.1.2 | 2.1.1 2.2.1 | videtur autem natura | in secunda quot modis dicitur | The ways in which nature is said | B
2.2.1.1.2.1 | 2.2.1 | ~ | Et primo ostendit quod natura dicitur de materia | Nature as said of matter
2.2.1.1.2.2 | 2.2.1 2.2.3 | alio autem modo | secundo quod dicitur de forma | Nature as said of form
2.2.1.1.2.2.1 | 2.2.3 | ~ | primo ostendit propositum, scilicet quod forma sit natura | Proof that form is nature
2.2.1.1.2.2.1.a1 | 2.2.3 | ~ | Primum autem ostendit tribus rationibus | First argument | A
2.2.1.1.2.2.1.a2 | 2.2.6 | amplius fit ex homine | Secundam rationem ponit | Second argument | A
2.2.1.1.2.2.1.a3 | 2.2.7 | amplius autem natura | Tertiam rationem ponit | Third argument | A
2.2.1.1.2.2.2 | 2.2.3 2.2.8 | sed forma et natura | secundo ostendit formarum diversitatem | Diversity of forms: incomplete and complete
2.2.1.2 | 2.1.1 2.3.1 | quoniam autem determinatum est | in secunda de quibus considerat scientia naturalis | Things natural science considers | B
2.2.1.2.1 | 2.3.1 | ~ | in prima ostendit quomodo differat naturalis a mathematico | Difference between the natural philosopher and the mathematician | B
2.2.1.2.1.1 | 2.3.1 | ~ | primo movet quaestionem | The question of their difference
2.2.1.2.1.2 | 2.3.1 2.3.2 | etenim plana | secundo ponit rationes ad quaestionem | Arguments on the question of their difference
2.2.1.2.1.2.a1 | 2.3.2 | ~ | Quarum prima talis est | First argument | A
2.2.1.2.1.2.a2 | 2.3.2 | amplius, astrologia | Secundam rationem ponit | Second argument | A
2.2.1.2.1.3 | 2.3.1 2.3.3 | de his igitur negotiatur | tertio solvit quaestionem | Solution to the question of their difference
2.2.1.2.1.3.1 | 2.3.3 2.3.4 | ~ | primo ponit solutionem | The solution stated
2.2.1.2.1.3.1.1 | 2.3.3 2.3.4 | ~ | primo solvit quaestionem | The same things considered in different ways
2.2.1.2.1.3.1.2 | 2.3.3 2.3.5 | unde et abstrahit | secundo concludit quoddam corollarium ex praedictis | Corollary: mathematical abstraction without falsity
2.2.1.2.1.3.1.3 | 2.3.3 2.3.6 | latet autem hoc | tertio excludit errorem | Exclusion of Plato's error on abstraction
2.2.1.2.1.3.2 | 2.3.3 2.3.7 | fiet autem utique | secundo confirmat eam | Confirmation of the solution
2.2.1.2.1.3.2.1 | 2.3.7 | ~ | primo quidem per differentiam definitionum quas assignat mathematicus et naturalis | Confirmation from the difference of their definitions
2.2.1.2.1.3.2.2 | 2.3.7 2.3.8 | demonstrant autem et quae magis | secundo per scientias medias | Confirmation from the intermediate sciences
2.2.1.2.2 | 2.3.1 2.4.1 | quoniam autem natura | in secunda ostendit ad quae se extendat consideratio scientiae naturalis | Extent of the consideration of natural science | B
2.2.1.2.2.1 | 2.4.1 2.4.2 | ~ | primo ostendit quod ad naturalem pertinet considerare formam et materiam | Form and matter as belonging to the natural philosopher
2.2.1.2.2.1.1 | 2.4.1 2.4.2 | ~ | primo ex praemissis concludit propositum | Conclusion from what was said: both form and matter
2.2.1.2.2.1.2 | 2.4.1 2.4.3 | etenim iam | secundo movet dubitationes circa determinatum | Doubts on form and matter in natural science
2.2.1.2.2.1.2.1 | 2.4.3 | ~ | movet circa praemissa dubitationem duplicem | The two doubts
2.2.1.2.2.1.2.2 | 2.4.4 | in antiquos quidem enim | solvit praedictas dubitationes, et maxime secundam | Solution to the doubts: form and matter in one science
2.2.1.2.2.1.2.2.1 | 2.4.4 | ~ | Primo ponit quid antiqui sensisse videntur | What the ancients seem to have thought
2.2.1.2.2.1.2.2.2 | 2.4.5 | si autem ars imitatur | Secundo, ibi: si autem ars imitatur | Proof that one science considers form and matter
2.2.1.2.2.1.2.2.2.a1 | 2.4.5 | ~ | ostendit propositum tribus rationibus: quarum prima talis est | First argument | A
2.2.1.2.2.1.2.2.2.a2 | 2.4.7 | adhuc quod cuius causa | Secundam rationem ponit | Second argument | A
2.2.1.2.2.1.2.2.2.a3 | 2.4.9 | amplius eorum | Tertiam rationem ponit | Third argument | A
2.2.1.2.2.2 | 2.4.1 2.4.10 | usque ad quantum | secundo ostendit quid sit terminus considerationis naturalis circa formam | Term of the natural philosopher's consideration of form
2.2.1.2.2.2.1 | 2.4.10 | ~ | primo movet quaestionem hanc | The question how far the natural philosopher considers form
2.2.1.2.2.2.2 | 2.4.10 | ~ | secundo solvit quod sicut medicus considerat nervum | Solution to the question how far the natural philosopher considers form
2.2.2 | 2.1.1 2.5.1 | determinatis autem his | in secunda ex quibus causis demonstrat | Causes from which natural science demonstrates | B
2.2.2.1 | 2.5.1 | ~ | in prima determinat de causis | The causes | B
2.2.2.1.1 | 2.5.1 | ~ | primo ostendit necessitatem determinandi de causis | Need to determine the causes | B
2.2.2.1.2 | 2.5.1 2.5.2 | uno quidem modo | secundo incipit de causis determinare | Determination of the causes | B
2.2.2.1.2.1 | 2.5.2 2.5.3 | ~ | primo assignat diversas species causarum manifestas | The manifest causes | B
2.2.2.1.2.1.1 | 2.5.2 2.5.3 | ~ | in prima determinat species causarum | Species of the causes | B
2.2.2.1.2.1.1.1 | 2.5.2 2.5.3 | ~ | primo inducit diversas species causarum | Diverse species of causes
2.2.2.1.2.1.1.1.1 | 2.5.2 2.5.3 | ~ | primo ponit diversitatem causarum | The diversity of causes
2.2.2.1.2.1.1.1.1.a1 | 2.5.3 | ~ | Dicit ergo primo quod uno modo dicitur causa ex quo fit aliquid cum insit | First way of cause | A
2.2.2.1.2.1.1.1.1.a2 | 2.5.4 | ~ | Secundo modo dicitur causa species et exemplum | Second way of cause | A
2.2.2.1.2.1.1.1.1.a3 | 2.5.5 | ~ | alio modo dicitur causa a quo est principium motus vel quietis | Third way of cause | A
2.2.2.1.2.1.1.1.1.a4 | 2.5.6 | ~ | Quartum autem modum causae ponit | Fourth way of cause | A
2.2.2.1.2.1.1.1.2 | 2.5.2 2.5.7 | contingit autem multipliciter | secundo exponit quaedam consequentia ex diversitate praedicta | Consequences of the diversity of causes
2.2.2.1.2.1.1.1.2.a1 | 2.5.7 | ~ | Quorum primum est quod cum causae dicantur multipliciter | First consequence | A
2.2.2.1.2.1.1.1.2.a2 | 2.5.7 | ~ | Secundum est quod quaedam sibi invicem sunt causae | Second consequence | A
2.2.2.1.2.1.1.1.2.a3 | 2.5.7 | ~ | Tertium est quod idem est causa contrariorum quandoque | Third consequence | A
2.2.2.1.2.1.1.2 | 2.5.2 2.5.8 | omnes autem nunc | secundo reducit eas ad quatuor | Reduction of the causes to four
2.2.2.1.2.1.2 | 2.5.2 2.6.1 | modi autem causarum | in secunda determinat modos diversarum causarum secundum unamquamque speciem | Modes of the causes within each species | B
2.2.2.1.2.1.2.1 | 2.6.1 | ~ | primo distinguit diversos modos causarum; secundo determinat | Distinction of the modes of causes
2.2.2.1.2.1.2.1.1 | 2.6.1 2.6.2 | ~ | Circa primum duo facit: primo distinguit diversos modos causarum | The modes of causes distinguished
2.2.2.1.2.1.2.1.1.a1 | 2.6.2 | ~ | Prima ergo divisio vel combinatio modorum est | First division | A
2.2.2.1.2.1.2.1.1.a2 | 2.6.4 | amplius autem secundum accidens | Secundam divisionem ponit | Second division | A
2.2.2.1.2.1.2.1.1.a3 | 2.6.5 | praeter autem omnes | Tertiam divisionem ponit | Third division | A
2.2.2.1.2.1.2.1.1.a4 | 2.6.7 | amplius autem complexae | Quartam divisionem ponit | Fourth division | A
2.2.2.1.2.1.2.1.2 | 2.6.1 2.6.8 | sed tamen hae omnes | secundo reducit eos ad certum numerum | Reduction of the modes of causes to a fixed number
2.2.2.1.2.1.2.2 | 2.6.1 2.6.9 | differunt autem | secundo determinat quaedam consequentia ad distinctionem praedictam | Consequences of the distinction of modes
2.2.2.1.2.1.2.2.a1 | 2.6.9 | ~ | determinat tria consequentia ad praedictam distinctionem modorum | First consequence | A
2.2.2.1.2.1.2.2.a2 | 2.6.10 | oportet autem semper | Secundum ponit ibi: oportet autem semper | Second consequence | A
2.2.2.1.2.1.2.2.a3 | 2.6.11 | amplius autem aliae | Tertium ponit ibi: amplius autem aliae | Third consequence | A
2.2.2.1.2.2 | 2.5.2 2.7.1 | dicitur autem fortuna | secundo de quibusdam immanifestis causis determinat | Hidden causes: fortune and chance | B
2.2.2.1.2.2.1 | 2.7.1 | ~ | primo dicit de quo est intentio | Fortune and chance as counted among the causes | B
2.2.2.1.2.2.2 | 2.7.1 2.7.2 | quidam enim si sint | secundo prosequitur propositum | Determination of fortune and chance | B
2.2.2.1.2.2.2.1 | 2.7.1 2.7.2 | ~ | primo ponit opiniones aliorum | Others' opinions on fortune and chance | B
2.2.2.1.2.2.2.1.1 | 2.7.1 2.7.2 | ~ | Circa primum ponit tres opiniones | Opinion denying fortune and chance | U=Aquinas counts three opinions ("ponit tres opiniones"), but divides the first and second, so they are parts, not listed members
2.2.2.1.2.2.2.1.1.1 | 2.7.1 2.7.2 | ~ | primo ponit opinionem negantium fortunam et casum, et rationes eorum | The opinion denying fortune and chance, and its reasons
2.2.2.1.2.2.2.1.1.1.a1 | 2.7.2 | ~ | negaverunt ea esse duabus rationibus | First argument | A
2.2.2.1.2.2.2.1.1.1.a2 | 2.7.3 | quoniam si aliquid | Secundam rationem ponit | Second argument | A
2.2.2.1.2.2.2.1.1.2 | 2.7.1 2.7.4 | sed hoc mirabile | secundo disputat de altera rationum | Disputation of the second reason: the ancients' silence on chance
2.2.2.1.2.2.2.1.1.2.a1 | 2.7.4 | ~ | et hoc probat duabus rationibus | First argument | A
2.2.2.1.2.2.2.1.1.2.a2 | 2.7.5 | inconveniens igitur est | Secundam rationem ponit | Second argument | A
2.2.2.1.2.2.2.1.2 | 2.7.1 2.7.6 | sunt autem quidam qui caeli huius | secunda incipit | Opinion that chance is the cause of the heavens
2.2.2.1.2.2.2.1.2.1 | 2.7.6 | ~ | primo ponit eam | The opinion that chance is the cause of the heavens stated
2.2.2.1.2.2.2.1.2.2 | 2.7.6 2.7.7 | et multum hoc | secundo improbat eam | Refutation of the opinion that chance is the cause of the heavens
2.2.2.1.2.2.2.1.2.2.a1 | 2.7.7 | ~ | improbat hanc positionem duabus rationibus | First argument | A
2.2.2.1.2.2.2.1.2.2.a2 | 2.7.8 | quomodo enim eo quod aliter | Secundam rationem ponit | Second argument | A
2.2.2.1.2.2.2.1.3 | 2.7.1 2.7.9 | sunt autem quidam quibus videtur | tertia ibi | Opinion that fortune is a divine cause hidden from human understanding
2.2.2.1.2.2.2.2 | 2.7.1 2.8.1 | primum quidem igitur quoniam | secundo determinat veritatem | The truth about fortune and chance | B
2.2.2.1.2.2.2.2.1 | 2.8.1 | ~ | in prima ostendit quid sit fortuna | What fortune is | B
2.2.2.1.2.2.2.2.1.1 | 2.8.1 2.8.2 | ~ | Prima pars dividitur in duas: in prima ostendit quid sit fortuna | Definition of fortune | B
2.2.2.1.2.2.2.2.1.1.1 | 2.8.1 2.8.2 | ~ | primo ponit quasdam divisiones ad investigandum definitionem fortunae | Divisions for finding the definition of fortune
2.2.2.1.2.2.2.2.1.1.1.1 | 2.8.1 2.8.2 | ~ | ponit primo divisionem ex parte eius cuius fortuna est causa | Divisions on the part of what fortune causes
2.2.2.1.2.2.2.2.1.1.1.1.a1 | 2.8.2 | ~ | Circa primum ponit tres divisiones | First division | A
2.2.2.1.2.2.2.2.1.1.1.1.a2 | 2.8.5 | eorum autem quae fiunt | Secundam divisionem ponit | Second division | A
2.2.2.1.2.2.2.2.1.1.1.1.a3 | 2.8.6 | horum autem alia | Tertiam divisionem ponit | Third division | A
2.2.2.1.2.2.2.2.1.1.1.2 | 2.8.1 2.8.8 | huiusmodi igitur cum secundum accidens | secundo ponit divisionem ex parte ipsius causae | Division on the part of the cause: per se and per accidens
2.2.2.1.2.2.2.2.1.1.2 | 2.8.1 2.8.9 | sicut igitur dictum est | secundo ostendit sub quibus membris illarum divisionum fortuna contineatur | Members of the divisions under which fortune falls
2.2.2.1.2.2.2.2.1.1.3 | 2.8.1 2.8.10 | manifestum est ergo | tertio concludit definitionem fortunae | Conclusion of the definition of fortune
2.2.2.1.2.2.2.2.1.2 | 2.8.1 2.9.1 | infinitas quidem igitur | in secunda ex definitione fortunae assignat rationem eorum quae de fortuna dicuntur | Reasons for what is said of fortune, from its definition | B
2.2.2.1.2.2.2.2.1.2.1 | 2.9.1 | ~ | Et primo eorum quae dicta sunt a philosophis antiquis de fortuna | What the ancient philosophers said of fortune
2.2.2.1.2.2.2.2.1.2.1.1 | 2.9.1 | ~ | primo assignat quomodo veritatem habet tertia opinio | Truth of the third opinion: fortune as hidden from man
2.2.2.1.2.2.2.2.1.2.1.2 | 2.9.1 2.9.2 | et est ut a fortuna | secundo quomodo veritatem habeat prima opinio | Truth of the first opinion: nothing from fortune
2.2.2.1.2.2.2.2.1.2.2 | 2.9.1 2.9.3 | et fortunam dicere | secundo eorum quae ab hominibus vulgariter de fortuna dicuntur | What is commonly said of fortune
2.2.2.1.2.2.2.2.1.2.2.1 | 2.9.3 2.9.4 | ~ | Et primo assignat rationem eius quod dicitur de fortuna, esse sine ratione | Fortune as without reason
2.2.2.1.2.2.2.2.1.2.2.1.1 | 2.9.3 2.9.4 | ~ | primo ostendit propositum; secundo movet | Proof that fortune is without reason
2.2.2.1.2.2.2.2.1.2.2.1.2 | 2.9.3 2.9.5 | tamen deficiet in quibusdam | secundo movet quandam dubitationem | Doubt about fortune as cause per accidens
2.2.2.1.2.2.2.2.1.2.2.2 | 2.9.3 2.9.6 | fortuna autem dicitur | secundo eius quod dicitur, fortunam esse bonam vel malam | Fortune as good or bad
2.2.2.1.2.2.2.2.1.2.2.2.1 | 2.9.6 | ~ | Et primo assignat rationem quare dicitur fortuna bona vel mala simpliciter | Fortune as good or bad _simpliciter_
2.2.2.1.2.2.2.2.1.2.2.2.2 | 2.9.7 | eufortunium | Secundo ibi: eufortunium | Good fortune and misfortune
2.2.2.1.2.2.2.2.1.2.2.2.3 | 2.9.8 | amplius incertum | Tertio ibi: amplius incertum | Good fortune as uncertain
2.2.2.1.2.2.2.2.1.2.2.2.4 | 2.9.9 | sunt quidem igitur ambo | Ultimo ibi: sunt quidem igitur ambo | Summary: chance and fortune as causes per accidens | U="ultimo" recapitulates for both chance and fortune; placed as the last of this series, it may belong one or two levels up
2.2.2.1.2.2.2.2.2 | 2.8.1 2.10.1 | differunt autem | in secunda in quo differant casus et fortuna | Difference between chance and fortune | B
2.2.2.1.2.2.2.2.2.1 | 2.10.1 2.10.2 | ~ | in prima ostendit differentiam fortunae et casus | The difference between chance and fortune shown | U=2.10.1 also announces a recapitulation at "quare manifestum est" (2.10.8); 2.10.6 places a conclusion at the same cue, and the exposition follows 2.10.6, so the recapitulation is not made a part
2.2.2.1.2.2.2.2.2.1.1 | 2.10.2 | ~ | primo ponit differentiam inter casum et fortunam | Chance as wider than fortune
2.2.2.1.2.2.2.2.2.1.2 | 2.10.3 | fortuna quidem enim | Secundo, ibi: fortuna quidem enim | The difference between chance and fortune made plain
2.2.2.1.2.2.2.2.2.1.2.1 | 2.10.3 2.10.4 | ~ | Et primo ostendit in quibus sit fortuna | Things in which fortune is found
2.2.2.1.2.2.2.2.2.1.2.1.1 | 2.10.3 2.10.4 | ~ | Circa primum duo facit: primo ostendit in quibus sit fortuna | Fortune in things that can fare well
2.2.2.1.2.2.2.2.2.1.2.1.2 | 2.10.3 2.10.5 | et propter hoc neque inanimatum | secundo concludit in quibus non sit | Things in which fortune is not found
2.2.2.1.2.2.2.2.2.1.2.2 | 2.10.3 2.10.6 | sed casus in aliis | secundo quod casus in pluribus est | Chance as found in more things than fortune
2.2.2.1.2.2.2.2.2.1.2.2.1 | 2.10.6 2.10.7 | ~ | primo ostendit quod casus est in aliis | Chance in brutes and inanimate things
2.2.2.1.2.2.2.2.2.1.2.2.2 | 2.10.6 2.10.8 | quare manifestum est | secundo concludit quandam conclusionem ex dictis | Conclusion: when things are said to be by chance
2.2.2.1.2.2.2.2.2.1.2.2.3 | 2.10.6 2.10.9 | signum autem est | tertio ad eius manifestationem quoddam signum inducit | Sign that chance is in things done for an end
2.2.2.1.2.2.2.2.2.2 | 2.10.1 2.10.10 | maxime autem | in secunda ostendit ubi maxime haec differentia consistit | Where chance most differs from fortune: things from nature
2.2.2.1.2.2.2.2.3 | 2.8.1 2.10.11 | sed modorum causarum | in tertia ostendit ad quod genus causae casus et fortuna reducantur | Genus of cause to which chance and fortune are reduced | B
2.2.2.1.2.2.2.2.3.1 | 2.10.11 | ~ | et primo ostendit propositum | Chance and fortune as moving causes
2.2.2.1.2.2.2.2.3.2 | 2.10.11 2.10.12 | quoniam autem casus | secundo ex hoc improbat quandam opinionem superius positam | Refutation of the opinion that chance is the cause of the heavens and the world
2.2.2.1.2.3 | 2.5.2 2.10.14 | quae autem sunt causae | tertio ostendit quod non sunt plures neque pauciores | Proof that the causes are neither more nor fewer than four | B
2.2.2.2 | 2.5.1 2.11.1 | quoniam autem causae quatuor | in secunda vero ostendit ex quibus causis naturalis demonstret | Natural science as demonstrating from all the causes | B
2.2.2.2.1 | 2.11.1 | ~ | primo dicit de quo est intentio | The intention: the natural philosopher knows and demonstrates by all four causes
2.2.2.2.2 | 2.11.1 | sed tres in unam | secundo exequitur propositum | Proof that natural science demonstrates from all the causes | B
2.2.2.2.2.1 | 2.11.1 2.11.2 | ~ | primo praemittit quaedam quae sunt necessaria ad propositum ostendendum | Preliminaries to the proof | B
2.2.2.2.2.1.1 | 2.11.1 2.11.2 | ~ | quorum primum est de habitudine causarum ad invicem | Relation of the causes to one another
2.2.2.2.2.1.2 | 2.11.1 2.11.3 | et omnino quaecumque mota | secundum est de consideratione naturalis philosophiae | What natural philosophy considers: the mobile
2.2.2.2.2.2 | 2.11.1 2.11.4 | quare propter quid | secundo probat propositum | The proof itself | B
2.2.2.2.2.2.1 | 2.11.4 | ~ | primo ostendit quod ad naturalem pertinet considerare omnes causas et per eas demonstrare | Considering all the causes and demonstrating by them | B
2.2.2.2.2.2.1.1 | 2.11.4 | ~ | primo ostendit quod naturalis omnes causas considerat | Considering all the causes
2.2.2.2.2.2.1.1.1 | 2.11.4 | ~ | primo ostendit quod naturalis considerat materiam et formam et moventem | Considering matter, form, and mover
2.2.2.2.2.2.1.1.1.1 | 2.11.4 | ~ | primo proponit quod intendit | Matter, form, and mover proposed
2.2.2.2.2.2.1.1.1.2 | 2.11.4 2.11.5 | de generatione | secundo probat | Proof from those who consider the causes of generation
2.2.2.2.2.2.1.1.2 | 2.11.4 2.11.6 | et quod quid est | secundo quod considerat finem | Considering the end
2.2.2.2.2.2.1.2 | 2.11.4 2.11.7 | et penitus propter quid | secundo quod per omnes causas demonstrat | Demonstrating by all the causes
2.2.2.2.2.2.1.2.1 | 2.11.7 | ~ | Et primo quomodo demonstrat per materiam et moventem | Demonstration by matter and mover
2.2.2.2.2.2.1.2.2 | 2.11.7 2.11.8 | et si hoc fieri debet | secundo ostendit quomodo demonstrat per formam | Demonstration by form
2.2.2.2.2.2.1.2.3 | 2.11.7 2.11.9 | et quia dignius | tertio quomodo demonstrat per finem | Demonstration by the end
2.2.2.2.2.2.2 | 2.11.4 2.12.1 | dicendum quidem igitur | secundo probat quaedam quae in hac probatione supponit | Proof of what the proof supposed: the end and necessity in nature | B
2.2.2.2.2.2.2.1 | 2.12.1 | ~ | primo proponit quod intendit | Nature as among the causes that act for an end, proposed | B
2.2.2.2.2.2.2.2 | 2.12.1 2.12.2 | habet autem oppositionem | secundo prosequitur propositum | Pursuit of the end and necessity in nature | B
2.2.2.2.2.2.2.2.1 | 2.12.2 2.12.3 | ~ | Et primo inquirit utrum natura agat propter aliquid | Whether nature acts for an end | B
2.2.2.2.2.2.2.2.1.1 | 2.12.2 2.12.3 | ~ | primo ponit opinionem ponentium naturam non agere propter aliquid, et rationem eorum | Opinion that nature does not act for an end, and its reason | B
2.2.2.2.2.2.2.2.1.2 | 2.12.2 2.13.1 | sed impossibile est ista | secundo improbat eam | Refutation of the opinion that nature does not act for an end | B
2.2.2.2.2.2.2.2.1.2.1 | 2.13.1 2.13.2 | ~ | et primo per rationes proprias | Refutation by proper arguments | B
2.2.2.2.2.2.2.2.1.2.1.a1 | 2.13.2 | ~ | Circa primum ponit quinque rationes | First argument | A
2.2.2.2.2.2.2.2.1.2.1.a2 | 2.13.3 | amplius in quibuscumque | Secundam rationem ponit | Second argument | A
2.2.2.2.2.2.2.2.1.2.1.a3 | 2.13.4 | omnino autem ars | Tertiam rationem ponit | Third argument | A
2.2.2.2.2.2.2.2.1.2.1.a4 | 2.13.5 | maxime autem manifestum | Quartam rationem ponit | Fourth argument | A
2.2.2.2.2.2.2.2.1.2.1.a5 | 2.13.6 | et quoniam natura dupliciter | Quintam rationem ponit | Fifth argument | A
2.2.2.2.2.2.2.2.1.2.2 | 2.13.1 2.14.1 | peccatum autem fit | secundo per rationes sumptas ab iis ex quibus adversarii contrarium ostendere nitebantur | Refutation from the grounds of the adversaries | B
2.2.2.2.2.2.2.2.1.2.2.1 | 2.14.1 2.14.2 | ~ | Et dividitur in tres partes, secundum tria ex quibus aliqui moveri videbantur ad hoc negandum | First ground: the sins of nature, such as monsters
2.2.2.2.2.2.2.2.1.2.2.1.a1 | 2.14.3 | ~ | Ad hoc ergo excludendum inducit quatuor rationes | First argument | A
2.2.2.2.2.2.2.2.1.2.2.1.a2 | 2.14.4 | amplius necesse est | Secundam rationem ponit | Second argument | A
2.2.2.2.2.2.2.2.1.2.2.1.a3 | 2.14.5 | amplius et in plantis inest | Tertiam rationem ponit | Third argument | A
2.2.2.2.2.2.2.2.1.2.2.1.a4 | 2.14.6 | adhuc oportuit | Quartam rationem ponit | Fourth argument | A
2.2.2.2.2.2.2.2.1.2.2.2 | 2.14.1 2.14.7 | omnino autem destruit | Secundum incipit ibi: omnino autem destruit | Second ground: natural things as proceeding from prior principles
2.2.2.2.2.2.2.2.1.2.2.3 | 2.14.1 2.14.8 | inconveniens autem | tertium ibi: inconveniens autem | Third ground: nature as not deliberating
2.2.2.2.2.2.2.2.2 | 2.12.2 2.15.1 | quod autem est | secundo quomodo necessarium in rebus naturalibus inveniatur | How necessity is found in natural things | B
2.2.2.2.2.2.2.2.2.1 | 2.15.1 2.15.2 | ~ | primo movet quaestionem | The question: necessity absolute or on supposition
2.2.2.2.2.2.2.2.2.2 | 2.15.1 2.15.3 | nunc quidam enim | secundo ponit aliorum opinionem | Opinion that natural things come from the absolute necessity of matter
2.2.2.2.2.2.2.2.2.3 | 2.15.1 2.15.4 | sed tamen non sine his | tertio determinat veritatem | The truth about necessity in natural things
2.2.2.2.2.2.2.2.2.3.1 | 2.15.4 | ~ | primo ostendit qualiter sit necessitas in rebus naturalibus | Necessity on supposition of the end
2.2.2.2.2.2.2.2.2.3.2 | 2.15.4 2.15.5 | est autem necessarium | secundo assimilat necessitatem rerum naturalium necessitati quae est in scientiis demonstrativis | Necessity in natural things likened to necessity in demonstrative sciences
2.2.2.2.2.2.2.2.2.3.2.1 | 2.15.5 | ~ | Et primo quantum ad ordinem necessitatis | Likeness in the order of necessity
2.2.2.2.2.2.2.2.2.3.2.2 | 2.15.5 2.15.6 | et finis quod est | secundo quantum ad id quod est necessitatis principium | Likeness in the principle of necessity
3 | 1.2.1 3.1.1 | quoniam autem natura est | in secunda determinat de ente mobili in communi, de quo intendit in hoc libro | Mobile being in general | B
3.1 | 3.1.1 | ~ | in prima determinat de motu secundum se | Motion considered in itself | B
3.1.1 | 3.1.1 | ~ | Prima dividitur in duas: in prima determinat de ipso motu | Motion itself | B
3.1.1.1 | 3.1.1 3.1.2 | ~ | Circa primum duo facit: primo dicit de quo est intentio | The intention: motion and what accompanies it | B
3.1.1.1.1 | 3.1.1 3.1.2 | ~ | primo dicit de quo principaliter intendit | Motion as the principal intention
3.1.1.1.2 | 3.1.1 3.1.3 | determinantibus autem | secundo ponit quaedam ei adiuncta, quae ex consequenti intenduntur | What accompanies motion: the infinite, place, void, and time
3.1.1.1.2.a1 | 3.1.3 | ~ | utitur duabus rationibus, quarum prima talis est | First argument | A
3.1.1.1.2.a2 | 3.1.4 | ~ | Et etiam propter aliam quam consequenter subiungit | Second argument | A
3.1.1.2 | 3.1.1 3.1.5 | est quidem igitur | secundo exequitur | Determination of motion and what accompanies it | B
3.1.1.2.1 | 3.1.5 | ~ | Et primo determinat de motu et infinito, quod intranee motum consequitur | Motion, and the infinite that follows it intrinsically | B
3.1.1.2.1.1 | 3.1.5 | ~ | in prima determinat de motu | Motion | B
3.1.1.2.1.1.1 | 3.1.5 3.1.6 | ~ | primo praemittit quaedam ad investigandum definitionem motus | Preliminaries to the definition of motion | B
3.1.1.2.1.1.1.1 | 3.1.5 3.1.6 | ~ | primo enim praemittit quasdam divisiones | Divisions of being
3.1.1.2.1.1.1.1.a1 | 3.1.6 | ~ | quarum prima est quod ens dividitur per potentiam et actum | First division | A
3.1.1.2.1.1.1.1.a2 | 3.1.6 | ~ | Secunda divisio est prout ens dividitur secundum decem genera | Second division | A
3.1.1.2.1.1.1.1.a3 | 3.1.6 | ~ | Tertia divisio est unius generis entium | Third division | A
3.1.1.2.1.1.1.2 | 3.1.5 3.1.7 | non est autem motus | secundo ostendit quod motus in praedictas divisiones cadit | Motion as falling under the divisions of being
3.1.1.2.1.1.1.2.1 | 3.1.7 | ~ | primo ostendit quod motus non est praeter genera rerum in quibus contingit esse motum | Motion as not outside the genera of things
3.1.1.2.1.1.1.2.2 | 3.1.7 3.1.8 | unumquodque autem | secundo quod dividitur sicut genera rerum dividuntur | Motion as divided as the genera of things are divided
3.1.1.2.1.1.2 | 3.1.5 3.2.1 | diviso autem secundum unumquodque | secundo definit motum | Definition of motion | B
3.1.1.2.1.1.2.1 | 3.2.1 | ~ | et primo in generali | Motion defined in general | B
3.1.1.2.1.1.2.1.1 | 3.2.1 3.2.2 | ~ | primo ostendit quid sit motus | What motion is | B
3.1.1.2.1.1.2.1.1.1 | 3.2.1 3.2.2 | ~ | primo ponit definitionem motus; secundo manifestat | The definition of motion stated
3.1.1.2.1.1.2.1.1.1.1 | 3.2.1 3.2.2 | ~ | Circa primum duo facit: primo ponit definitionem motus | Motion as act of what is in potency as such
3.1.1.2.1.1.2.1.1.1.2 | 3.2.1 3.2.4 | ut alterabilis quidem | secundo exemplificat | Examples of the definition in each species of motion
3.1.1.2.1.1.2.1.1.2 | 3.2.1 3.2.5 | quod autem hoc sit motus | secundo manifestat partes definitionis | Parts of the definition of motion made plain
3.1.1.2.1.1.2.1.1.2.1 | 3.2.5 | ~ | et primo quantum ad hoc quod motus dicitur actus | Motion as act
3.1.1.2.1.1.2.1.1.2.2 | 3.2.5 3.2.6 | quoniam autem | secundo quantum ad hoc quod dicitur existentis in potentia | Motion as act of what exists in potency
3.1.1.2.1.1.2.1.1.2.3 | 3.2.5 3.2.7 | dico autem hoc | tertio quantum ad hoc quod additur, inquantum huiusmodi | Motion as act of what is in potency "as such"
3.1.1.2.1.1.2.1.1.2.3.1 | 3.2.7 | ~ | et primo per exemplum | "As such" shown by example
3.1.1.2.1.1.2.1.1.2.3.2 | 3.2.7 3.2.8 | manifestum autem et in contrariis | secundo per rationem | "As such" shown by reason from contraries
3.1.1.2.1.1.2.1.1.3 | 3.2.1 3.3.1 | quod quidem igitur hoc sit | tertio ostendit definitionem esse bene assignatam | The definition of motion as well assigned
3.1.1.2.1.1.2.1.1.3.1 | 3.3.1 3.3.2 | ~ | et primo directe | Direct proof that the definition is well assigned
3.1.1.2.1.1.2.1.1.3.2 | 3.3.1 3.3.3 | quod autem bene dictum sit | secundo indirecte | Indirect proof: motion as not otherwise definable
3.1.1.2.1.1.2.1.1.3.2.1 | 3.3.3 | ~ | primo proponit quod intendit | The intention of the indirect proof
3.1.1.2.1.1.2.1.1.3.2.2 | 3.3.3 3.3.4 | manifestum autem intendentibus | secundo ponit definitiones aliorum de motu, et reprobat eas | Refutation of others' definitions of motion
3.1.1.2.1.1.2.1.1.3.2.2.1 | 3.3.4 | ~ | Primo quidem ex parte subiecti motus | Refutation from the subject of motion
3.1.1.2.1.1.2.1.1.3.2.2.2 | 3.3.4 | ~ | Secundo ostendit idem ex parte termini ad quem | Refutation from the term to which
3.1.1.2.1.1.2.1.1.3.2.2.3 | 3.3.4 | ~ | Tertio ostendit idem ex parte termini a quo | Refutation from the term from which
3.1.1.2.1.1.2.1.1.3.2.3 | 3.3.3 3.3.5 | causa autem in hoc ponere | tertio assignat causam quare alii sic definierunt motum | Cause of the others' definitions of motion
3.1.1.2.1.1.2.1.1.3.2.3.1 | 3.3.5 | ~ | primo assignat causam eius quod dictum est | Motion as seeming indeterminate
3.1.1.2.1.1.2.1.1.3.2.3.2 | 3.3.5 3.3.6 | videri autem indeterminatum | secundo assignat causam cuiusdam quod supposuerat | Why motion seems indeterminate
3.1.1.2.1.1.2.1.2 | 3.2.1 3.4.1 | movetur autem movens | secundo inquirit cuius actus sit motus, utrum moventis aut mobilis | Whose act motion is: the mover's or the mobile's | B
3.1.1.2.1.1.2.1.2.1 | 3.4.2 | ~ | primo ostendit quod motus est actus mobilis | Motion as act of the mobile
3.1.1.2.1.1.2.1.2.1.1 | 3.4.2 | ~ | primo ponit definitionem motus, scilicet quod motus est actus mobilis | Motion defined as act of the mobile
3.1.1.2.1.1.2.1.2.1.1.1 | 3.4.2 3.4.3 | ~ | primo investigat definitionem motus | Search for the definition: the mover as moved
3.1.1.2.1.1.2.1.2.1.1.1.1 | 3.4.2 3.4.3 | ~ | primo probat quod omne movens movetur | Proof that every natural mover is moved
3.1.1.2.1.1.2.1.2.1.1.1.1.a1 | 3.4.3 | ~ | Quod autem movens moveatur, ostendit ex duobus | First argument | A
3.1.1.2.1.1.2.1.2.1.1.1.1.a2 | 3.4.4 | et cuius immobilitas | Secundo, ibi: et cuius immobilitas | Second argument | A
3.1.1.2.1.1.2.1.2.1.1.1.2 | 3.4.2 3.4.5 | ad hoc enim agere | secundo ostendit unde accidat ei moveri | Why it befalls the mover to be moved: acting by contact
3.1.1.2.1.1.2.1.2.1.1.2 | 3.4.2 3.4.6 | unde motus | secundo concludit eam | Conclusion: motion as act of the mobile as mobile
3.1.1.2.1.1.2.1.2.1.1.3 | 3.4.2 3.4.6 | accidit autem | tertio manifestat eam | The definition made plain: being moved as accidental to the mover
3.1.1.2.1.1.2.1.2.1.2 | 3.4.2 3.4.7 | et dubium autem | secundo ex hoc declarat quoddam quod poterat esse dubium | A doubtful point made clear: motion as in the mobile
3.1.1.2.1.1.2.1.2.2 | 3.4.2 3.4.8 | motivi autem actus | secundo quomodo se habet motus ad moventem | Motion as related to the mover
3.1.1.2.1.1.2.1.2.2.1 | 3.4.8 | ~ | Et primo proponit quod intendit | The act of the mover as not other than the act of the mobile
3.1.1.2.1.1.2.1.2.2.2 | 3.4.9 | oportet quidem enim | Secundo ibi: oportet quidem enim et cetera, manifestat propositum | The one act of mover and mobile made plain
3.1.1.2.1.1.2.1.2.2.2.1 | 3.4.9 | ~ | primo ostendit quod moventis est aliquis actus, sicut et mobilis | The mover as having an act, as the mobile has
3.1.1.2.1.1.2.1.2.2.2.2 | 3.4.10 | sed est activum mobilis | Secundo ibi: sed est activum mobilis | The same act of mover and moved
3.1.1.2.1.1.2.1.2.2.2.3 | 3.4.11 | sicut idem spatium | Tertio ibi: sicut idem spatium | Examples: one interval, two relations
3.1.1.2.1.1.2.1.2.3 | 3.4.2 3.5.1 | habet autem defectum | tertio movet dubitationem | Doubt whether action and passion are one motion
3.1.1.2.1.1.2.1.2.3.1 | 3.5.1 3.5.2 | ~ | Et primo movet dubitationem | The doubt raised
3.1.1.2.1.1.2.1.2.3.1.1 | 3.5.1 3.5.2 | ~ | primo praemittit quaedam ad dubitationem | Preliminaries to the doubt
3.1.1.2.1.1.2.1.2.3.1.2 | 3.5.1 3.5.3 | quoniam igitur utraque | secundo dubitationem prosequitur | Pursuit of the doubt
3.1.1.2.1.1.2.1.2.3.1.2.1 | 3.5.4 | at vero si hoc est | primo prosequitur secundum, ibi: at vero si hoc est | Action in the agent and passion in the patient
3.1.1.2.1.1.2.1.2.3.1.2.2 | 3.5.5 | si autem utraque | prosequitur aliud membrum, dicens | Action and passion both in the patient
3.1.1.2.1.1.2.1.2.3.1.2.3 | 3.5.6 | sed unus erit actus? | prosequitur aliud membrum. Potest enim aliquis dicere | Action and passion as one motion
3.1.1.2.1.1.2.1.2.3.1.2.3.a1 | 3.5.6 | ~ | Quorum primum est, quod idem sit actus diversorum | First absurdity | A
3.1.1.2.1.1.2.1.2.3.1.2.3.a2 | 3.5.6 | ~ | Secundum inconveniens est, quod si actio et passio sint unus motus | Second absurdity | A
3.1.1.2.1.1.2.1.2.3.1.2.3.a3 | 3.5.6 | ~ | Tertium inconveniens est, quod agere sit idem quod pati | Third absurdity | A
3.1.1.2.1.1.2.1.2.3.1.2.3.a4 | 3.5.6 | ~ | Quartum quod ex hoc sequitur | Fourth absurdity | A
3.1.1.2.1.1.2.1.2.3.2 | 3.5.1 3.5.7 | at neque actum | secundo solvit | Solution to the doubt
3.1.1.2.1.1.2.2 | 3.2.1 3.5.18 | quid quidem igitur motus | secundo in speciali | Motion defined in particular | B
3.1.1.2.1.2 | 3.1.5 3.6.1 | quoniam autem de natura | in secunda de infinito | The infinite | B
3.1.1.2.1.2.1 | 3.6.1 | ~ | Et primo ostendit quod ad scientiam naturalem pertinet determinare de infinito | The infinite as belonging to natural science | B
3.1.1.2.1.2.1.1 | 3.6.1 3.6.2 | ~ | Circa primum duo facit: primo ostendit quod ad scientiam naturalem pertinet determinare de infinito | Proof that the infinite belongs to natural science
3.1.1.2.1.2.1.1.1 | 3.6.2 | ~ | Primum ostendit et ratione et signo | Proof by reason
3.1.1.2.1.2.1.1.2 | 3.6.3 | signum enim quod huius scientiae | ostendit idem per signum acceptum a consideratione philosophorum naturalium | Proof by a sign from the natural philosophers
3.1.1.2.1.2.1.2 | 3.6.1 3.6.4 | et omnes tanquam principium | secundo ponit opiniones antiquorum philosophorum de infinito | The ancient opinions on the infinite
3.1.1.2.1.2.1.2.1 | 3.6.4 3.6.5 | ~ | Et primo ostendit in quo diversificabantur | Differences among the opinions on the infinite
3.1.1.2.1.2.1.2.1.1 | 3.6.4 3.6.5 | ~ | primo ponit opiniones philosophorum non naturalium de infinito | Opinions of the Pythagoreans and Platonists on the infinite
3.1.1.2.1.2.1.2.1.1.1 | 3.6.4 3.6.5 | ~ | primo ostendit in quo conveniebant Pythagorici et Platonici | Agreement of the Pythagoreans and Platonists: the infinite as existing per se
3.1.1.2.1.2.1.2.1.1.2 | 3.6.4 3.6.6 | praeter hoc quod Pythagorici | secundo in quo differebant | Difference between the Pythagoreans and Plato
3.1.1.2.1.2.1.2.1.1.2.1 | 3.6.6 | ~ | et primo quantum ad positionem infiniti | Difference in positing the infinite
3.1.1.2.1.2.1.2.1.1.2.2 | 3.6.6 3.6.7 | et hi quidem infinitum esse | secundo quantum ad radicem ipsius | Difference in the root of the infinite
3.1.1.2.1.2.1.2.1.2 | 3.6.4 3.6.8 | qui autem de natura omnes | secundo opiniones naturalium | Opinions of the natural philosophers on the infinite
3.1.1.2.1.2.1.2.2 | 3.6.4 3.6.10 | rationabiliter autem | secundo ostendit in quo omnes conveniebant | Agreement of all the opinions on the infinite
3.1.1.2.1.2.1.2.2.a1 | 3.6.10 | ~ | Quorum primum est, quod omnes posuerunt infinitum esse principium | First point of agreement | A
3.1.1.2.1.2.1.2.2.a2 | 3.6.10 | ~ | Secundum autem quod attribuebant infinito est | Second point of agreement | A
3.1.1.2.1.2.1.2.2.a3 | 3.6.10 | ~ | Tertium autem quod attribuebant infinito erat | Third point of agreement | A
3.1.1.2.1.2.1.2.2.a4 | 3.6.10 | ~ | Quartum autem quod infinito attribuebant est | Fourth point of agreement | A
3.1.1.2.1.2.2 | 3.6.1 3.7.1 | esse autem infinitum | secundo incipit determinare | Determination of the infinite | B
3.1.1.2.1.2.2.1 | 3.7.1 3.7.2 | ~ | Et primo obiicit ad utramque partem | Arguments on both sides of the question of the infinite | B
3.1.1.2.1.2.2.1.1 | 3.7.1 3.7.2 | ~ | primo ponit rationes ad ostendendum quod infinitum sit | Arguments that the infinite exists | B
3.1.1.2.1.2.2.1.1.a1 | 3.7.2 | ~ | Circa primum ponit quinque rationes. Quarum prima sumitur ex tempore | First argument | A
3.1.1.2.1.2.2.1.1.a2 | 3.7.3 | ~ | Secunda ratio sumitur ex divisione magnitudinum in infinitum | Second argument | A
3.1.1.2.1.2.2.1.1.a3 | 3.7.4 | ~ | Tertia ratio sumitur ex perpetuitate generationis et corruptionis | Third argument | A
3.1.1.2.1.2.2.1.1.a4 | 3.7.5 | ~ | Quarta ratio sumitur ex apparenti ratione finiti | Fourth argument | A
3.1.1.2.1.2.2.1.1.a5 | 3.7.6 | ~ | Quinta ratio sumitur ab apprehensione intellectus vel imaginationis | Fifth argument | A
3.1.1.2.1.2.2.1.2 | 3.7.1 3.7.7 | habet autem dubitationem | secundo ad ostendendum quod non sit | Arguments that the infinite does not exist | B
3.1.1.2.1.2.2.1.2.1 | 3.7.7 3.7.8 | ~ | Primo ostendit quaestionem esse dubitabilem | The question of the infinite as open to doubt | B
3.1.1.2.1.2.2.1.2.2 | 3.7.7 3.7.9 | primum ergo determinandum | secundo ostendit quot modis dicitur infinitum | The ways in which the infinite is said | B
3.1.1.2.1.2.2.1.2.2.a1 | 3.7.9 | ~ | Quarum prima est communis infinito et omnibus privative dictis | First division | A
3.1.1.2.1.2.2.1.2.2.a2 | 3.7.9 | amplius infinitum | Aliam divisionem propriam infiniti ponit | Second division | A
3.1.1.2.1.2.2.1.2.3 | 3.7.7 3.7.10 | separabile quidem igitur esse | tertio ponit rationes ad ostendendum infinitum non esse | Arguments excluding the infinite | B
3.1.1.2.1.2.2.1.2.3.1 | 3.7.10 | ~ | primo ad excludendum infinitum separatum, quod Platonici posuerunt | Arguments against the separate infinite of the Platonists | B
3.1.1.2.1.2.2.1.2.3.1.a1 | 3.7.10 | ~ | Circa primum ponit tres rationes | First argument | A
3.1.1.2.1.2.2.1.2.3.1.a2 | 3.7.11 | amplius quomodo contingit | Secundam rationem ponit | Second argument | A
3.1.1.2.1.2.2.1.2.3.1.a3 | 3.7.12 | manifestum autem est | Tertiam rationem ponit | Third argument | A
3.1.1.2.1.2.2.1.2.3.2 | 3.7.10 3.8.1 | rationabiliter quidem igitur | secundo ad excludendum infinitum a rebus sensibilibus | Arguments against an infinite in sensible things | B
3.1.1.2.1.2.2.1.2.3.2.1 | 3.8.1 3.8.2 | ~ | Et primo ostendit hoc per rationes logicas | Logical arguments against an infinite in sensible things | B
3.1.1.2.1.2.2.1.2.3.2.1.a1 | 3.8.2 | ~ | Ponit ergo duas logicas rationes | First argument | A
3.1.1.2.1.2.2.1.2.3.2.1.a2 | 3.8.3 | ~ | Secunda ratio ostendit quod non sit infinitum multitudine | Second argument | A
3.1.1.2.1.2.2.1.2.3.2.2 | 3.8.1 3.8.5 | physice autem magis | secundo per rationes naturales | Natural arguments against an infinite in sensible things | B
3.1.1.2.1.2.2.1.2.3.2.2.1 | 3.8.5 3.8.6 | ~ | Hic autem primo ostendit quod non sit corpus sensibile infinitum, supposito quod sint elementa finita multitudine | No infinite sensible body, supposing the elements finite in number | B
3.1.1.2.1.2.2.1.2.3.2.2.1.1 | 3.8.6 | ~ | Primo ergo ostendit quod non sit corpus sensibile compositum infinitum | No infinite composite body
3.1.1.2.1.2.2.1.2.3.2.2.1.2 | 3.8.8 | ~ | ostendit ulterius quod nec etiam corpus simplex | No infinite simple body
3.1.1.2.1.2.2.1.2.3.2.2.2 | 3.8.5 3.9.1 | oportet autem de omni | secundo ostendit idem universaliter | No infinite sensible body, universally | B
3.1.1.2.1.2.2.1.2.3.2.2.2.1 | 3.9.1 | ~ | Et primo dicit de quo est intentio | The intention: every body considered without supposition
3.1.1.2.1.2.2.1.2.3.2.2.2.2 | 3.9.1 | aptum enim natum est | ostendit propositum quatuor rationibus | Four arguments that no sensible body is infinite | U=Aquinas counts four reasons ("quatuor rationibus") but divides the first in three, so the four are made parts, not listed members
3.1.1.2.1.2.2.1.2.3.2.2.2.2.1 | 3.9.1 3.9.2 | ~ | Circa primam rationem tria facit | First argument: from natural place
3.1.1.2.1.2.2.1.2.3.2.2.2.2.1.1 | 3.9.1 3.9.2 | ~ | primo praesupponit quaedam necessaria ad rationem | Suppositions for the argument from natural place
3.1.1.2.1.2.2.1.2.3.2.2.2.2.1.1.a1 | 3.9.2 | ~ | Quorum primum est quod omne corpus sensibile habet aptitudinem naturalem | First supposition | A
3.1.1.2.1.2.2.1.2.3.2.2.2.2.1.1.a2 | 3.9.2 | ~ | Secundum est quod cuilibet corpori naturali convenit aliquis locus | Second supposition | A
3.1.1.2.1.2.2.1.2.3.2.2.2.2.1.1.a3 | 3.9.2 | ~ | Tertium est quod idem est locus naturalis totius et partis | Third supposition | A
3.1.1.2.1.2.2.1.2.3.2.2.2.2.1.2 | 3.9.1 3.9.3 | quare si quidem sit eiusdem speciei | secundo ponit rationem | The argument from natural place stated
3.1.1.2.1.2.2.1.2.3.2.2.2.2.1.3 | 3.9.1 3.9.7 | Anaxagoras autem inconvenienter | tertio excludit quandam falsam opinionem | Exclusion of Anaxagoras's opinion on the rest of the infinite
3.1.1.2.1.2.2.1.2.3.2.2.2.2.1.3.1 | 3.9.7 | ~ | Et primo ponit ipsum | Anaxagoras's opinion on the rest of the infinite
3.1.1.2.1.2.2.1.2.3.2.2.2.2.1.3.2 | 3.9.8 | tanquam ubi utique | improbat duabus rationibus quod dictum est | Refutation of Anaxagoras's opinion on the rest of the infinite
3.1.1.2.1.2.2.1.2.3.2.2.2.2.1.3.2.a1 | 3.9.8 | ~ | Quarum prima est quod Anaxagoras | First argument | A
3.1.1.2.1.2.2.1.2.3.2.2.2.2.1.3.2.a2 | 3.9.9 | similiter autem manifestum | Aliam autem rationem ponit | Second argument | A
3.1.1.2.1.2.2.1.2.3.2.2.2.2.2 | 3.9.1 3.9.10 | omnino autem manifestum | Secunda incipit ibi | Second argument: from heavy and light, up and the middle
3.1.1.2.1.2.2.1.2.3.2.2.2.2.3 | 3.9.1 3.9.11 | amplius omne corpus sensibile | tertia ibi | Third argument: from the differences of place
3.1.1.2.1.2.2.1.2.3.2.2.2.2.4 | 3.9.1 3.9.12 | simpliciter autem si impossibile | quarta ibi | Fourth argument: from the impossibility of an infinite place
3.1.1.2.1.2.2.2 | 3.7.1 3.10.1 | quod quidem igitur actu corpus | secundo solvit | The truth about the infinite | B
3.1.1.2.1.2.2.2.1 | 3.10.1 3.10.2 | ~ | Et primo ostendit an sit infinitum | Whether the infinite exists | B
3.1.1.2.1.2.2.2.1.1 | 3.10.1 3.10.2 | ~ | in prima ostendit quomodo infinitum sit | How the infinite exists
3.1.1.2.1.2.2.2.1.1.1 | 3.10.1 3.10.2 | ~ | primo ostendit quod infinitum quodammodo est, et quodammodo non est | The infinite as in one way being and in another not
3.1.1.2.1.2.2.2.1.1.2 | 3.10.1 3.10.3 | dicitur igitur | secundo determinat quod est in potentia, et non est sicut actu ens | The infinite as being in potency, not in act
3.1.1.2.1.2.2.2.1.1.3 | 3.10.1 3.10.4 | non oportet autem potentia ens | tertio manifestat quomodo sit in potentia | How the infinite is in potency
3.1.1.2.1.2.2.2.1.2 | 3.10.1 3.10.5 | aliter autem et in tempore | in secunda comparat diversa infinita ad invicem | Comparison of the diverse infinites
3.1.1.2.1.2.2.2.1.2.1 | 3.10.5 | ~ | Et primo comparat infinitum temporis et generationis, infinito quod est in magnitudinibus | The infinite of time and generation compared with the infinite in magnitudes
3.1.1.2.1.2.2.2.1.2.1.1 | 3.10.5 | ~ | Primo proponit quod intendit | The two infinites shown in different ways
3.1.1.2.1.2.2.2.1.2.1.2 | 3.10.6 | omnino quidem enim sic est | Secundo ibi: omnino quidem enim sic est | What is common to all infinites
3.1.1.2.1.2.2.2.1.2.1.3 | 3.10.7 | sed in magnitudinibus | Tertio ibi: sed in magnitudinibus | Difference between the two infinites
3.1.1.2.1.2.2.2.1.2.2 | 3.10.5 3.10.8 | quod autem secundum appositionem | secundo comparat infinitum secundum appositionem et infinitum secundum divisionem in magnitudinibus | The infinite by addition compared with the infinite by division
3.1.1.2.1.2.2.2.1.2.2.1 | 3.10.8 | ~ | primo ponit convenientiam inter utrumque infinitum | Agreement of the infinite by addition and by division
3.1.1.2.1.2.2.2.1.2.2.2 | 3.10.8 3.10.10 | non tamen excellit | secundo ostendit differentiam | Difference between the infinite by addition and by division
3.1.1.2.1.2.2.2.1.2.2.3 | 3.10.8 3.10.11 | quare excellere | tertio infert quandam conclusionem ex dictis | Conclusion: no addition exceeds every determinate magnitude
3.1.1.2.1.2.2.2.1.2.2.3.1 | 3.10.11 | ~ | Et primo inducit eam | The conclusion drawn
3.1.1.2.1.2.2.2.1.2.2.3.2 | 3.10.11 3.10.12 | quoniam et Plato | secundo manifestat per dictum Platonis | The conclusion made plain by Plato's saying
3.1.1.2.1.2.2.2.2 | 3.10.1 3.11.1 | accidit autem contrarium | secundo quid sit | What the infinite is | B
3.1.1.2.1.2.2.2.2.1 | 3.11.1 3.11.2 | ~ | Et circa hoc tria facit: primo ostendit quid sit infinitum | Definition of the infinite | B
3.1.1.2.1.2.2.2.2.1.1 | 3.11.1 3.11.2 | ~ | primo ostendit quid sit infinitum, excludens quorundam falsam definitionem | The true definition of the infinite, excluding a false one
3.1.1.2.1.2.2.2.2.1.1.1 | 3.11.1 3.11.2 | ~ | primo proponit quod intendit | The infinite as that of which there is always something outside
3.1.1.2.1.2.2.2.2.1.1.2 | 3.11.1 3.11.3 | signum autem | secundo manifestat propositum | The definition of the infinite made plain
3.1.1.2.1.2.2.2.2.1.1.2.1 | 3.11.3 | ~ | Et primo ostendit quod sua assignatio sit bona | The true definition as good
3.1.1.2.1.2.2.2.2.1.1.2.2 | 3.11.3 3.11.4 | cuius autem nihil est extra | secundo quod assignatio antiquorum sit incompetens | The ancients' definition as unfit
3.1.1.2.1.2.2.2.2.1.1.3 | 3.11.1 3.11.5 | unde melius est opinandum | tertio infert quandam conclusionem ex dictis | Conclusion: the infinite as part, not whole
3.1.1.2.1.2.2.2.2.1.2 | 3.11.1 3.11.6 | quoniam hinc accipiunt dignitatem | secundo excludit quandam falsam opinionem consequentem ex illa falsa definitione | Exclusion of the false opinion that the infinite contains all things
3.1.1.2.1.2.2.2.2.1.2.1 | 3.11.6 | ~ | Et primo communiter quantum ad omnes | Exclusion of the opinion in common
3.1.1.2.1.2.2.2.2.1.2.2 | 3.11.6 3.11.8 | quoniam si continet | secundo specialiter quantum ad Platonem | Exclusion of Plato's opinion in particular
3.1.1.2.1.2.2.2.2.2 | 3.11.1 3.12.1 | secundum rationem autem accidit | secundo ex hoc assignat rationem eorum quae de infinito dicuntur | Reasons for what is said of the infinite, from its definition | B
3.1.1.2.1.2.2.2.2.2.1 | 3.12.1 3.12.2 | ~ | Et primo eius quod dicitur de appositione et divisione infiniti | Addition and division of the infinite
3.1.1.2.1.2.2.2.2.2.1.1 | 3.12.1 3.12.2 | ~ | primo assignat rationem eius quod dicitur de infinito, circa divisionem vel appositionem in magnitudinibus | Addition and division in magnitudes
3.1.1.2.1.2.2.2.2.2.1.2 | 3.12.1 3.12.3 | rationabiliter autem est | secundo eius quod dicitur in numeris, per comparationem ad magnitudines | Addition and division in numbers, compared with magnitudes
3.1.1.2.1.2.2.2.2.2.1.2.1 | 3.12.3 | ~ | primo quidem quare in numeris aliquis terminus invenitur | A least term in numbers
3.1.1.2.1.2.2.2.2.2.1.2.2 | 3.12.4 | in plus autem semper est intelligere | assignat causam quare in numeris additio excedit omnem determinatam multitudinem | Number as exceeding every determinate multitude by addition
3.1.1.2.1.2.2.2.2.2.1.2.3 | 3.12.6 | in magnitudinibus autem | ostendit quod e contrario est in magnitudinibus | The contrary in magnitudes
3.1.1.2.1.2.2.2.2.2.2 | 3.12.1 3.12.8 | infinitum autem non idem est | secundo eius quod infinitum in diversis secundum ordinem invenitur | The infinite as found in diverse things in order
3.1.1.2.1.2.2.2.2.2.3 | 3.12.1 3.12.9 | non removet autem ratio | tertio eius quod mathematici utuntur infinito | The mathematicians' use of the infinite
3.1.1.2.1.2.2.2.2.2.4 | 3.12.1 3.12.10 | quoniam autem causae | quarto eius quod infinitum ponitur principium | The infinite as a principle: as matter
3.1.1.2.1.2.2.2.2.3 | 3.11.1 3.13.1 | reliquum autem est | tertio solvit rationes quae supra positae sunt | Solution to the arguments that the infinite exists | B
3.1.1.2.1.2.2.2.2.3.1 | 3.13.1 | ~ | Et primo dicit de quo est intentio | The intention: the infinite as not in act
3.1.1.2.1.2.2.2.2.3.2 | 3.13.1 3.13.2 | neque enim ut generatio | secundo exequitur propositum | Solutions to the five arguments
3.1.1.2.1.2.2.2.2.3.2.1 | 3.13.2 | ~ | Et primo solvit eam quae sumebatur ex parte generationis | Solution to the argument from generation
3.1.1.2.1.2.2.2.2.3.2.2 | 3.13.3 | amplius tangi et includi | solvit rationem quae sumebatur ex parte contactus | Solution to the argument from contact
3.1.1.2.1.2.2.2.2.3.2.3 | 3.13.4 | intelligentiae autem credere | solvit rationem quae sumitur ex parte intellectus et imaginationis | Solution to the argument from the intellect and imagination
3.1.1.2.1.2.2.2.2.3.2.4 | 3.13.5 | tempus autem et motus | solvit rationem acceptam ex tempore et motu | Solution to the argument from time and motion
3.1.1.2.1.2.2.2.2.3.2.5 | 3.13.6 | magnitudo autem neque divisione | solvit rationem sumptam ex parte magnitudinis | Solution to the argument from magnitude
3.1.1.2.2 | 3.1.5 4.1.1 | similiter autem necesse | secundo de aliis tribus, quae consequuntur ipsum extrinsece | Place, void, and time, which follow motion extrinsically | B
3.1.1.2.2.1 | 4.1.1 | ~ | Et primo de iis quae adveniunt motui extrinsece quasi mensurae mobilis | Measures of the mobile: place and void | B
3.1.1.2.2.1.1 | 4.1.1 | ~ | Circa primum duo facit: primo determinat de loco | Place | B
3.1.1.2.2.1.1.1 | 4.1.1 | ~ | primo ostendit quod determinandum est a naturali de loco | Place as to be determined by the natural philosopher | B
3.1.1.2.2.1.1.1.1 | 4.1.1 | ~ | Primo proponit quod intendit | Whether place is and what it is, as belonging to the natural philosopher
3.1.1.2.2.1.1.1.2 | 4.1.1 4.1.2 | et ea namque quae sunt | Secundo ibi: et ea namque quae sunt | Proof that the natural philosopher must determine place
3.1.1.2.2.1.1.1.2.1 | 4.1.1 4.1.2 | ~ | et primo ex parte ipsius loci | Proof from place itself
3.1.1.2.2.1.1.1.2.1.a1 | 4.1.2 | ~ | Circa primum ponit duas rationes: quarum prima talis est | First argument | A
3.1.1.2.2.1.1.1.2.1.a2 | 4.1.3 | et de motu qui communis maxime est | Secundam rationem ponit | Second argument | A
3.1.1.2.2.1.1.1.2.2 | 4.1.1 4.1.4 | habet autem multas dubitationes | secundo ex parte nostra | Proof from our side: the many doubts about place
3.1.1.2.2.1.1.2 | 4.1.1 4.1.5 | quod quidem igitur locus sit | secundo prosequitur propositum | Determination of place | B
3.1.1.2.2.1.1.2.1 | 4.1.5 4.1.6 | ~ | et primo per modum disputativum | Place considered by way of disputation | B
3.1.1.2.2.1.1.2.1.1 | 4.1.5 4.1.6 | ~ | primo inquirit disputative an sit locus | Whether place exists | B
3.1.1.2.2.1.1.2.1.1.1 | 4.1.5 4.1.6 | ~ | primo ponit rationes ad ostendendum locum esse | Arguments that place exists | B
3.1.1.2.2.1.1.2.1.1.1.1 | 4.1.5 4.1.6 | ~ | primo ostendit locum esse, rationibus acceptis a rei veritate | Arguments from the truth of the thing
3.1.1.2.2.1.1.2.1.1.1.1.a1 | 4.1.6 | ~ | Circa primum ponit duas rationes: in quarum prima sic procedit | First argument | A
3.1.1.2.2.1.1.2.1.1.1.1.a2 | 4.1.7 | amplius autem loci mutationes | Secundam rationem ponit | Second argument | A
3.1.1.2.2.1.1.2.1.1.1.2 | 4.1.5 4.1.8 | amplius vacuum | secundo ab opinionibus aliorum | Arguments from others' opinions
3.1.1.2.2.1.1.2.1.1.1.2.1 | 4.1.8 | ~ | Et primo ex opinione ponentium vacuum | Argument from the opinion of those who posit a void
3.1.1.2.2.1.1.2.1.1.1.2.2 | 4.1.9 | videbitur autem utique | Secundo ibi: videbitur autem utique | Argument from Hesiod's opinion
3.1.1.2.2.1.1.2.1.1.2 | 4.1.5 4.2.1 | at vero habet defectum | secundo ad ostendendum quod locus non sit | Arguments that place does not exist | B
3.1.1.2.2.1.1.2.1.1.2.a1 | 4.2.1 | ~ | hic ponit sex rationes ad ostendendum quod locus non sit | First argument | A
3.1.1.2.2.1.1.2.1.1.2.a2 | 4.2.3 | amplius, si vere corporis locus est | Secundam rationem ponit | Second argument | A
3.1.1.2.2.1.1.2.1.1.2.a3 | 4.2.4 | quid enim forte ponemus esse locum? | Tertiam rationem ponit | Third argument | A
3.1.1.2.2.1.1.2.1.1.2.a4 | 4.2.5 | amplius et cuius utique | Quartam rationem ponit | Fourth argument | A
3.1.1.2.2.1.1.2.1.1.2.a5 | 4.2.6 | amplius et ipse, si est aliquid eorum | Quintam rationem ponit | Fifth argument | A
3.1.1.2.2.1.1.2.1.1.2.a6 | 4.2.7 | amplius, sicut omne corpus | Sextam rationem ponit | Sixth argument | A
3.1.1.2.2.1.1.2.1.2 | 4.1.5 4.3.1 | quoniam autem aliud | secundo quid sit | What place is, by way of disputation | B
3.1.1.2.2.1.1.2.1.2.1 | 4.3.1 4.3.2 | ~ | Et primo ponit rationes disputativas ad ostendendum locum esse formam vel materiam | Arguments that place is form or matter
3.1.1.2.2.1.1.2.1.2.1.1 | 4.3.1 4.3.2 | ~ | primo ponit rationem ad ostendendum locum esse formam | Argument that place is form
3.1.1.2.2.1.1.2.1.2.1.2 | 4.3.1 4.3.4 | secundum autem quod videtur esse locus | secundo ad ostendendum locum esse materiam | Plato's argument that place is matter
3.1.1.2.2.1.1.2.1.2.1.3 | 4.3.1 4.3.7 | merito autem ex his | tertio inducit corollarium ex his | Corollary: the difficulty of knowing what place is
3.1.1.2.2.1.1.2.1.2.2 | 4.3.1 4.3.8 | at vero quod impossibile sit | secundo ponit rationes in contrarium | Arguments that place is neither form nor matter
3.1.1.2.2.1.1.2.1.2.2.a1 | 4.3.8 | ~ | ponit quinque rationes in contrarium | First argument | A
3.1.1.2.2.1.1.2.1.2.2.a2 | 4.3.9 | videtur autem semper | Secundam rationem ponit | Second argument | A
3.1.1.2.2.1.1.2.1.2.2.a3 | 4.3.10 | Platoni igitur dicendum est | Tertiam rationem ponit | Third argument | A
3.1.1.2.2.1.1.2.1.2.2.a4 | 4.3.11 | amplius quomodo ferretur | Quartam rationem ponit | Fourth argument | A
3.1.1.2.2.1.1.2.1.2.2.a5 | 4.3.12 | amplius cum ex aere fit aqua | Quintam rationem ponit | Fifth argument | A
3.1.1.2.2.1.1.2.2 | 4.1.5 4.4.1 | post haec autem accipiendum | secundo determinando veritatem | The truth about place | B
3.1.1.2.2.1.1.2.2.1 | 4.4.1 4.4.2 | ~ | Et primo praemittit quaedam quae sunt necessaria ad considerationem veritatis | Preliminaries to the truth about place | B
3.1.1.2.2.1.1.2.2.1.1 | 4.4.1 4.4.2 | ~ | primo ostendit quot modis dicitur aliquid esse in aliquo | The ways one thing is said to be in another
3.1.1.2.2.1.1.2.2.1.1.a1 | 4.4.2 | ~ | Quorum primus est, sicut digitus dicitur esse in manu | First way | A
3.1.1.2.2.1.1.2.2.1.1.a2 | 4.4.2 | ~ | Secundus modus est, prout totum dicitur esse in partibus | Second way | A
3.1.1.2.2.1.1.2.2.1.1.a3 | 4.4.2 | ~ | Tertius modus est, sicut homo dicitur esse in animali | Third way | A
3.1.1.2.2.1.1.2.2.1.1.a4 | 4.4.2 | ~ | Quartus modus est, sicut genus dicitur esse in speciebus | Fourth way | A
3.1.1.2.2.1.1.2.2.1.1.a5 | 4.4.2 | ~ | Quintus modus est, sicut sanitas dicitur esse in calidis | Fifth way | A
3.1.1.2.2.1.1.2.2.1.1.a6 | 4.4.2 | ~ | Sextus modus, sicut res Graecorum | Sixth way | A
3.1.1.2.2.1.1.2.2.1.1.a7 | 4.4.2 | ~ | Septimo modo dicitur aliquid esse in aliquo | Seventh way | A
3.1.1.2.2.1.1.2.2.1.1.a8 | 4.4.2 | ~ | Octavo modo dicitur esse aliquid in aliquo sicut in vase | Eighth way | A
3.1.1.2.2.1.1.2.2.1.2 | 4.4.1 4.4.4 | dubitabit autem aliquis | secundo inquirit utrum aliquid possit esse in seipso | Whether something can be in itself
3.1.1.2.2.1.1.2.2.1.2.1 | 4.4.4 | ~ | Primo ergo movet dubitationem | The doubt whether something can be in itself
3.1.1.2.2.1.1.2.2.1.2.2 | 4.4.5 | dupliciter autem hoc est | Secundo, ibi: dupliciter autem hoc est | Solution to the doubt whether something can be in itself
3.1.1.2.2.1.1.2.2.1.2.2.1 | 4.4.5 | ~ | Et primo ostendit quomodo possit esse aliquid in seipso | How something can be in itself: through its parts
3.1.1.2.2.1.1.2.2.1.2.2.2 | 4.4.5 4.4.6 | primum autem non contingit | secundo quomodo non possit | How nothing can be primarily in itself
3.1.1.2.2.1.1.2.2.1.2.2.2.1 | 4.4.6 | ~ | Et primo proponit quod intendit | Being primarily in itself and not primarily, distinguished
3.1.1.2.2.1.1.2.2.1.2.2.2.2 | 4.4.6 4.4.7 | neque igitur inductive considerantibus | secundo probat propositum | Proof that nothing is primarily in itself
3.1.1.2.2.1.1.2.2.1.2.2.2.2.1 | 4.4.7 | ~ | Et primo ostendit quod non sit aliquid primo in seipso per se | Nothing primarily in itself per se
3.1.1.2.2.1.1.2.2.1.2.2.2.2.1.1 | 4.4.7 | ~ | Dicit ergo primo quod considerando per inductionem | Proof by induction
3.1.1.2.2.1.1.2.2.1.2.2.2.2.1.2 | 4.4.8 | et ratione manifestum est | probat idem ratione | Proof by reason
3.1.1.2.2.1.1.2.2.1.2.2.2.2.2 | 4.4.7 4.4.9 | at vero neque secundum accidens | secundo quod non sit aliquid primo in seipso per accidens | Nothing primarily in itself per accidens
3.1.1.2.2.1.1.2.2.1.3 | 4.4.1 4.4.10 | quod autem Zeno opposuit | tertio solvit quaedam prius dubitata | Solution to some earlier doubts about place
3.1.1.2.2.1.1.2.2.1.3.1 | 4.4.10 | ~ | Et primo removet rationem Zenonis | Removal of Zeno's argument
3.1.1.2.2.1.1.2.2.1.3.2 | 4.4.11 | illud autem manifestum | solvit etiam dubitationes supra positas de quidditate loci | Solution to the doubts whether place is form or matter
3.1.1.2.2.1.1.2.2.2 | 4.4.1 4.5.1 | quid autem forte | secundo determinat veritatem | Determination of the truth about place | B
3.1.1.2.2.1.1.2.2.2.1 | 4.5.1 4.5.2 | ~ | Et primo praemittit quasdam suppositiones de loco | Suppositions about place | B
3.1.1.2.2.1.1.2.2.2.1.a1 | 4.5.2 | ~ | primo quidem quod locus contineat id cuius est locus | First supposition | A
3.1.1.2.2.1.1.2.2.2.1.a2 | 4.5.2 | ~ | Secunda suppositio est | Second supposition | A
3.1.1.2.2.1.1.2.2.2.1.a3 | 4.5.2 | ~ | Tertia suppositio est | Third supposition | A
3.1.1.2.2.1.1.2.2.2.1.a4 | 4.5.2 | ~ | Quarta suppositio est | Fourth supposition | A
3.1.1.2.2.1.1.2.2.2.2 | 4.5.1 4.5.3 | oportet autem tentare | secundo ostendit qualis debeat esse definitio danda de loco | What the definition of place must do | B
3.1.1.2.2.1.1.2.2.2.2.a1 | 4.5.3 | ~ | Primo quidem, ut ostendatur quid sit locus | First requirement | A
3.1.1.2.2.1.1.2.2.2.2.a2 | 4.5.3 | ~ | Secundo, ut solvantur quaecumque opposita sunt circa locum | Second requirement | A
3.1.1.2.2.1.1.2.2.2.2.a3 | 4.5.3 | ~ | Tertium est, quod ex definitione data manifestentur proprietates loci | Third requirement | A
3.1.1.2.2.1.1.2.2.2.2.a4 | 4.5.3 | ~ | Quartum est, quod ex definitione loci erit manifesta causa | Fourth requirement | A
3.1.1.2.2.1.1.2.2.2.3 | 4.5.1 4.5.4 | primum quidem igitur | tertio incipit determinare de loco | Place determined | B
3.1.1.2.2.1.1.2.2.2.3.1 | 4.5.4 4.5.5 | ~ | Et primo ostendit quid sit locus | What place is | B
3.1.1.2.2.1.1.2.2.2.3.1.1 | 4.5.4 4.5.5 | ~ | Circa primum duo facit: primo ostendit quid sit locus | Definition of place | B
3.1.1.2.2.1.1.2.2.2.3.1.1.1 | 4.5.4 4.5.5 | ~ | primo praemittit quaedam quae sunt necessaria ad investigandum definitionem loci | Preliminaries to the definition of place | B U=Aquinas counts four ("quatuor praemittit"), but divides the fourth, so the four are made parts, not listed members
3.1.1.2.2.1.1.2.2.2.3.1.1.1.1 | 4.5.5 | ~ | Circa primum quatuor praemittit. Quorum primum est | First preliminary: place sought only because of local motion
3.1.1.2.2.1.1.2.2.2.3.1.1.1.2 | 4.5.6 | est autem quod movetur aliud | Secundum ponit ibi: est autem quod movetur aliud | Second preliminary: things moved per se and per accidens
3.1.1.2.2.1.1.2.2.2.3.1.1.1.3 | 4.5.7 | quoniam autem dicimus esse | Tertium ponit ibi: quoniam autem dicimus esse | Third preliminary: being primarily in the extremity of the container
3.1.1.2.2.1.1.2.2.2.3.1.1.1.4 | 4.5.8 | cum quidem igitur non divisum | Quartum ponit ibi: cum quidem igitur non divisum | Fourth preliminary: the contained as in place only when divided from the container
3.1.1.2.2.1.1.2.2.2.3.1.1.1.4.1 | 4.5.8 | ~ | Et primo ponit | The fourth preliminary stated
3.1.1.2.2.1.1.2.2.2.3.1.1.1.4.2 | 4.5.8 4.5.9 | et cum continuum | secundo probat | Proof of the fourth preliminary
3.1.1.2.2.1.1.2.2.2.3.1.1.1.4.2.a1 | 4.5.9 | ~ | probat istud quartum duabus rationibus | First argument | A
3.1.1.2.2.1.1.2.2.2.3.1.1.1.4.2.a2 | 4.5.10 | amplius, cum non divisum sit | Secundam rationem ponit | Second argument | A
3.1.1.2.2.1.1.2.2.2.3.1.1.2 | 4.5.4 4.6.1 | iam igitur manifestum ex | secundo incipit investigare loci definitionem | Search for the definition of place | B
3.1.1.2.2.1.1.2.2.2.3.1.1.2.1 | 4.6.1 4.6.2 | ~ | primo investigat particulas definitionis | The parts of the definition of place
3.1.1.2.2.1.1.2.2.2.3.1.1.2.1.1 | 4.6.1 4.6.2 | ~ | primo investigat genus loci | The genus of place
3.1.1.2.2.1.1.2.2.2.3.1.1.2.1.1.1 | 4.6.1 4.6.2 | ~ | primo proponit divisionem | Division: form, matter, space, or the limit of the container
3.1.1.2.2.1.1.2.2.2.3.1.1.2.1.1.2 | 4.6.1 4.6.3 | horum autem, quod non contingat | secundo excludit tria membra divisionis | Exclusion of form, space, and matter
3.1.1.2.2.1.1.2.2.2.3.1.1.2.1.1.2.1 | 4.6.3 | ~ | Et primo proponit quod intendit | The exclusion proposed
3.1.1.2.2.1.1.2.2.2.3.1.1.2.1.1.2.2 | 4.6.3 4.6.4 | sed propter id quod continet, videtur forma | Secundo prosequitur | The exclusion pursued
3.1.1.2.2.1.1.2.2.2.3.1.1.2.1.1.2.2.1 | 4.6.3 4.6.4 | ~ | et primo de forma | Place as not form
3.1.1.2.2.1.1.2.2.2.3.1.1.2.1.1.2.2.1.1 | 4.6.4 | ~ | primo ponit quare forma videatur esse locus | Why form seems to be place
3.1.1.2.2.1.1.2.2.2.3.1.1.2.1.1.2.2.1.2 | 4.6.5 | sunt quidem igitur utraque | Secundo, ibi: sunt quidem igitur utraque | Proof that form is not place
3.1.1.2.2.1.1.2.2.2.3.1.1.2.1.1.2.2.2 | 4.6.3 4.6.6 | sed ex eo quod mutatur | secundo de spatio | Place as not space
3.1.1.2.2.1.1.2.2.2.3.1.1.2.1.1.2.2.2.1 | 4.6.6 | ~ | et primo ponit quare spatium videtur esse locus | Why space seems to be place
3.1.1.2.2.1.1.2.2.2.3.1.1.2.1.1.2.2.2.2 | 4.6.6 4.6.7 | hoc autem non est | secundo ostendit quod non sit locus | Proof that space is not place
3.1.1.2.2.1.1.2.2.2.3.1.1.2.1.1.2.2.2.2.a1 | 4.6.7 | ~ | ostendit quod spatium non sit locus, duabus rationibus | First argument | A
3.1.1.2.2.1.1.2.2.2.3.1.1.2.1.1.2.2.2.2.a2 | 4.6.8 | simul autem erit et locus | ponit secundam rationem | Second argument | A
3.1.1.2.2.1.1.2.2.2.3.1.1.2.1.1.2.2.3 | 4.6.3 4.6.10 | et materia etiam videtur | tertio de materia | Place as not matter
3.1.1.2.2.1.1.2.2.2.3.1.1.2.1.1.2.2.3.1 | 4.6.10 | ~ | Et primo ostendit quare materia videtur esse locus | Why matter seems to be place
3.1.1.2.2.1.1.2.2.2.3.1.1.2.1.1.2.2.3.2 | 4.6.10 4.6.11 | sed materia quidem | secundo ostendit quod non sit locus | Proof that matter is not place
3.1.1.2.2.1.1.2.2.2.3.1.1.2.1.1.3 | 4.6.1 4.6.12 | si igitur nihil horum | tertio concludit quartum | Conclusion: place as the limit of the containing body
3.1.1.2.2.1.1.2.2.2.3.1.1.2.1.2 | 4.6.1 4.6.13 | videtur autem magnum aliquid | secundo differentiam completivam definitionis eius | The completing difference of place: immobility
3.1.1.2.2.1.1.2.2.2.3.1.1.2.1.2.1 | 4.6.13 | ~ | primo ostendit quod ex hac differentia non debite considerata insurrexit quidam error circa locum | An error from immobility wrongly considered
3.1.1.2.2.1.1.2.2.2.3.1.1.2.1.2.2 | 4.6.13 4.6.14 | est autem sicut vas | secundo ostendit quomodo sit intelligenda immobilitas loci | How the immobility of place is to be understood
3.1.1.2.2.1.1.2.2.2.3.1.1.2.2 | 4.6.1 4.6.16 | quare terminus | secundo concludit definitionem | Conclusion: place as the first immobile limit of the container
3.1.1.2.2.1.1.2.2.2.3.1.1.2.3 | 4.6.1 4.6.17 | et propter hoc medium | tertio ostendit eam bene assignatam | The definition of place as well assigned
3.1.1.2.2.1.1.2.2.2.3.1.1.2.3.a1 | 4.6.17 | ~ | Quorum primum est, quod propter hoc quod locus est continens immobile | First point | A
3.1.1.2.2.1.1.2.2.2.3.1.1.2.3.a2 | 4.6.17 | et propter hoc planum videtur | Secundum ponit ibi: et propter hoc planum videtur | Second point | A
3.1.1.2.2.1.1.2.2.2.3.1.1.2.3.a3 | 4.6.17 | amplius, simul cum re | Tertium ponit ibi: amplius, simul cum re | Third point | A
3.1.1.2.2.1.1.2.2.2.3.1.2 | 4.5.4 4.7.1 | cui quidem igitur | secundo quomodo aliquid sit in loco | How something is in place | B
3.1.1.2.2.1.1.2.2.2.3.1.2.1 | 4.7.1 4.7.2 | ~ | primo ostendit qualiter aliquid simpliciter sit in loco, et qualiter non | Being in place _simpliciter_, and not
3.1.1.2.2.1.1.2.2.2.3.1.2.2 | 4.7.1 4.7.10 | unde et si aqua fiat | secundo ostendit quomodo illud quod non est simpliciter in loco, secundum quid in loco sit | Being in place in some respect: the last sphere
3.1.1.2.2.1.1.2.2.2.3.1.2.2.1 | 4.7.10 4.7.11 | ~ | primo enim manifestat quomodo sphaera ultima est in loco | How the last sphere is in place
3.1.1.2.2.1.1.2.2.2.3.1.2.2.1.1 | 4.7.10 4.7.11 | ~ | primo manifestat quod ultima sphaera est in loco per partes | The last sphere as in place through its parts
3.1.1.2.2.1.1.2.2.2.3.1.2.2.1.2 | 4.7.10 4.7.12 | sicut autem dictum est, alia quidem | secundo quomodo partes eius sunt in loco | How the parts of the last sphere are in place
3.1.1.2.2.1.1.2.2.2.3.1.2.2.1.3 | 4.7.10 4.7.13 | et alia quidem per se | tertio quomodo ex partibus competat toti esse in loco | How being in place belongs to the whole through its parts
3.1.1.2.2.1.1.2.2.2.3.1.2.2.2 | 4.7.10 4.7.14 | unde movetur circulariter | secundo infert conclusionem ex dictis | Conclusion: the heaven as moved circularly
3.1.1.2.2.1.1.2.2.2.3.2 | 4.5.4 4.8.1 | manifestum autem ex his | secundo solvit dubitationes prius positas | Solution to the earlier doubts about place | B
3.1.1.2.2.1.1.2.2.2.3.2.a1 | 4.8.2 | ~ | Quarum una erat | First doubt | A
3.1.1.2.2.1.1.2.2.2.3.2.a2 | 4.8.3 | ~ | Alia ratio fuit, quod si locus corporis | Second doubt | A
3.1.1.2.2.1.1.2.2.2.3.2.a3 | 4.8.4 | ~ | Alia ratio fuit, quod si locus est aliquid | Third doubt | A
3.1.1.2.2.1.1.2.2.2.3.2.a4 | 4.8.5 | ~ | Item alia ratio fuit | Fourth doubt | A
3.1.1.2.2.1.1.2.2.2.3.3 | 4.5.4 4.8.6 | et fertur igitur in sui ipsius | tertio assignat causam naturalium proprietatum loci | Causes of the natural properties of place | B
3.1.1.2.2.1.1.2.2.2.3.3.1 | 4.8.6 | ~ | Et primo quantum ad hoc, quod corpus naturaliter fertur ad proprium locum | Bodies as carried naturally to their own place
3.1.1.2.2.1.1.2.2.2.3.3.2 | 4.8.6 4.8.7 | et manet igitur natura | secundo quantum ad hoc, quod corpus naturaliter quiescit in suo loco | Bodies as resting naturally in their own place
3.1.1.2.2.1.2 | 4.1.1 4.9.1 | eodem autem modo accipiendum | secundo de vacuo | The void | B
3.1.1.2.2.1.2.1 | 4.9.1 | ~ | primo manifestat suam intentionem | The intention concerning the void | B
3.1.1.2.2.1.2.1.1 | 4.9.1 | ~ | primo ostendit quod ad philosophum naturalem pertinet determinare de vacuo | The void as belonging to the natural philosopher
3.1.1.2.2.1.2.1.2 | 4.9.1 4.9.2 | incipere autem | secundo ostendit quo ordine de vacuo determinandum sit | The order of determining the void
3.1.1.2.2.1.2.2 | 4.9.1 4.9.3 | alii quidem igitur | secundo prosequitur propositum | Determination of the void | B
3.1.1.2.2.1.2.2.1 | 4.9.3 4.9.4 | ~ | Et primo praemittit ea quae sunt necessaria ad inquirendum veritatem de vacuo | Preliminaries to the truth about the void | B
3.1.1.2.2.1.2.2.1.1 | 4.9.3 4.9.4 | ~ | primo ponit rationes ponentium et negantium esse vacuum | Arguments of those who deny and those who affirm the void | B
3.1.1.2.2.1.2.2.1.1.1 | 4.9.3 4.9.4 | ~ | primo ponit rationem negantium esse vacuum | The argument of those who deny the void
3.1.1.2.2.1.2.2.1.1.2 | 4.9.3 4.9.6 | sed affirmantes | secundo rationes affirmantium | Arguments of those who affirm the void
3.1.1.2.2.1.2.2.1.1.2.1 | 4.9.6 4.9.7 | ~ | Et primo eorum qui locuti sunt de vacuo naturaliter | Those who spoke of the void naturally
3.1.1.2.2.1.2.2.1.1.2.1.1 | 4.9.6 4.9.7 | ~ | primo ponit rationem eorum qui ponebant vacuum esse quoddam spatium a corporibus separatum | The void as a space separate from bodies
3.1.1.2.2.1.2.2.1.1.2.1.1.1 | 4.9.6 4.9.7 | ~ | primo ponit rationem ponentium esse vacuum | The argument from motion for a separate void
3.1.1.2.2.1.2.2.1.1.2.1.1.2 | 4.9.6 4.9.8 | Melissus quidem igitur | secundo ponit quomodo Melissus e converso illa ratione utebatur | Melissus's use of the same argument in reverse
3.1.1.2.2.1.2.2.1.1.2.1.2 | 4.9.6 4.9.9 | alio vero modo | secundo eorum qui ponebant vacuum in corporibus | The void as within bodies
3.1.1.2.2.1.2.2.1.1.2.1.2.a1 | 4.9.9 | ~ | ponit tres rationes ponentium vacuum esse in corporibus | First argument | A
3.1.1.2.2.1.2.2.1.1.2.1.2.a2 | 4.9.10 | amplius autem et augmentum | Secundam rationem ponit | Second argument | A
3.1.1.2.2.1.2.2.1.1.2.1.2.a3 | 4.9.11 | testimonium autem | Tertiam rationem ponit | Third argument | A
3.1.1.2.2.1.2.2.1.1.2.2 | 4.9.6 4.9.12 | esse autem affirmaverunt | secundo eorum qui locuti sunt non naturaliter | The Pythagoreans, who did not speak of the void naturally
3.1.1.2.2.1.2.2.1.2 | 4.9.3 4.10.1 | ad quale autem | secundo ponit communem opinionem de vacuo, ostendens quid sit de ratione vacui | The common opinion of the void | B
3.1.1.2.2.1.2.2.1.2.1 | 4.10.1 4.10.2 | ~ | primo ostendit quid significetur nomine vacui | What the name "void" signifies
3.1.1.2.2.1.2.2.1.2.1.1 | 4.10.1 4.10.2 | ~ | primo dicit de quo est intentio | The meaning of the name as the starting point
3.1.1.2.2.1.2.2.1.2.1.2 | 4.10.1 4.10.3 | videtur autem | secundo exequitur propositum | The meanings of "void"
3.1.1.2.2.1.2.2.1.2.1.2.1 | 4.10.3 4.10.4 | ~ | et primo ponit significationem communiorem | The more common meaning of "void"
3.1.1.2.2.1.2.2.1.2.1.2.1.1 | 4.10.3 4.10.4 | ~ | primo ostendit quid significet nomen vacui | The void as a place in which there is nothing
3.1.1.2.2.1.2.2.1.2.1.2.1.2 | 4.10.3 4.10.5 | sed inconveniens est | secundo quid oportet addere ad illam significationem | What must be added: a place without tangible body
3.1.1.2.2.1.2.2.1.2.1.2.1.3 | 4.10.3 4.10.6 | unde et si | tertio removet quandam dubitationem | Removal of a doubt about color and sound
3.1.1.2.2.1.2.2.1.2.1.2.2 | 4.10.3 4.10.7 | alio autem modo | secundo significationem secundum usum Platonicorum | The Platonists' meaning of "void"
3.1.1.2.2.1.2.2.1.2.2 | 4.10.1 4.10.8 | quoniam autem de loco | secundo ostendit quomodo vacuum aliqui esse posuerunt | How some posited the void
3.1.1.2.2.1.2.2.1.2.2.1 | 4.10.8 | ~ | Et primo quid dicebant esse vacuum | What the void was said to be
3.1.1.2.2.1.2.2.1.2.2.2 | 4.10.8 4.10.9 | et propter eadem acceptum | secundo propter quid vacuum ponebant | Why the void was posited
3.1.1.2.2.1.2.2.1.2.3 | 4.10.1 4.10.10 | neque una autem | tertio excludit rationes ponentium vacuum esse | Exclusion of the arguments for the void
3.1.1.2.2.1.2.2.1.2.3.1 | 4.10.10 4.10.11 | ~ | Primo ergo excludit rationes ponentium vacuum separatum | Exclusion of the argument for a separate void
3.1.1.2.2.1.2.2.1.2.3.2 | 4.10.10 4.10.12 | contingit autem densari | secundo ponentium vacuum in corporibus | Exclusion of the arguments for a void within bodies
3.1.1.2.2.1.2.2.1.2.3.2.1 | 4.10.12 | ~ | Et primo rationem quae procedebat ex condensatione | Exclusion of the argument from condensation
3.1.1.2.2.1.2.2.1.2.3.2.2 | 4.10.13 | et augmentari | Secundo ibi: et augmentari | Exclusion of the argument from growth
3.1.1.2.2.1.2.2.1.2.3.2.3 | 4.10.14 | omnino autem et quae est de augmento | Tertio ibi: omnino autem et quae est de augmento | Exclusion of the arguments from growth and from water poured on ashes together
3.1.1.2.2.1.2.2.2 | 4.9.3 4.11.1 | quoniam autem non est | secundo incipit inquirere veritatem | The truth about the void | B
3.1.1.2.2.1.2.2.2.1 | 4.11.1 4.11.2 | ~ | Et primo ostendit vacuum non esse separatum | No separate void | B
3.1.1.2.2.1.2.2.2.1.1 | 4.11.1 4.11.2 | ~ | primo ostendit vacuum separatum non esse, ex parte motus | No separate void, from motion | B
3.1.1.2.2.1.2.2.2.1.1.1 | 4.11.1 4.11.2 | ~ | primo ostendit vacuum non esse ex parte motus; secundo | Proof from motion itself | B
3.1.1.2.2.1.2.2.2.1.1.1.a1 | 4.11.2 | ~ | Circa primum ponit sex rationes | First argument | A
3.1.1.2.2.1.2.2.2.1.1.1.a2 | 4.11.3 | amplius, si est | Secundam rationem ponit | Second argument | A
3.1.1.2.2.1.2.2.2.1.1.1.a3 | 4.11.4 | accidit autem dicentibus | Tertiam rationem ponit | Third argument | A
3.1.1.2.2.1.2.2.2.1.1.1.a4 | 4.11.5 | deinde quoniam omnis motus | Quartam rationem ponit | Fourth argument | A
3.1.1.2.2.1.2.2.2.1.1.1.a5 | 4.11.6 | amplius, nunc quidem proiecta | Quintam rationem ponit | Fifth argument | A
3.1.1.2.2.1.2.2.2.1.1.1.a6 | 4.11.7 | amplius nullus utique | Sextam rationem ponit | Sixth argument | A
3.1.1.2.2.1.2.2.2.1.1.2 | 4.11.1 4.12.1 | amplius autem et ex his | secundo ex parte velocitatis et tarditatis in motu | Proof from the speed and slowness of motion | B
3.1.1.2.2.1.2.2.2.1.1.2.1 | 4.12.1 | ~ | primo assignat causas propter quas velocitas et tarditas est in motu | Causes of speed and slowness: the medium and the mobile
3.1.1.2.2.1.2.2.2.1.1.2.2 | 4.12.1 4.12.2 | hoc igitur per quod fertur | secundo ex illis causis argumentatur ad propositum | Arguments from the causes of speed and slowness
3.1.1.2.2.1.2.2.2.1.1.2.2.1 | 4.12.2 4.12.3 | ~ | Et primo ex differentia medii | Argument from the difference of the medium
3.1.1.2.2.1.2.2.2.1.1.2.2.1.1 | 4.12.2 4.12.3 | ~ | primo ponit rationem; secundo eam recapitulando | The argument from the medium stated
3.1.1.2.2.1.2.2.2.1.1.2.2.1.1.1 | 4.12.2 4.12.3 | ~ | primo ponit rationem; secundo ostendit conclusionem | The argument from the medium posited
3.1.1.2.2.1.2.2.2.1.1.2.2.1.1.2 | 4.12.2 4.12.6 | sit enim z vacuum | secundo ostendit conclusionem sequi ex praemissis | The conclusion shown by reduction to the impossible
3.1.1.2.2.1.2.2.2.1.1.2.2.1.2 | 4.12.2 4.12.7 | sed sicut in capitulo | secundo eam recapitulando recolligit | Summary of the argument from the medium
3.1.1.2.2.1.2.2.2.1.1.2.2.2 | 4.12.2 4.12.13 | secundum autem eorum | secundo ex differentia mobilis | Argument from the difference of the mobile
3.1.1.2.2.1.2.2.2.1.2 | 4.11.1 4.13.1 | et per se autem | secundo ex consideratione qua ipsum vacuum consideratur secundum se | No separate void, from the void considered in itself | B
3.1.1.2.2.1.2.2.2.1.2.a1 | 4.13.1 | ~ | et hoc ostendit tribus rationibus | First argument | A
3.1.1.2.2.1.2.2.2.1.2.a2 | 4.13.2 | amplius autem manifestum est | Secundam rationem ponit | Second argument | A
3.1.1.2.2.1.2.2.2.1.2.a3 | 4.13.3 | amplius oportet | Tertiam rationem ponit | Third argument | A
3.1.1.2.2.1.2.2.2.2 | 4.11.1 4.14.1 | sunt autem quidam | secundo ostendit vacuum non esse corporibus inditum | No void within bodies | B
3.1.1.2.2.1.2.2.2.2.1 | 4.14.1 4.14.2 | ~ | primo ponit rationem ponentium sic vacuum | The argument from rare and dense for a void within bodies
3.1.1.2.2.1.2.2.2.2.2 | 4.14.1 4.14.3 | si igitur rarum dicunt | secundo improbat eorum positionem | Refutation of the void within bodies
3.1.1.2.2.1.2.2.2.2.2.1 | 4.14.3 | ~ | Et primo secundum unum intellectum | Refutation of the void as separate pores
3.1.1.2.2.1.2.2.2.2.2.2 | 4.14.3 4.14.4 | si autem non est separabile | secundo secundum alium | Refutation of the void as not separable from the body
3.1.1.2.2.1.2.2.2.2.2.2.a1 | 4.14.4 | ~ | improbat praedictam positionem quantum ad secundum intellectum, quatuor rationibus | First argument | A
3.1.1.2.2.1.2.2.2.2.2.2.a2 | 4.14.5 | postea motus causa | Secundam rationem ponit | Second argument | A
3.1.1.2.2.1.2.2.2.2.2.2.a3 | 4.14.6 | amplius quomodo | Tertiam rationem ponit | Third argument | A
3.1.1.2.2.1.2.2.2.2.2.2.a4 | 4.14.7 | et manifestum est | Quartam rationem ponit | Fourth argument | A
3.1.1.2.2.1.2.2.2.2.3 | 4.14.1 4.14.8 | quoniam autem vacuum | tertio solvit rationem ipsorum | Solution to the argument from rare and dense
3.1.1.2.2.1.2.2.2.2.3.1 | 4.14.8 | ~ | Et primo repetit eam, magis ipsam explanans | The argument from rare and dense restated
3.1.1.2.2.1.2.2.2.2.3.2 | 4.14.8 4.14.9 | nos autem dicimus | secundo solvit eam | The solution itself: one matter for the great and the small
3.1.1.2.2.1.2.2.2.2.3.2.1 | 4.14.9 4.14.10 | ~ | Et primo ostendit propositum | Proof that rare and dense need no void
3.1.1.2.2.1.2.2.2.2.3.2.1.1 | 4.14.9 4.14.10 | ~ | primo manifestat propositum per rationem | Proof by reason
3.1.1.2.2.1.2.2.2.2.3.2.1.1.1 | 4.14.9 4.14.10 | ~ | primo praemittit quaedam necessaria ad propositum | Premises of the proof
3.1.1.2.2.1.2.2.2.2.3.2.1.1.1.a1 | 4.14.10 | ~ | Quorum primum est, quod una est materia contrariorum | First premise | A
3.1.1.2.2.1.2.2.2.2.3.2.1.1.1.a2 | 4.14.10 | ~ | Secundum est, quod omne quod in actu est | Second premise | A
3.1.1.2.2.1.2.2.2.2.3.2.1.1.1.a3 | 4.14.10 | ~ | Tertium est, quod materia non est separabilis a contrariis | Third premise | A
3.1.1.2.2.1.2.2.2.2.3.2.1.1.1.a4 | 4.14.10 | ~ | Quartum est, quod materia per hoc quod nunc est sub uno contrario | Fourth premise | A
3.1.1.2.2.1.2.2.2.2.3.2.1.1.2 | 4.14.9 4.14.11 | est igitur et corporis | secundo probat propositum | The proof from the premises
3.1.1.2.2.1.2.2.2.2.3.2.1.2 | 4.14.9 4.14.12 | sicut enim ex frigido fit calidum | secundo per exempla | Proof by examples from other alterations
3.1.1.2.2.1.2.2.2.2.3.2.1.3 | 4.14.9 4.14.13 | est autem densum quidem | tertio per effectus rari et densi | Proof by the effects of rare and dense
3.1.1.2.2.1.2.2.2.2.3.2.2 | 4.14.9 4.14.14 | ex dictis igitur manifestum est | secundo inducit conclusionem principaliter intentam | Conclusion: no void, separate or within bodies
3.1.1.2.2.2 | 4.1.1 4.15.1 | consequens autem dictis | secundo de tempore, quod est mensura ipsius motus | Time, the measure of motion | B
3.1.1.2.2.2.1 | 4.15.1 | ~ | Et primo dicit de quo est intentio, et quo ordine procedendum sit | The intention and order concerning time
3.1.1.2.2.2.2 | 4.15.1 | quod quidem igitur | secundo prosequitur propositum | Determination of time | B
3.1.1.2.2.2.2.1 | 4.15.1 4.15.2 | ~ | et primo opponendo | Time considered by way of objection | B
3.1.1.2.2.2.2.1.1 | 4.15.1 4.15.2 | ~ | primo opponendo inquirit an tempus sit | Whether time exists | B
3.1.1.2.2.2.2.1.1.1 | 4.15.1 4.15.2 | ~ | primo ponit duas rationes ad ostendendum tempus non esse | Arguments that time does not exist
3.1.1.2.2.2.2.1.1.1.a1 | 4.15.2 | ~ | Prima ergo ratio talis est | First argument | A
3.1.1.2.2.2.2.1.1.1.a2 | 4.15.3 | adhuc autem omnis | Secundam rationem ponit | Second argument | A
3.1.1.2.2.2.2.1.1.2 | 4.15.1 4.15.4 | amplius autem ipsum nunc | secundo inquirit de nunc, utrum sit unum nunc in toto tempore vel plura | Whether the now is one or many
3.1.1.2.2.2.2.1.1.2.1 | 4.15.4 | ~ | primo movet quaestionem | The question whether the now is one or many
3.1.1.2.2.2.2.1.1.2.2 | 4.15.4 4.15.5 | si quidem enim nunc | secundo obiicit ad unam partem | Argument that the now is not ever other
3.1.1.2.2.2.2.1.1.2.3 | 4.15.4 4.15.6 | at vero neque nunc | tertio ad alteram | Arguments that the now is not one and the same
3.1.1.2.2.2.2.1.1.2.3.a1 | 4.15.6 | ~ | ostendit quod non possit esse unum et idem nunc, duabus rationibus | First argument | A
3.1.1.2.2.2.2.1.1.2.3.a2 | 4.15.7 | amplius si simul esse | Secundam rationem ponit | Second argument | A
3.1.1.2.2.2.2.1.2 | 4.15.1 4.16.1 | quid autem sit tempus | secundo quid sit | What time is, by way of disputation | B
3.1.1.2.2.2.2.1.2.1 | 4.16.1 | ~ | Et primo improbat positiones aliorum | Refutation of others' positions on time
3.1.1.2.2.2.2.1.2.1.1 | 4.16.1 | ~ | primo ponit opiniones aliorum de tempore | Others' opinions: time as the motion of the whole, or as the sphere itself
3.1.1.2.2.2.2.1.2.1.2 | 4.16.1 4.16.2 | quamvis circulationis | secundo improbat eas | Refutation of the opinions on time
3.1.1.2.2.2.2.1.2.1.2.1 | 4.16.2 | ~ | et primo primam | Refutation of the opinion that time is the motion of the whole
3.1.1.2.2.2.2.1.2.1.2.1.a1 | 4.16.2 | ~ | Circa primum ponit duas rationes: quarum prima talis est | First argument | A
3.1.1.2.2.2.2.1.2.1.2.1.a2 | 4.16.2 | amplius autem | Secundam rationem ponit ibi: amplius autem | Second argument | A
3.1.1.2.2.2.2.1.2.1.2.2 | 4.16.2 4.16.3 | totius autem sphaera | secundo secundam | Refutation of the opinion that time is the sphere of the whole
3.1.1.2.2.2.2.1.2.2 | 4.16.1 4.16.4 | quoniam autem videtur maxime | secundo inquirit quomodo se habeat tempus ad motum | Time as related to motion
3.1.1.2.2.2.2.1.2.2.1 | 4.16.4 | ~ | Et primo ostendit quod tempus non est motus | Time as not motion
3.1.1.2.2.2.2.1.2.2.1.a1 | 4.16.4 | ~ | Circa primum ponit duas rationes | First argument | A
3.1.1.2.2.2.2.1.2.2.1.a2 | 4.16.5 | amplius autem mutatio | Secundam rationem ponit | Second argument | A
3.1.1.2.2.2.2.1.2.2.2 | 4.16.4 4.16.6 | at vero neque sine motu | secundo quod non est sine motu | Time as not without motion
3.1.1.2.2.2.2.2 | 4.15.1 4.17.1 | accipiendum autem | secundo determinando veritatem | The truth about time | B
3.1.1.2.2.2.2.2.1 | 4.17.1 4.17.2 | ~ | Et primo determinat veritatem de tempore | Determination of the truth about time | B
3.1.1.2.2.2.2.2.1.1 | 4.17.1 4.17.2 | ~ | primo determinat de tempore secundum se | Time in itself | B
3.1.1.2.2.2.2.2.1.1.1 | 4.17.1 4.17.2 | ~ | primo manifestat quid sit tempus | What time is | B
3.1.1.2.2.2.2.2.1.1.1.1 | 4.17.1 4.17.2 | ~ | primo ponit definitionem temporis | The definition of time
3.1.1.2.2.2.2.2.1.1.1.1.1 | 4.17.1 4.17.2 | ~ | Prima pars dividitur in tres, secundum tres particulas definitionis temporis quas investigat | Time as something of motion
3.1.1.2.2.2.2.2.1.1.1.1.2 | 4.17.1 4.17.5 | quoniam autem quod movetur | secunda pars incipit ibi | Time as following before and after in motion
3.1.1.2.2.2.2.2.1.1.1.1.2.1 | 4.17.5 4.17.6 | ~ | primo ostendit quomodo in motu inveniatur prius et posterius | Before and after in motion
3.1.1.2.2.2.2.2.1.1.1.1.2.1.1 | 4.17.5 4.17.6 | ~ | primo ostendit quod continuitas est in tempore ex motu et magnitudine | Continuity in time from motion and magnitude
3.1.1.2.2.2.2.2.1.1.1.1.2.1.2 | 4.17.5 4.17.7 | prius autem et posterius | secundo quod etiam prius et posterius | Before and after in time from motion and magnitude
3.1.1.2.2.2.2.2.1.1.1.1.2.2 | 4.17.5 4.17.8 | est autem prius et posterius | secundo quomodo prius et posterius se habeant ad motum | How before and after are related to motion
3.1.1.2.2.2.2.2.1.1.1.1.2.3 | 4.17.5 4.17.9 | at vero et tempus | tertio quod tempus sequitur motum secundum prius et posterius | Time as following motion by before and after
3.1.1.2.2.2.2.2.1.1.1.1.3 | 4.17.1 4.17.10 | determinamus autem | tertia ibi | Time as the number of motion
3.1.1.2.2.2.2.2.1.1.1.2 | 4.17.1 4.17.11 | signum est autem | secundo manifestat eam | The definition of time made plain
3.1.1.2.2.2.2.2.1.1.1.2.1 | 4.17.11 | ~ | Primo quidem quodam signo | The definition made plain by a sign
3.1.1.2.2.2.2.2.1.1.1.2.2 | 4.17.11 | quoniam autem numerus | Secundo ibi: quoniam autem numerus | The definition made plain by the distinction of number
3.1.1.2.2.2.2.2.1.1.2 | 4.17.1 4.18.1 | et sicut motus semper | secundo quid sit nunc temporis | The now of time | B
3.1.1.2.2.2.2.2.1.1.2.1 | 4.18.1 4.18.2 | ~ | Et primo ostendit utrum sit idem nunc in toto tempore, vel aliud et aliud | Whether the now is the same in all time
3.1.1.2.2.2.2.2.1.1.2.1.1 | 4.18.1 4.18.2 | ~ | primo ponit quod nunc quodammodo est idem, et quodammodo non est idem | The now as in a way the same and in a way not
3.1.1.2.2.2.2.2.1.1.2.1.2 | 4.18.1 4.18.3 | ipsum autem nunc | secundo exponit quod dixerat | Exposition: how the now is the same and not the same
3.1.1.2.2.2.2.2.1.1.2.1.3 | 4.18.1 4.18.4 | sequitur enim sicut dictum est | tertio probat | Proof: how the now is the same and not the same
3.1.1.2.2.2.2.2.1.1.2.1.3.1 | 4.18.4 | ~ | Et primo probat quod nunc est idem subiecto, sed alterum et alterum ratione | The now as the same in subject, other in definition
3.1.1.2.2.2.2.2.1.1.2.1.3.2 | 4.18.4 4.18.6 | et notum autem maxime | secundo quod ipsum nunc mensuret tempus | The now as measuring time
3.1.1.2.2.2.2.2.1.1.2.2 | 4.18.1 4.18.7 | manifestum est autem | secundo ex hoc ulterius assignat rationem eorum quae dicuntur de nunc | Reasons for what is said of the now
3.1.1.2.2.2.2.2.1.1.2.2.1 | 4.18.7 4.18.8 | ~ | et primo eius quod dicitur, quod nihil est temporis nisi nunc | No time without the now
3.1.1.2.2.2.2.2.1.1.2.2.2 | 4.18.7 4.18.9 | et continuum iam | secundo eius quod dicitur, quod nunc dividit et continuat temporis partes | The now as dividing and continuing time
3.1.1.2.2.2.2.2.1.1.2.2.2.1 | 4.18.9 | ~ | Et primo ex parte motus et mobilis | Reason from motion and the mobile
3.1.1.2.2.2.2.2.1.1.2.2.2.2 | 4.18.9 4.18.10 | sequitur autem et hoc | secundo ex parte lineae et puncti | Reason from the line and the point
3.1.1.2.2.2.2.2.1.1.2.2.3 | 4.18.7 4.18.11 | et adhuc manifestum | tertio eius quod dicitur, quod nunc non sit pars temporis | The now as not a part of time
3.1.1.2.2.2.2.2.1.1.3 | 4.17.1 4.19.1 | quod quidem igitur tempus | tertio ex definitione motus assignata, assignat rationes eorum quae dicuntur de tempore | Reasons for what is said of time | B
3.1.1.2.2.2.2.2.1.1.3.1 | 4.19.1 4.19.2 | ~ | primo ostendit quomodo in tempore invenitur minimum, et quomodo non | How there is a least in time, and how not
3.1.1.2.2.2.2.2.1.1.3.2 | 4.19.1 4.19.3 | manifestum est autem propter quid | secundo quare tempus dicitur multum et paucum, breve et longum | Time as much and little, long and short, not fast and slow
3.1.1.2.2.2.2.2.1.1.3.3 | 4.19.1 4.19.4 | et idem autem ubique | tertio quomodo tempus sit idem, et quomodo non | How time is the same and how not
3.1.1.2.2.2.2.2.1.1.3.3.1 | 4.19.4 | ~ | Et primo quomodo sit idem vel non idem simpliciter | Time as the same or not the same _simpliciter_
3.1.1.2.2.2.2.2.1.1.3.3.2 | 4.19.4 4.19.5 | amplius sicut contingit | secundo quomodo sit idem secundum quid | Time as the same in some respect: repeated in species
3.1.1.2.2.2.2.2.1.1.3.4 | 4.19.1 4.19.6 | non solum autem motum | quarto quomodo tempus cognoscitur motu et e converso | Time known by motion, and motion by time
3.1.1.2.2.2.2.2.1.1.3.4.1 | 4.19.6 | ~ | et hoc primo ex ratione numeri et numerati | From number and the numbered
3.1.1.2.2.2.2.2.1.1.3.4.2 | 4.19.6 4.19.7 | et hoc rationabiliter | secundo ex similitudine magnitudinis et motus | From the likeness of magnitude and motion
3.1.1.2.2.2.2.2.1.2 | 4.17.1 4.20.1 | quoniam autem est tempus | secundo per comparationem ad ea quae tempore mensurantur | Time compared with what it measures | B
3.1.1.2.2.2.2.2.1.2.1 | 4.20.1 4.20.2 | ~ | primo comparat tempus ad ea quae sunt in tempore | Time compared with what is in time | B
3.1.1.2.2.2.2.2.1.2.1.1 | 4.20.1 4.20.2 | ~ | primo comparat tempus ad motum | Time compared with motion
3.1.1.2.2.2.2.2.1.2.1.2 | 4.20.1 4.20.3 | manifestum autem quod | secundo ad alia quae sunt in tempore | Time compared with other things in time
3.1.1.2.2.2.2.2.1.2.1.2.1 | 4.20.3 | ~ | Et primo ostendit quomodo aliae res sint in tempore | How other things are in time
3.1.1.2.2.2.2.2.1.2.1.2.2 | 4.20.3 4.20.4 | quoniam autem est sicut | secundo quibus rebus conveniat in tempore esse | Things to which being in time belongs
3.1.1.2.2.2.2.2.1.2.1.2.2.1 | 4.20.4 | ~ | Et primo quod non omnia entia sunt in tempore | Not all beings as in time
3.1.1.2.2.2.2.2.1.2.1.2.2.1.1 | 4.20.4 | ~ | primo ostendit quod ea quae sunt semper, non sunt in tempore | Things that always are, as not in time
3.1.1.2.2.2.2.2.1.2.1.2.2.1.1.1 | 4.20.4 | ~ | primo proponit ea ex quibus procedit ad propositum ostendendum | Premises: time as exceeding and wearing away what is in it
3.1.1.2.2.2.2.2.1.2.1.2.2.1.1.1.a1 | 4.20.4 | ~ | Quorum primum est, quod cum aliquid sit in tempore sicut numeratum in numero | First premise | A
3.1.1.2.2.2.2.2.1.2.1.2.2.1.1.1.a2 | 4.20.5 | et pati iam aliquid sub tempore | Secundum ponit ibi: et pati iam aliquid sub tempore | Second premise | A
3.1.1.2.2.2.2.2.1.2.1.2.2.1.1.2 | 4.20.4 4.20.6 | quare manifestum est | secundo concludit propositum | Conclusion: things that always are, as not in time
3.1.1.2.2.2.2.2.1.2.1.2.2.1.1.2.1 | 4.20.6 | ~ | et primo ex primo prius proposito | Conclusion from the first premise
3.1.1.2.2.2.2.2.1.2.1.2.2.1.1.2.2 | 4.20.6 | signum autem huius | Secundo ibi: signum autem huius | Conclusion from the second premise
3.1.1.2.2.2.2.2.1.2.1.2.2.1.2 | 4.20.4 4.20.7 | quoniam autem tempus | secundo quod nihilominus ea quae quiescunt, inquantum huiusmodi, sunt in tempore | Things at rest as in time
3.1.1.2.2.2.2.2.1.2.1.2.2.1.2.1 | 4.20.7 | ~ | Primo enim proponit quod intendit | Rest as measured by time per accidens
3.1.1.2.2.2.2.2.1.2.1.2.2.1.2.2 | 4.20.8 | non enim sicut | Secundo ibi: non enim sicut | Exclusion of what might seem to keep rest from time's measure
3.1.1.2.2.2.2.2.1.2.1.2.2.1.2.3 | 4.20.9 | non enim omne immobile | Tertio ibi: non enim omne immobile | Proof that what rests is in time
3.1.1.2.2.2.2.2.1.2.1.2.2.1.2.4 | 4.20.10 | mensurabit autem tempus | Quarto ibi: mensurabit autem tempus | In what respect time measures the moved and the resting
3.1.1.2.2.2.2.2.1.2.1.2.2.1.2.5 | 4.20.11 | quare quaecumque neque moventur | Quinto ibi: quare quaecumque neque moventur | Corollary: what neither moves nor rests as not in time
3.1.1.2.2.2.2.2.1.2.1.2.2.2 | 4.20.4 4.20.12 | manifestum igitur | secundo quod non omnia non entia | Not all non-beings as outside time
3.1.1.2.2.2.2.2.1.2.2 | 4.20.1 4.21.1 | ipsum autem nunc | secundo ad ea quae sunt in nunc | Time compared with what is named by the now | B
3.1.1.2.2.2.2.2.1.2.2.1 | 4.21.1 4.21.2 | ~ | primo ponit significationem ipsius nunc | The meanings of "now"
3.1.1.2.2.2.2.2.1.2.2.1.1 | 4.21.1 4.21.2 | ~ | primo ponit propriam et principalem significationem ipsius nunc | The proper and principal meaning of "now"
3.1.1.2.2.2.2.2.1.2.2.1.1.a1 | 4.21.2 | ~ | Quorum primum est, quod nunc continuat tempus praeteritum futuro | First saying | A
3.1.1.2.2.2.2.2.1.2.2.1.1.a2 | 4.21.2 | dividit autem potentia | Secundo ibi: dividit autem potentia | Second saying | A
3.1.1.2.2.2.2.2.1.2.2.1.1.a3 | 4.21.2 | est autem idem | Tertio ibi: est autem idem | Third saying | A
3.1.1.2.2.2.2.2.1.2.2.1.2 | 4.21.1 4.21.3 | aliud autem | secundo ponit secundariam significationem | The secondary meaning of "now"
3.1.1.2.2.2.2.2.1.2.2.2 | 4.21.1 4.21.4 | ipsum autem tunc | secundo quorumdam aliorum quae determinantur secundum nunc | Other terms determined by the now
3.1.1.2.2.2.2.2.1.2.2.2.1 | 4.21.4 | ~ | Et primo quid significet ipsum tunc | The meaning of "then"
3.1.1.2.2.2.2.2.1.2.2.2.1.1 | 4.21.4 | ~ | primo ponit significationem eius | "Then" as time bounded by an earlier now
3.1.1.2.2.2.2.2.1.2.2.2.1.2 | 4.21.4 4.21.5 | si vero neque tempus | secundo movet quaestionem | The question whether time will fail
3.1.1.2.2.2.2.2.1.2.2.2.2 | 4.21.7 | ipsum autem iam | ostendit quid significet hoc quod dico iam | The meaning of "presently"
3.1.1.2.2.2.2.2.1.2.2.2.3 | 4.21.8 | ipsum autem modo prope | exponit quaedam alia ad tempus pertinentia | The meanings of "lately", "once", "suddenly", and the like
3.1.1.2.2.2.2.2.1.2.3 | 4.22.1 | ~ | hic manifestat quaedam quae superius tacta sunt | Points touched on above made plain: corruption and change in time | B U=announced in neither 4.17.1 nor 4.20.1; placed as the close of the comparison of time with what is in it
3.1.1.2.2.2.2.2.1.2.3.1 | 4.22.1 4.22.2 | ~ | Et primo quomodo corruptio attribuitur tempori | Corruption as attributed to time
3.1.1.2.2.2.2.2.1.2.3.1.1 | 4.22.1 4.22.2 | ~ | primo manifestat propositum per rationem | Corruption attributed to time, by reason
3.1.1.2.2.2.2.2.1.2.3.1.2 | 4.22.1 4.22.3 | signum autem sufficiens | secundo per signum | Corruption attributed to time, by a sign
3.1.1.2.2.2.2.2.1.2.3.1.3 | 4.22.3 | quod quidem igitur tempus | Ultimo ibi: quod quidem igitur tempus | Summary of what has been said of time and the now | U="ultimo" closes this paragraph but sums up the whole treatise on time; it may belong higher
3.1.1.2.2.2.2.2.1.2.3.2 | 4.22.1 4.22.4 | his autem nobis | secundo quomodo omnis motus et mutatio sit in tempore | Every motion and change as in time
3.1.1.2.2.2.2.2.1.2.3.2.a1 | 4.22.4 | ~ | ostendit quod omnis mutatio sit in tempore, duabus rationibus | First argument | A
3.1.1.2.2.2.2.2.1.2.3.2.a2 | 4.22.5 | at vero prius in tempore est | Secundam rationem ponit | Second argument | A
3.1.1.2.2.2.2.2.2 | 4.17.1 4.23.1 | dignum autem | secundo movet quasdam dubitationes circa veritatem determinatam, et solvit eas | Doubts about time, and their solution | B
3.1.1.2.2.2.2.2.2.1 | 4.23.1 | ~ | Et primo circa existentiam temporis | Doubts on the existence of time
3.1.1.2.2.2.2.2.2.1.1 | 4.23.1 | ~ | primo movet duas dubitationes | The two doubts: time and the soul, and time everywhere
3.1.1.2.2.2.2.2.2.1.2 | 4.23.1 4.23.2 | aut quia motus | secundo solvit eas | Solution to the two doubts
3.1.1.2.2.2.2.2.2.1.2.1 | 4.23.2 | ~ | Et primo secundam, quae facilior est | Solution to the second doubt: time everywhere
3.1.1.2.2.2.2.2.2.1.2.2 | 4.23.2 4.23.3 | utrum autem cum non sit | secundo primam | Solution to the first doubt: time without the soul
3.1.1.2.2.2.2.2.2.1.2.2.1 | 4.23.3 | ~ | primo movet dubitationem | The doubt whether there would be time without the soul
3.1.1.2.2.2.2.2.2.1.2.2.2 | 4.23.3 4.23.4 | impossibile enim | secundo obiicit ad quaestionem | Objection: no time without one who numbers
3.1.1.2.2.2.2.2.2.1.2.2.3 | 4.23.3 4.23.5 | sed aut hoc | tertio solvit | Solution to the doubt whether there would be time without the soul
3.1.1.2.2.2.2.2.2.2 | 4.23.1 4.23.6 | dubitabit autem aliquis | secundo circa temporis unitatem | Doubt on the unity of time
3.1.1.2.2.2.2.2.2.2.1 | 4.23.6 | ~ | Dicit ergo primo quod dubitatio est, cum tempus sit numerus motus, cuius vel qualis motus sit numerus | The doubt: of what motion time is the number
3.1.1.2.2.2.2.2.2.2.2 | 4.23.6 | aut cuiuslibet | secundo solvit, ibi: aut cuiuslibet | Solution to the doubt on the unity of time
3.1.1.2.2.2.2.2.2.2.2.1 | 4.23.6 4.23.7 | ~ | Et primo excludit falsam solutionem | Exclusion of a false solution
3.1.1.2.2.2.2.2.2.2.2.1.1 | 4.23.6 4.23.7 | ~ | primo ponit solutionem falsam | The false solution: time as the number of any motion
3.1.1.2.2.2.2.2.2.2.2.1.2 | 4.23.6 4.23.8 | sed est nunc moveri | secundo improbat eam ducendo ad inconveniens | Refutation of the false solution by an absurdity
3.1.1.2.2.2.2.2.2.2.2.1.3 | 4.23.6 4.23.9 | aut non: omne namque | tertio ostendit illud inconveniens esse impossibile | The absurdity shown impossible: two equal times together
3.1.1.2.2.2.2.2.2.2.2.2 | 4.23.6 4.23.10 | quoniam autem est loci mutatio | secundo ponit veram | The true solution
3.1.1.2.2.2.2.2.2.2.2.2.1 | 4.23.10 | ~ | primo praemittit, quaedam quae sunt necessaria ad solutionem | Premises of the true solution
3.1.1.2.2.2.2.2.2.2.2.2.1.a1 | 4.23.10 | ~ | Quorum primum est, quod inter alios motus | First premise | A
3.1.1.2.2.2.2.2.2.2.2.2.1.a2 | 4.23.10 | ~ | Secundum est quod unumquodque numeratur uno quodam proximo | Second premise | A
3.1.1.2.2.2.2.2.2.2.2.2.1.a3 | 4.23.10 | ~ | Tertium quod praemittit est | Third premise | A
3.1.1.2.2.2.2.2.2.2.2.2.2 | 4.23.10 4.23.11 | si igitur quod primum | secundo ex praemissis solutionem concludit | Conclusion: circular motion as the measure of all motions
3.1.1.2.2.2.2.2.2.2.2.2.3 | 4.23.10 4.23.12 | unde et videtur | tertio manifestat solutionem per dicta aliorum | The true solution confirmed by what others say
3.1.1.2.2.2.2.2.2.2.2.2.3.1 | 4.23.12 | ~ | Et primo per opinionem errantium | Confirmation from the opinion of those who erred
3.1.1.2.2.2.2.2.2.2.2.2.3.2 | 4.23.12 | propter hoc autem | Secundo ex usu communiter loquentium | Confirmation from common speech
3.1.1.2.2.2.2.2.2.3 | 4.23.6 4.23.13 | dicitur autem recte | tertio manifestat quoddam quod supposuerat | How the same time is rightly spoken of
3.1.2 | 3.1.1 5.1.1 | transmutatur autem | in secunda de partibus eius, in quinto libro | The parts of motion | B
3.2 | 3.1.1 7.1.1 | omne quod movetur | in secunda de motu per comparationem ad moventia et mobilia | Motion compared with movers and mobiles | B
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
        n = {'id': TAG + nid, 'parent': TAG + '.'.join(parts[:-1]) if len(parts) > 1 else 'W',
             'en': en, 'la': la, 'said': said, 'first': first, 'ibi': None if ibi == '~' else ibi,
             'lectio': lect[first], 'broad': 'B' in flags.split('U=')[0].split()}
        n['en'] = re.sub(r'"([^"]*)"', '\u201c\\1\u201d', en).replace("'", '\u2019')
        if 'A' in flags.split('U=')[0].split():
            n['arg'] = True
        if 'U=' in flags:
            n['unsure'] = flags.split('U=', 1)[1]
        out.append(n)
    (HERE / 'Phys-1.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(len(out), 'nodes')


if __name__ == '__main__':
    build()
