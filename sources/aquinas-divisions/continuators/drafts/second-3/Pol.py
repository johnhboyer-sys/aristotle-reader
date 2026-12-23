"""Builds Pol.json and Pol.notes.json beside it. Lines: id | heading | la | said | first | ibi."""
import json
from pathlib import Path
O, N = [], []
BROAD = {'4.11', '4.13', '5.9', '5.9.1', '5.9.1.1', '6.5', '7.2', '7.11', '8.3'}


def T(block):
    for line in block.strip().splitlines():
        if not line.strip():
            continue
        i, en, la, said, first, ibi = [x.strip() for x in line.split('|')]
        parent = i.rsplit('.', 1)[0]
        n = {'id': 'S:' + i, 'parent': 'W' if i in ('4.11', '4.13', '5.9', '6.5', '7.2', '7.11', '8.3') else 'S:' + parent,
             'en': en, 'la': la, 'said': said, 'first': first, 'ibi': ibi or None,
             'lectio': first.rsplit('.', 1)[0], 'broad': i in BROAD, 'by': 'Peter of Auvergne'}
        if i.rsplit('.', 1)[1].startswith('a'):
            n['arg'] = True
        O.append(n)


T("""
4.11 | Which polity is expedient for which people | declarat quae et qualis, quibus et qualibus expediat | 4.11.1 | 4.11.1 |
4.11.1 | The matter to be treated: which polity is expedient for whom | In prima praemittit intentum suum | 4.11.1 | 4.11.1 |
4.11.2 | Democracy, oligarchy, and polity as suited to different peoples | In secunda prosequitur, ibi, sumendum | 4.11.1 | 4.11.2 | sumendum
4.11.2.1 | Universal premises on the parts of the city | Primo praemittit quaedam universalia quae valent ad sequentia | 4.11.2 | 4.11.2 |
4.11.2.1.a1 | First universal premise | accipiendum est primo, quod universaliter verum est in omnibus rebuspublicis | 4.11.2 | 4.11.2 |
4.11.2.1.a2 | Second universal premise | Secundum est, quod proponit, quod omnis civitas componitur ex quali et quanto | 4.11.2 | 4.11.2 |
4.11.2.2 | The peoples to whom each polity is suited | In secunda ostendit, quod propositum fuit | 4.11.2 | 4.11.3 | quidem igitur
4.11.2.2.1 | The peoples to whom democracy is suited | Et primo quibus et qualibus popularis status | 4.11.3 | 4.11.3 |
4.11.2.2.2 | The peoples to whom oligarchy is suited | Secundo quibus et qualibus paucorum potentia | 4.11.3 | 4.11.4 | ubi autem multitudo
4.11.2.2.3 | The peoples to whom polity is suited | Tertio quibus et qualibus respublica | 4.11.3 | 4.11.5 | oportet autem semper
4.11.2.2.3.1 | The people suited to polity, against those who favor the rich | In prima facit quod dictum est | 4.11.5 | 4.11.5 |
4.11.2.2.3.1.1 | Polity as suited to a people with many middle citizens | In prima ostendit quibus competit respublica | 4.11.5 | 4.11.5 |
4.11.2.2.3.1.1.1 | The need to take the middle citizens into the polity | In prima dicit, quod legislator, si bene debeat ordinare rempublicam, debet assumere ad rempublicam medios | 4.11.5 | 4.11.5 |
4.11.2.2.3.1.1.2 | Solution to an objection: that rich and poor would not consent to middle rulers | removet obiectionem quae posset fieri | 4.11.5 | 4.11.6 | nihil enim timendum
4.11.2.2.3.1.2 | Refutation of the error of giving more to the rich than is right | Secundo removet errorem quorumdam | 4.11.5 | 4.11.7 | pereant autem
4.11.2.2.3.2 | How polity is mixed from democracy and oligarchy | In secunda regreditur ad declarandum qualiter miscetur ex populari statu et paucorum | 4.11.5 | 4.11.8 | adhuc autem
4.11.2.2.3.2.1 | What polity is chiefly made from | In prima ostendit ex quibus est maxime | 4.11.8 | 4.11.8 |
4.11.2.2.3.2.1.1 | The mixing of polity from the laws of oligarchy and of democracy | Primo ostendit qualiter misceatur | 4.11.8 | 4.11.8 |
4.11.2.2.3.2.1.1.1 | The laws of oligarchy and of democracy | primo tangit leges popularis et paucorum | 4.11.8 | 4.11.8 |
4.11.2.2.3.2.1.1.1.1 | The laws of oligarchy, which exclude the multitude by deceit | In prima tangit leges paucorum status | 4.11.8 | 4.11.8 |
4.11.2.2.3.2.1.1.1.1.1 | The five matters of oligarchic laws: assembly, magistracy, judgment, arms, exercise | primo tangit ea de quibus feruntur leges | 4.11.8 | 4.11.8 |
4.11.2.2.3.2.1.1.1.1.2 | The oligarchic laws on each matter | Secundo tangit leges ipsas | 4.11.8 | 4.11.9 | circa congregationem
4.11.2.2.3.2.1.1.1.1.2.1 | The oligarchic law on the assembly | primo tangit legem circa concionem | 4.11.9 | 4.11.9 |
4.11.2.2.3.2.1.1.1.1.2.2 | The oligarchic law on magistracy | Secundo circa magistratum | 4.11.9 | 4.11.10 | circa principatus
4.11.2.2.3.2.1.1.1.1.2.3 | The oligarchic law on judgment | Tertio circa iudicium | 4.11.9 | 4.11.11 | circa praetoria
4.11.2.2.3.2.1.1.1.1.2.4 | The oligarchic law on arms and exercises | Quarto circa arma et exercitia | 4.11.9 | 4.11.12 | eodem modo
4.11.2.2.3.2.1.1.1.2 | The laws of democracy, which counter those of oligarchy | Secundo popularis, ibi, in democratiis autem | 4.11.8 | 4.11.13 | in democratiis autem
4.11.2.2.3.2.1.1.2 | Conclusion: polity as mixed by taking a part of each law | secundo infert ex dictis quomodo miscetur ex illis | 4.11.8 | 4.11.14 | quare manifestum
4.11.2.2.3.2.1.2 | Those who have arms as the citizens of polity | Secundo ostendit ex quibus est, quia ex habentibus arma | 4.11.8 | 4.11.15 | oportet autem
4.11.2.2.3.2.1.2.1 | Those who now use arms as the citizens of polity | Et primo ostendit quod est ex utentibus armis maxime | 4.11.15 | 4.11.15 |
4.11.2.2.3.2.1.2.1.1 | Proof that polity is from those who use arms | In prima dicit quod respublica debet esse ex habentibus arma et utentibus iam in actu ipsis | 4.11.15 | 4.11.15 |
4.11.2.2.3.2.1.2.1.2 | Why those who share in polity must be more than those who do not | Secundo assignat causam cuiusdam dicti | 4.11.15 | 4.11.16 | volunt enim pauperes
4.11.2.2.3.2.1.2.2 | Those who have used arms as citizens of polity | Secundo quod est ex illis qui usi fuerunt armis | 4.11.15 | 4.11.17 | est enim politia
4.11.2.2.3.2.1.3 | Why polity was called both democracy and oligarchy | In tertia assignat rationem propter quam antiqui vocaverunt rempublicam popularem statum | 4.11.8 | 4.11.18 | crescentibus autem
4.11.2.2.3.2.1.3.1 | Why polity was called democracy | primo quare dixerunt eandem popularem statum | 4.11.18 | 4.11.18 |
4.11.2.2.3.2.1.3.2 | Why polity was called oligarchy | Secundo quare paucorum | 4.11.18 | 4.11.19 | fuerat enim
4.11.2.2.3.2.2 | Recapitulation of the teaching on the number, difference, and suitability of polities | In secunda recapitulat | 4.11.8 | 4.11.20 | praeter quam quidem

4.13 | The offices of the city | Secundo de principatu, ibi, de consiliante | 4.12.2 | 4.13.1 | de consiliante
4.13.1 | The matter to be treated: the differences, duration, and institution of offices | In prima praemittit intentum suum | 4.13.1 | 4.13.1 |
4.13.2 | What offices there are, and how they are instituted | In secunda prosequitur, ibi, est autem neque facile | 4.13.1 | 4.13.2 | est autem neque facile
4.13.2.1 | The division of offices and the manner of their institution | In prima determinat de divisione principatuum, et de modo institutionis ipsorum | 4.13.2 | 4.13.2 |
4.13.2.1.1 | The distinction of offices | In prima determinat distinctionem principatuum in ordine ad respublicas | 4.13.2 | 4.13.2 |
4.13.2.1.1.1 | The distinction of offices in general | In prima determinat distinctionem principatus in generali | 4.13.2 | 4.13.2 |
4.13.2.1.1.1.1 | Offices less principally so called | Primo tangit modos principatus minus principales | 4.13.2 | 4.13.2 |
4.13.2.1.1.1.2 | Offices principally so called: those that deliberate, judge, and command | Secundo tangit modos principaliter dictos | 4.13.2 | 4.13.3 | maxime autem
4.13.2.1.1.2 | The distinction of offices in relation to polities | Secundo tangit distinctionem principatus in ordine ad respublicas | 4.13.2 | 4.13.4 | sed haec differunt
4.13.2.1.1.2.1 | Which questions about offices make difficulty, and which do not | Et primo tangit quae circa principatus faciunt difficultatem, et quae non | 4.13.4 | 4.13.4 |
4.13.2.1.1.2.2 | The difficult questions: how offices are to be divided and united | Secundo prosequitur de illis quae faciunt difficultatem | 4.13.4 | 4.13.5 | in magnis
4.13.2.1.1.2.2.1 | Offices as divided or united according to the size of the city | In prima ostendit, in quibus civitatibus expedit unum principatum in plures dividi, et in quibus non | 4.13.5 | 4.13.5 |
4.13.2.1.1.2.2.1.1 | Large cities, where one man should not hold several offices | In prima ostendit, quod in magnis civitatibus non expedit unum principatum in plures dividi | 4.13.5 | 4.13.5 |
4.13.2.1.1.2.2.1.1.a1 | First reason | Prima est, quia in magnis civitatibus multi sunt cives digni principari | 4.13.5 | 4.13.5 |
4.13.2.1.1.2.2.1.1.a2 | Second reason | Alia ratio est, quia unum opus melius perficitur ab uno | 4.13.5 | 4.13.5 |
4.13.2.1.1.2.2.1.2 | Small cities, where one man should hold several offices | In secunda, quod in parvis non expedit | 4.13.5 | 4.13.6 | in parvis autem
4.13.2.1.1.2.2.1.2.1 | Fewness of citizens as the reason why one man holds several offices | In prima facit quod dictum est | 4.13.6 | 4.13.6 |
4.13.2.1.1.2.2.1.2.2 | Solution to an objection against one man's holding several offices | In secunda respondet obiectioni quae posset fieri | 4.13.6 | 4.13.7 | indigent autem aliquando
4.13.2.1.1.2.2.1.2.3 | How to know which offices may be joined in one | In tertia ostendit ex quo potest dignosci quos principatus congruat coniungere in unum, et quos non | 4.13.6 | 4.13.8 | si igitur habemus
4.13.2.1.1.2.2.2 | Offices as divided or united according to place, persons, and polity | Secundo movet circa hoc dubitationes | 4.13.5 | 4.13.9 | contingit autem
4.13.2.1.1.2.2.2.1 | Questions whether offices differ by place, by persons, and by polity | Et primo movet dubitationes circa hoc | 4.13.9 | 4.13.9 |
4.13.2.1.1.2.2.2.1.a1 | First question | Modo est dubitatio, utrum curans honestatem in foro sit praefectus fori | 4.13.9 | 4.13.9 |
4.13.2.1.1.2.2.2.1.a2 | Second question | Secunda quaestio est, utrum principatus debeant distingui secundum rem, vel secundum hominem | 4.13.9 | 4.13.9 |
4.13.2.1.1.2.2.2.1.a3 | Third question | Tertia quaestio est, utrum principatus distinguantur secundum distinctionem rerumpublicarum | 4.13.9 | 4.13.9 |
4.13.2.1.1.2.2.2.2 | Solution to the questions on the difference of offices, with additions | Secundo solvit eas | 4.13.9 | 4.13.10 | aut existunt quidem
4.13.2.1.1.2.2.2.2.1 | Offices as differing by polity, thing, persons, and place | Et primo solvit eas | 4.13.10 | 4.13.10 |
4.13.2.1.1.2.2.2.2.2 | Additions on particular offices | Secundo addit ad solutionem quiddam | 4.13.10 | 4.13.11 | non solum
4.13.2.1.1.2.2.2.2.2.1 | Offices proper to certain polities | Et primo adiungit, quod sunt quidam principatus singulares quibusdam rebuspublicis | 4.13.11 | 4.13.11 |
4.13.2.1.1.2.2.2.2.2.1.1 | The preconsuls as proper to oligarchy, the council to democracy | In prima facit quod dictum est | 4.13.11 | 4.13.11 |
4.13.2.1.1.2.2.2.2.2.1.2 | The kind of democracy in which the council is dissolved | In secunda ostendit quod consilium in populari statu quoddam est | 4.13.11 | 4.13.12 | dissolvitur autem
4.13.2.1.1.2.2.2.2.2.2 | The office over boys and women as proper to aristocracy | Secundo adiungit de principatu puerorum | 4.13.11 | 4.13.13 | puerorum

5.9 | The causes that corrupt and preserve monarchies | In secunda prosequitur de causis corruptionis et salvationis ipsarum | 5.8.2 | 5.9.1 | sicut igitur
5.9.1 | The causes that corrupt monarchies | Et primo de corrumpentibus | 5.9.1 | 5.9.1 |
5.9.1.1 | The causes that corrupt monarchies, in general | In prima determinat de principiis corrumpentibus ipsas in universali | 5.9.1 | 5.9.1 |
5.9.1.1.1 | The three principles that corrupt monarchies: insult, fear, and contempt | In prima proponit principia corruptionis in universali | 5.9.1 | 5.9.1 |
5.9.1.1.2 | The principles of insurrection against monarchs, more particularly | Secundo prosequitur in speciali magis | 5.9.1 | 5.9.2 | insurrectionum autem
5.9.1.1.2.1 | The principles that corrupt monarchies per se | Et primo prosequitur de illis quae sunt principia corruptionis per se | 5.9.2 | 5.9.2 |
5.9.1.1.2.1.1 | The causes of insurrection: injury, fear, and contempt | In prima determinat causas insurrectionis | 5.9.2 | 5.9.2 |
5.9.1.1.2.1.1.1 | Insurrection from injury | In prima declarat qualiter aliquando fiunt insurrectiones contra monarchas propter iniustitiam | 5.9.2 | 5.9.2 |
5.9.1.1.2.1.1.1.1 | Insurrection from the injury that is insult | Primo enim declarat quod aliquando fit insurrectio contra monarchiam propter iniuriam quae est contumelia | 5.9.2 | 5.9.2 |
5.9.1.1.2.1.1.1.1.1 | Why the insulted rise against the monarch's person, not his rule | In prima proponens distinctionem insurrectionis, assignat rationem, quare contumelia affecti insurgunt in corpus | 5.9.2 | 5.9.2 |
5.9.1.1.2.1.1.1.1.2 | Examples of insurrection from insult | In secunda declarat per exempla | 5.9.2 | 5.9.3 | velut Pisistratidarum
5.9.1.1.2.1.1.1.1.2.1 | Insurrection from insult to a person near to one | Et primo de contumelia in personam coniunctam qualiter sit causa insurrectionis in corpus monarchae | 5.9.3 | 5.9.3 |
5.9.1.1.2.1.1.1.1.2.1.a1 | First example | In prima dicit: ita dictum est, quod fit insurrectio contra personam coniunctam monarchiae | 5.9.3 | 5.9.3 |
5.9.1.1.2.1.1.1.1.2.1.a2 | Second example | Secunda ibi, insidiati autem sunt Periandro | 5.9.3 | 5.9.4 | insidiati autem sunt Periandro
5.9.1.1.2.1.1.1.1.2.1.a3 | Third example | Tertia ibi, quae autem Philippi | 5.9.3 | 5.9.5 | quae autem Philippi
5.9.1.1.2.1.1.1.1.2.1.a4 | Fourth example | Quarta ibi, et quae Amyntae | 5.9.3 | 5.9.6 | et quae Amyntae
5.9.1.1.2.1.1.1.1.2.1.a5 | Fifth example | Quinta ibi, et quae eunuchi | 5.9.3 | 5.9.7 | et quae eunuchi
5.9.1.1.2.1.1.1.1.2.2 | Insurrection from insult to one's own person | Secundo de contumelia in personam propriam | 5.9.3 | 5.9.8 | multae autem
5.9.1.1.2.1.1.1.1.2.2.1 | Insult to one's own person as the cause of many insurrections | Et primo proponit | 5.9.8 | 5.9.8 |
5.9.1.1.2.1.1.1.1.2.2.2 | Proof by examples that insult to one's own person causes insurrection | Secundo probat per exempla | 5.9.8 | 5.9.9 | velut et quae Crataei
5.9.1.1.2.1.1.1.1.2.2.2.a1 | First example | sicut fuit facta insurrectio Crataei contra Archelaum | 5.9.9 | 5.9.9 |
5.9.1.1.2.1.1.1.1.2.2.2.a2 | Second example | Secunda ibi, cum insurrexit autem | 5.9.8 | 5.9.10 | cum insurrexit autem
5.9.1.1.2.1.1.1.1.2.2.2.a3 | Third example | Tertia ibi, Pharon autem | 5.9.8 | 5.9.11 | Pharon autem
5.9.1.1.2.1.1.1.1.2.2.2.a4 | Fourth example | Quarta ibi, adamas autem | 5.9.8 | 5.9.12 | adamas autem
5.9.1.1.2.1.1.1.2 | Insurrection from bodily affliction | Secundo quod propter afflictionem corporis | 5.9.2 | 5.9.13 | multi autem propter
5.9.1.1.2.1.1.1.2.1 | Blows and wounds as the cause of many insurrections | In prima proponit | 5.9.13 | 5.9.13 |
5.9.1.1.2.1.1.1.2.2 | Examples of insurrection from bodily affliction | In secunda manifestat cum dicit, ut Megacles | 5.9.13 | 5.9.14 | ut Megacles
5.9.1.1.2.1.1.1.2.2.a1 | First example | Sicut enim in Mytilene insula Megacles insurrexit | 5.9.14 | 5.9.14 |
5.9.1.1.2.1.1.1.2.2.a2 | Second example | Secunda ibi, et posterius | 5.9.14 | 5.9.15 | et posterius
5.9.1.1.2.1.1.1.2.2.a3 | Third example | Tertia ibi, et insurrectionis Archelai | 5.9.14 | 5.9.16 | et insurrectionis Archelai
5.9.1.1.2.1.1.2 | Insurrection from fear | Secundo qualiter propter timorem | 5.9.2 | 5.9.17 | similiter autem
5.9.1.1.2.1.1.3 | Insurrection from contempt | Tertio qualiter propter contemptum | 5.9.2 | 5.9.18 | hoc autem propter
5.9.1.1.2.1.1.3.1 | Insurrection from contempt in general | Et primo facit hoc in universali | 5.9.18 | 5.9.18 |
5.9.1.1.2.1.1.3.2 | Insurrection of friends from contempt | Secundo ostendit quod amici etiam quandoque propter contemptum insurgunt | 5.9.18 | 5.9.19 | amicorum autem quidam
5.9.1.1.2.1.2 | Those who most rise in insurrection from these causes | In secunda ostendit qui maxime insurgunt propter tales causas | 5.9.2 | 5.9.20 | maxime autem

6.5 | From what and how the inferior kinds of democracy are to be instituted | In secunda cum dicit, quomodo ergo et cetera, ex quibus et quomodo aliae | 6.4.1 | 6.5.1 | quomodo ergo
6.5.1 | The institution of the inferior kinds of democracy in general | Primo enim breviter tangit ex quibus et quomodo instituantur praedictae species | 6.5.1 | 6.5.1 |
6.5.2 | The last and most disordered kind of democracy | In secunda cum dicit, ultimam autem et cetera insistit circa ultimam et inordinatissimam | 6.5.1 | 6.5.2 | ultimam autem
6.5.2.1 | The last democracy as not lasting of itself | Et primo tangit quod non est bene mansiva de se | 6.5.2 | 6.5.2 |
6.5.2.2 | The means of strengthening the last democracy | declarat ex quibus maxime contingit eam firmare | 6.5.2 | 6.5.3 | ad firmandum autem
6.5.2.2.1 | Strengthening the last democracy by intensifying it | primo docet per quae contingit eam firmare intendendo ipsam | 6.5.3 | 6.5.3 |
6.5.2.2.1.a1 | First precept | In prima dicit, quod principes in hac republica populari ad faciendum eam firmiorem | 6.5.3 | 6.5.3 |
6.5.2.2.1.a1.1 | The adding of foreigners and illegitimate citizens to the multitude | Circa primum ponit primo documentum illud | 6.5.3 | 6.5.3 |
6.5.2.2.1.a1.2 | The limit to the adding of foreigners | Secundo cum dicit, consueverunt quidem igitur et cetera docet ipsum moderari | 6.5.3 | 6.5.4 | consueverunt quidem igitur
6.5.2.2.1.a1.2.a1 | First reason | Primo, quia si numerus advenarum excedat multum, accidit rempublicam magis inordinatam esse | 6.5.4 | 6.5.4 |
6.5.2.2.1.a1.2.a2 | Second reason | Secundo, quia cum multi extranei adiunguntur, turbantur nobiles | 6.5.4 | 6.5.4 |
6.5.2.2.1.a2 | Second precept | Et secundum ponit cum dicit, adhuc autem et talia | 6.5.3 | 6.5.5 | adhuc autem et talia
6.5.2.2.1.a2.a1 | First statute | Unum quidem eorum est, quod aliquae tribus de novo faciendae sunt in civitate | 6.5.5 | 6.5.5 |
6.5.2.2.1.a2.a2 | Second statute | Secundum vero, quod fraternitates et societates | 6.5.5 | 6.5.5 |
6.5.2.2.1.a3 | Third precept | Tertium cum dicit, adhuc autem tyrannica | 6.5.3 | 6.5.6 | adhuc autem tyrannica
6.5.2.2.1.a4 | Fourth precept | Quartum cum dicit, et vivere ut quis vult | 6.5.3 | 6.5.7 | et vivere ut quis vult
6.5.2.2.2 | Strengthening the last democracy by relaxing it | per quae contingit eam firmari remittendo | 6.5.3 | 6.5.8 | est autem opus
6.5.2.2.2.1 | The superiority of strengthening by relaxing over strengthening by intensifying | primo tangit praeeminentiam huius viae ad praecedentem | 6.5.8 | 6.5.8 |
6.5.2.2.2.2 | Precepts for relaxing the last democracy | Secundo cum dicit, qui autem demagogi ponit documenta | 6.5.8 | 6.5.9 | qui autem demagogi
6.5.2.2.2.2.1 | The precept on the goods of the condemned | primo ponit documentum sumptum ex distributione communium acceptorum ex condemnatione | 6.5.9 | 6.5.9 |
6.5.2.2.2.2.2 | The precept on public punishments | ponit documentum aliud sumptum ex his quae sunt attendenda circa publicas vindictas | 6.5.9 | 6.5.10 | adhuc autem eas
6.5.2.2.2.2.3 | The precepts on assemblies and courts | ponit alia, quae accipiuntur ex his, quae circa congregationes et iudicia sunt servanda | 6.5.9 | 6.5.11 | quoniam autem ultimae
6.5.2.2.2.2.3.1 | The conduct of assemblies and courts according to the common revenues | primo facit quod dictum est | 6.5.11 | 6.5.11 |
6.5.2.2.2.2.3.1.1 | Where there are no revenues: few assemblies and short courts | declarat primo qualiter se habendum est quantum ad congregationem et iudicia, ubi non existunt redditus | 6.5.11 | 6.5.11 |
6.5.2.2.2.2.3.1.1.a1 | First reason | si enim fiunt paucae congregationes, pauciora expendentur in ipsis | 6.5.11 | 6.5.11 |
6.5.2.2.2.2.3.1.1.a2 | Second reason | Secundo quia multo melius si conveniant multi et insignes et pauperes | 6.5.11 | 6.5.11 |
6.5.2.2.2.2.3.1.2 | Where there are revenues: the use of them for the poor | Qualiter se habendum est ubi existunt | 6.5.11 | 6.5.12 | ubi autem sunt redditus, non facere
6.5.2.2.2.2.3.1.2.1 | What is to be avoided: giving out the revenues bit by bit | Et primo quid cavendum est | 6.5.12 | 6.5.12 |
6.5.2.2.2.2.3.1.2.2 | What is to be observed: care that the poor have plenty | Secundo cum dicit, sed oportet eum, quid sit observandum | 6.5.12 | 6.5.13 | sed oportet eum
6.5.2.2.2.2.3.1.2.2.1 | The need to keep the multitude from want | Et primo facit hoc | 6.5.13 | 6.5.13 |
6.5.2.2.2.2.3.1.2.2.2 | The ways of making the poor rich | Secundo tangit vias per quas contingit devenire ad illud | 6.5.13 | 6.5.14 | artificiandum igitur
6.5.2.2.2.2.3.1.2.2.2.a1 | First way | In prima dicit, quod expediens est ad vitandum indigentiam in statu populari, congregare | 6.5.14 | 6.5.14 |
6.5.2.2.2.2.3.1.2.2.2.a2 | Second way | incipit secunda pars, ibi, maxime autem | 6.5.14 | 6.5.15 | maxime autem
6.5.2.2.2.2.3.1.2.2.2.a3 | Third way | Tertia ibi, et si non omnibus | 6.5.14 | 6.5.16 | et si non omnibus
6.5.2.2.2.2.3.2 | Examples of care for the poor: the Carthaginians and the Tarentines | inducit exempla ad manifestationem quorumdam dictorum | 6.5.11 | 6.5.17 | tali autem quodam modo
6.5.2.2.2.2.3.2.a1 | First example | Et primo per exemplum Carthaginensium | 6.5.17 | 6.5.17 |
6.5.2.2.2.2.3.2.a2 | Second example | Secundo cum dicit, bene autem habet et cetera. Per exemplum Tarentinorum | 6.5.17 | 6.5.18 | bene autem habet

7.2 | Whether the best life is the same for one man and for the whole city | Secundo cum dicit, unum autem et cetera; utrum eadem unius et totius civitatis | 7.1.3 | 7.2.1 | unum autem
7.2.1 | The happiness of one man and of the city as the same | Et primo facit hoc | 7.2.1 | 7.2.1 |
7.2.1.1 | The matter to be treated: whether one man's happiness is the city's | Et circa primum praemittit intentionem suam | 7.2.1 | 7.2.1 |
7.2.1.2 | Proof from common opinion that one man's happiness is the city's | Secundo cum dicit, manifestum autem et cetera, prosequitur | 7.2.1 | 7.2.2 | manifestum autem
7.2.2 | Two doubts on the best life and the best polity | Secundo cum dicit, sed haec iam duo et cetera movet quasdam dubitationes | 7.2.1 | 7.2.3 | sed haec iam duo
7.2.2.1 | The two doubts and the manner of considering them | Et primo movet eas | 7.2.3 | 7.2.3 |
7.2.2.1.1 | Doubts which life is more eligible and which polity is best | Et circa primum primo facit quod dictum est | 7.2.3 | 7.2.3 |
7.2.2.1.1.a1 | First doubt | Quarum una est: cum sint duae vitae hominis magis principales | 7.2.3 | 7.2.3 |
7.2.2.1.1.a2 | Second doubt | Secunda dubitatio est, quae sit optima respublica simpliciter | 7.2.3 | 7.2.3 |
7.2.2.1.2 | The manner of considering the doubts: in relation to the whole city | Secundo cum dicit, quoniam autem et politici et cetera manifestat modum considerandi de eis | 7.2.3 | 7.2.4 | quoniam autem et politici
7.2.2.2 | Inquiry into the two doubts | Secundo cum dicit, quod igitur necessarium sit et cetera prosequitur eas | 7.2.3 | 7.2.5 | quod igitur necessarium sit
7.2.2.2.1 | A supposition: the best polity is that in which men live happily | Et primo praemittit quamdam suppositionem | 7.2.5 | 7.2.5 |
7.2.2.2.2 | The two doubts, by argument and by solution | Deinde cum dicit dubitatur autem prosequitur | 7.2.6 | 7.2.6 | dubitatur autem
7.2.2.2.2.1 | Arguments on the two doubts | Et primo prosequitur eas ratiocinando | 7.2.6 | 7.2.6 |
7.2.2.2.2.1.1 | Arguments on the first doubt: the contemplative or the civil life | primo arguit ad primam | 7.2.6 | 7.2.6 |
7.2.2.2.2.1.1.1 | The doubt between the two lives, and the need to know the better | Primo enim adhuc resumit dubitationem | 7.2.6 | 7.2.6 |
7.2.2.2.2.1.1.2 | Arguments for each of the two lives | Secundo cum dicit, putant autem ii quidem et cetera arguit ad ipsam | 7.2.6 | 7.2.7 | putant autem ii quidem
7.2.2.2.2.1.1.2.1 | Arguments that the contemplative life is better | Et primo quod absoluta sit melior | 7.2.7 | 7.2.7 |
7.2.2.2.2.1.1.2.1.a1 | First argument | dicens, quod quidam opinantur quod principari dominative | 7.2.7 | 7.2.7 |
7.2.2.2.2.1.1.2.1.a2 | Second argument | Secundo hoc idem arguit | 7.2.7 | 7.2.7 |
7.2.2.2.2.1.1.2.2 | Argument that the civil life is better | Secundo cum dicit, iis autem ex contrario et cetera quod civilis | 7.2.7 | 7.2.8 | iis autem ex contrario
7.2.2.2.2.1.2 | Arguments on the second doubt: whether the despotic polity is best | Secundo cum dicit, ii quidem igitur et cetera arguit ad secundam | 7.2.6 | 7.2.9 | ii quidem igitur
7.2.2.2.2.1.2.1 | Arguments that the despotic polity is best | Et primo arguit quod talis dispositio reipublicae sit optima | 7.2.9 | 7.2.9 |
7.2.2.2.2.1.2.1.a1 | First argument | Primo enim adducit rationem sumptam ex termino legis et reipublicae | 7.2.9 | 7.2.9 |
7.2.2.2.2.1.2.1.a2 | Second argument | Secundo cum dicit, adhuc autem in gentibus et cetera. Ex honoratione dominantium | 7.2.9 | 7.2.10 | adhuc autem in gentibus
7.2.2.2.2.1.2.1.a3 | Third argument | ponit rationem sumptam ex provocatione quae per leges est | 7.2.9 | 7.2.11 | in aliquibus enim et leges
7.2.2.2.2.1.2.2 | Arguments that the despotic polity is not best | Secundo cum dicit, quamvis videbitur utique et cetera arguit in oppositum | 7.2.9 | 7.2.12 | quamvis videbitur utique
7.2.2.2.2.1.2.2.a1 | First argument | In prima parte dicit ita. Quidam dixerunt quod modus reipublicae tyrannicus est optimus | 7.2.12 | 7.2.12 |
7.2.2.2.2.1.2.2.a2 | Second argument | quarum secundam cum dicit, inconveniens autem | 7.2.12 | 7.2.13 | inconveniens autem
7.2.2.2.2.1.2.2.a3 | Third argument | Et tertiam cum dicit, aut non erit utique | 7.2.12 | 7.2.14 | aut non erit utique
7.2.2.2.2.1.2.3 | Conclusion: war as good and eligible, but not the city's end | Tertio cum dicit, palam igitur et cetera, ex rationibus concludit veritatem | 7.2.9 | 7.2.15 | palam igitur
7.2.2.2.2.2 | Solution to the two doubts through the first | Secundo cum dicit, ad eos autem et cetera, determinando | 7.2.6 | 7.2.16 | ad eos autem
7.2.2.2.2.2.1 | The two opinions on the best life as each partly right, partly wrong | primo declarat, quod utraque illarum quantum ad aliquid recte, et quantum ad aliquid non recte dicit | 7.2.16 | 7.2.16 |
7.2.2.2.2.2.1.1 | What is right and what is wrong in the two opinions | Circa primum primo facit quod dictum est | 7.2.16 | 7.2.16 |
7.2.2.2.2.2.1.1.1 | The opinions that the contemplative life is best, and that the civil is | Et circa primum primo proponit | 7.2.16 | 7.2.16 |
7.2.2.2.2.2.1.1.2 | What the defenders of the contemplative life say rightly and wrongly | Secundo cum dicit, utrique eorum et cetera manifestat | 7.2.16 | 7.2.17 | utrique eorum
7.2.2.2.2.2.1.1.2.1 | What they say rightly: the free man's life is better than the despotic | Et primo in quo bene | 7.2.17 | 7.2.17 |
7.2.2.2.2.2.1.1.2.2 | What they say wrongly, on rule and on action | Secundo cum dicit, putare vero omnium et cetera in quo male | 7.2.17 | 7.2.18 | putare vero omnium
7.2.2.2.2.2.1.1.2.2.1 | The error that all rule is the rule of master over slave | In prima parte ipse dicit, quod ulterius in hoc, quod acceperunt omnem principatum universaliter esse dominativum | 7.2.18 | 7.2.18 |
7.2.2.2.2.2.1.1.2.2.2 | The error that the life without action is more praiseworthy | Secunda ibi, magis autem laudare | 7.2.18 | 7.2.19 | magis autem laudare
7.2.2.2.2.2.1.2 | Exclusion of the inference that to rule over all is best | Secundo cum dicit, quinimmo respondebit et cetera removet obviationem, quae posset fieri | 7.2.16 | 7.2.20 | quinimmo respondebit
7.2.2.2.2.2.1.2.1 | The inference: the ruler of all does the most and noblest actions | quam primo ponit | 7.2.20 | 7.2.20 |
7.2.2.2.2.2.1.2.2 | Reply to the inference that to rule over all is best | Secundo cum dicit, hoc isti forsan et cetera removet eam | 7.2.20 | 7.2.21 | hoc isti forsan
7.2.2.2.2.2.1.2.2.1 | Proof that to rule over all in any way whatever is not best | Primo igitur removet obviationem praedictam, declarans non esse optimum principari omnibus qualitercumque | 7.2.21 | 7.2.21 |
7.2.2.2.2.2.1.2.2.2 | Solution to an objection: one man may justly rule all if he excels | Secundo cum dicit, propter quod et si aliquis, removet obiectionem quamdam | 7.2.21 | 7.2.22 | propter quod et si aliquis
7.2.2.2.2.2.2 | Solution to the first doubt: the contemplative life is best | Secundo cum dicit, quod si haec et cetera dissolvit eamdem | 7.2.16 | 7.2.23 | quod si haec
7.2.2.2.2.2.2.1 | Proof that the best life is active, and most of all in speculation | Et primo dissolvit eam | 7.2.23 | 7.2.23 |
7.2.2.2.2.2.2.2 | Reply to the argument that the contemplative life is without action | respondet rationi adductae in oppositum | 7.2.23 | 7.2.26 | at vero neque sine actione
7.2.2.2.2.2.2.2.1 | The contemplative city and man as having actions within themselves | quod primo facit | 7.2.26 | 7.2.26 |
7.2.2.2.2.2.2.2.2 | Conclusion: the best life of one man and of the city is the same | Secundo cum dicit, quod quidem igitur et cetera inducit conclusionem principaliter intentam | 7.2.26 | 7.2.27 | quod quidem igitur

7.11 | How and by what means citizens become well trained and virtuous | Secundo cum dicit, quoniam autem civis et cetera prosequitur principale intentum | 7.10.18 | 7.11.1 | quoniam autem civis
7.11.1 | The matter to be treated and its order: the training of citizens, after man's last end | Et circa hoc primo dat intentionem suam et ordinem considerandi | 7.11.1 | 7.11.1 |
7.11.2 | The last end of life, the virtues it requires, and the means to them | Secundo cum dicit, divisae sunt autem et cetera prosequitur | 7.11.1 | 7.11.2 | divisae sunt autem
7.11.2.1 | The last end of human life | Et primo declarat quis est finis ultimus vitae humanae | 7.11.2 | 7.11.2 |
7.11.2.1.1 | Happiness through the division of the parts of the soul | Quid autem sit felicitas declarat per divisionem partium animae primo | 7.11.2 | 7.11.2 |
7.11.2.1.1.1 | Happiness as belonging to the part of the soul rational by essence | primo ostendit felicitatem consistere in eo quod pertinet ad partem animae rationalem per essentiam | 7.11.2 | 7.11.2 |
7.11.2.1.1.2 | Happiness as consisting in the operation of the speculative part | declarat eam consistere in operatione partis animae rationalis speculativae | 7.11.2 | 7.11.4 | melius autem
7.11.2.1.2 | Human life and actions as divided in proportion to the parts of the soul | declarat vitam humanam et agibilia ab homine proportionaliter dividi et se habere partibus animae praedictis | 7.11.2 | 7.11.5 | divisa est autem vita tota
7.11.2.1.2.1 | The division of life into business and leisure, war and peace | declarat primo totam vitam humanam et agibilia ab homine consimiliter dividi partibus animae et actionibus | 7.11.5 | 7.11.5 |
7.11.2.1.2.2 | Corollaries on the lawgiver's care for the citizens' virtue | Secundo cum dicit, ad omnia quidem igitur et cetera ex dictis concludit quaedam corollaria | 7.11.5 | 7.11.6 | ad omnia quidem igitur
7.11.2.1.2.2.a1 | First corollary | In prima dicit: quia civilis gubernatoris et legislatoris est | 7.11.6 | 7.11.6 |
7.11.2.1.2.2.a2 | Second corollary | Secundum ibi, quare ad has | 7.11.6 | 7.11.7 | quare ad has
7.11.2.1.2.3 | Against the opinion that laws should aim at war and domination | Tertio cum dicit, qui autem nunc et cetera reprobat opinionem quorumdam contrariam dictis | 7.11.5 | 7.11.8 | qui autem nunc
7.11.2.1.2.3.1 | Refutation of the opinion that laws should aim at domination | Et primo tangit opinionem ipsam et reprobat eam | 7.11.8 | 7.11.8 |
7.11.2.1.2.3.1.1 | The erroneous opinion of the Lacedaemonian lawgiver and those who praise him | Circa primum primo tangit opinionem erroneam | 7.11.8 | 7.11.8 |
7.11.2.1.2.3.1.1.a1 | First error | Primo quidem, quia ordinem civilem non ordinaverunt ad finem optimum hominis | 7.11.8 | 7.11.8 |
7.11.2.1.2.3.1.1.a2 | Second error | Secundo quia leges quae significant ordinem civilem et eruditionem non instituerunt ad operationes virtutum optimarum | 7.11.8 | 7.11.8 |
7.11.2.1.2.3.1.2 | Arguments against the Lacedaemonian laws | Secundo cum dicit, quae est secundum rationem et cetera reprobat eam | 7.11.8 | 7.11.9 | quae est secundum rationem
7.11.2.1.2.3.1.2.1 | Arguments from deeds against the Lacedaemonian laws | primo ex ipsis operationibus manifestat ipsam redargutam | 7.11.9 | 7.11.9 |
7.11.2.1.2.3.1.2.1.a1 | First argument | In prima parte dicit quod respublica et leges et statuta praedictorum facile possunt redargui | 7.11.9 | 7.11.9 |
7.11.2.1.2.3.1.2.1.a2 | Second argument | Secundum facit, ibi, quamvis palam | 7.11.9 | 7.11.10 | quamvis palam
7.11.2.1.2.3.1.2.2 | Arguments from reason against the Lacedaemonian laws, chiefly as to rule | Secundo cum dicit, non recte autem et cetera per rationes | 7.11.9 | 7.11.11 | non recte autem
7.11.2.1.2.3.1.2.2.a1 | First argument | Et circa hoc primo ponit rationem unam | 7.11.11 | 7.11.11 |
7.11.2.1.2.3.1.2.2.a2 | Second argument | Secundo cum dicit, praeterea et cetera aliam | 7.11.11 | 7.11.12 | praeterea
7.11.2.1.2.3.1.3 | Contrary conclusion: the right aims of the lawgiver and citizens as to rule | Tertio cum dicit, neque itaque et cetera concludit contrarium ipsius | 7.11.8 | 7.11.13 | neque itaque
7.11.2.1.2.3.1.3.a1 | First aim | Sed debent intendere primo, quod ipsi non efficiantur servi aliorum | 7.11.13 | 7.11.13 |
7.11.2.1.2.3.1.3.a2 | Second aim | Secundo, si appetant principatum, appetant ipsum propter utilitatem subditorum | 7.11.13 | 7.11.13 |
7.11.2.1.2.3.1.3.a3 | Third aim | Tertio autem debent intendere qualiter principabuntur eis qui nati sunt eis servire | 7.11.13 | 7.11.13 |
7.11.2.1.2.3.2 | Proof by a sign that the lawgiver should aim at peace rather than war | Secundo cum dicit, quod autem oportet et cetera manifestat quoddam acceptum prius | 7.11.8 | 7.11.14 | quod autem oportet
7.11.2.2 | The need of all the virtues for the happiness of man and city | declarat, quod virum et civitatem felices oportet habere omnes virtutes | 7.11.2 | 7.11.15 | quoniam autem idem finis
7.11.2.2.1 | Proof that happiness requires all the virtues | Et primo hoc declarat | 7.11.15 | 7.11.15 |
7.11.2.2.1.1 | The virtues for leisure as required for happiness | primo ostendit quod debentem felicitari simpliciter oportet praehabere omnes virtutes quae exiguntur ad vacationem | 7.11.15 | 7.11.15 |
7.11.2.2.1.2 | The virtues for leisure and those for business as both required | ostendit quod oportet praehabere omnes virtutes et ad vacationem et quae non ad vacationem ordinantur | 7.11.15 | 7.11.16 | finis est enim
7.11.2.2.1.2.1 | Proof that both kinds of virtue are required, since business is for leisure | Et primo facit hoc | 7.11.16 | 7.11.16 |
7.11.2.2.1.2.2 | Which virtues are for business, which for leisure, and which for both | tangit quod virtutes ordinantur ad vacationem et non vacationem et quae ad utrumque | 7.11.16 | 7.11.17 | quid autem non habent
7.11.2.2.2 | Conclusion that the happy city needs all the virtues, with a persuasion | concludit hoc declaratum, adiungens quamdam persuasionem | 7.11.15 | 7.11.18 | quod quidem igitur

8.3 | The melodies and rhythms to be used | Secundo cum dicit, considerandum adhuc et cetera quibus melodiis et rhythmis utendum est magis ad mores | 8.2.35 | 8.3.1 | considerandum adhuc
8.3.1 | The matter to be treated: the use of harmonies and rhythms | Et circa hoc primo praemittit intentum suum | 8.3.1 | 8.3.1 |
8.3.1.1 | The principal question: which harmonies to use, _simpliciter_ and for training | Adhuc in prima parte primo proponit intentum suum principale | 8.3.1 | 8.3.1 |
8.3.1.2 | What must be considered first: the power of melody and of rhythm | tangit quid considerandum est ad declarationem intenti principalis | 8.3.1 | 8.3.2 | quoniam musicam quidem videmus
8.3.1.3 | What is to be supposed from other writers on music | tangit quae de praedictis supponenda sunt ab aliis | 8.3.1 | 8.3.3 | putantes igitur multa
8.3.2 | Which harmonies are to be used, from the division of melodies | Secundo cum dicit, quoniam autem divisionem et cetera prosequitur | 8.3.1 | 8.3.4 | quoniam autem divisionem
8.3.2.1 | The divisions of melodies and of the uses of music | Primo enim praemittit quasdam divisiones | 8.3.4 | 8.3.4 |
8.3.2.2 | Which and what kind of harmonies are to be used | concludit quibus et qualibus harmoniis utendum est | 8.3.4 | 8.3.5 | tertio autem ad deductionem
8.3.2.2.1 | The harmonies to be used, in general | Et primo facit in universali | 8.3.5 | 8.3.5 |
8.3.2.2.1.1 | All harmonies for rest, moral harmonies for training | Circa primum primo facit quod dictum est | 8.3.5 | 8.3.5 |
8.3.2.2.1.2 | Proof that some harmonies purge harmful passions | Secundo cum dicit, quae enim circa quasdam animas et cetera probat quoddam suppositum | 8.3.5 | 8.3.6 | quae enim circa quasdam animas
8.3.2.2.2 | The harmonies to be used, in particular | ostendit quibus in speciali utendum est | 8.3.5 | 8.3.8 | quoniam autem spectator
8.3.2.2.2.1 | Melodies for the rest of the untrained and base | Et primo quibus et qualibus utendum est ad requiem indisciplinatorum et vilium | 8.3.8 | 8.3.8 |
8.3.2.2.2.2 | Melodies for the training of the free | Secundo cum dicit, ad ludum autem, quibus utendum est ad disciplinam liberorum et disciplinatorum magis | 8.3.8 | 8.3.9 | ad ludum autem
8.3.2.2.2.2.1 | Moral melodies as those to be used for training | Et primo facit hoc | 8.3.9 | 8.3.9 |
8.3.2.2.2.2.1.1 | The Dorian melody, and others approved by the skilled, for training | Circa primum primo facit quod dictum est | 8.3.9 | 8.3.9 |
8.3.2.2.2.2.1.2 | Refutation of Plato's opinion on the Phrygian melody | reprobat opinionem Platonis circa quoddam dictum | 8.3.9 | 8.3.10 | in politia autem Socrates
8.3.2.2.2.2.1.2.1 | Plato's inconsistency in admitting the Phrygian melody and rejecting the pipe | Et primo facit hoc | 8.3.10 | 8.3.10 |
8.3.2.2.2.2.1.2.2 | Proof that the Phrygian melody has the same nature as the pipe | Secundo cum dicit, manifestat autem poesis declarat quoddam suppositum | 8.3.10 | 8.3.11 | manifestat autem poesis
8.3.2.2.2.2.1.3 | Proof that the Dorian melody is the most moral | Tertio cum dicit, iterum de doristica regreditur ad declarandum quoddam suppositum | 8.3.9 | 8.3.12 | iterum de doristica
8.3.2.2.2.2.2 | The use of moral melodies as determined by age | declarat, quod omnes et omniquaque non debent uti iis, sed cum determinatione | 8.3.9 | 8.3.13 | sunt autem duae considerationes
8.3.2.2.2.2.2.1 | Relaxed melodies as suited to the old | Et circa hoc primo declarat quibus et qua determinatione expedit uti senibus | 8.3.13 | 8.3.13 |
8.3.2.2.2.2.2.2 | Melodies suited to the young, and the conditions of melody for every age | Secundo cum dicit, adhuc autem si qua quibus et qualibus, iuvenibus | 8.3.13 | 8.3.15 | adhuc autem si qua
""")
NODE = {n['id'][2:]: n for n in O}


def U(i, s): NODE[i]['unsure'] = s


U('4.11', 'No earlier lecture was found to announce this member with a lemma; quoted from the opening of 4.11.')
U('4.11.2.1', 'Two universals are numbered; listed as premises rather than made parts.')
U('4.11.2.2.3.1.2', 'The lemma is printed "pereant autem" here, "peccant autem" at 4.11.7.')
U('4.13.2.1.1.2.2.1.1', 'The Latin says one office is not to be "divided into several"; the text shows one man is not to hold several.')
U('4.13.2.1.1.2.2.1.2', 'The Latin of the plan says "non expedit"; 4.13.6 says one man should hold several.')
U('4.13.2.1.1.2.2.2.2.2.1.2', 'The plan says the council is in a certain democracy; 4.13.12 that in a certain one it is not.')
U('6.5.2.2.1.a1.2', 'The two reasons follow a bare "propter duo", with no noun; headed as reasons.')
U('6.5.2.2.1.a2', 'Two statutes numbered "unum ... secundum vero", then a general one unnumbered.')
U('6.5.2.2.2.2', 'Ordered "primo ... secundo ... tertio" but the third is plural (alia); made parts, not listed.')
U('6.5.2.2.2.2.3.2', 'Two named examples, the second numbered on arrival; listed.')
U('7.2', 'Member announced at 7.1.3 without a lecture break; the lemma does not recur here.')
U('7.2.2.2.2', '7.2.5 names only the first member (primo praemittit); this one is taken from its own opening.')
U('7.2.2.2.2.2.1.1.2', 'The lemma announced (utrique eorum) differs from that at 7.2.17 (quia haec).')
U('7.2.2.2.2.2.1.1.2.2', 'Two errors, counted in "dividitur in duas ... in duobus"; made parts, not listed.')
U('7.11', 'Taken as the second member at 7.10.18 (quoniam autem civis); the lecture gives no lemma for its opening.')
U('7.11.2.1.2.3.1.3', 'Three aims numbered with no noun; "aim" is from "debent intendere".')
U('7.11.2.1.2.3.1.1', 'Two faults numbered (peccaverunt in duobus. Primo ... Secundo); listed.')


def M(k, kind, la, note, en=None, under=None):
    n = {'k': k, 'kind': kind, 'la': la, 'note': note}
    if en:
        n['en'], n['under'] = en, 'S:' + under
    N.append(n)


M('4.11.7', 'mismatch', 'Deinde cum dicit peccant autem removet errorem quorumdam', 'Lemma "pereant autem" in the plan (4.11.5), "peccant autem" here.')
M('4.11.3', 'mismatch', 'Deinde cum dicit ubi quidem ostendit', 'Lemma "quidem igitur" in the plan (4.11.2), "ubi quidem" here.')
M('4.11.8', 'mismatch', 'assignat rationem propter quam antiqui vocaverunt rempublicam popularem statum', 'Announced for the name democracy only; 4.11.18 divides it into why democracy and why oligarchy.')
M('4.11.19', 'mismatch', 'Deinde cum dicit erant autem', 'Lemma "fuerat enim" in the plan (4.11.18), "erant autem" here.')
M('4.11.20', 'mismatch', 'Deinde cum dicit propter quam recapitulat dicta', 'Lemma "praeter quam quidem" in the plan (4.11.8), "propter quam" here.')
M('4.11.12', 'closing', 'Et tunc concludit quod haec sunt sophismata de legislatione', 'Closes the oligarchic laws; not announced.')
M('4.11.15', 'doubt', 'Sed advertendum quod qualitas et bona dispositio secundum disciplinam vel mores multum addit', 'Remark that quality counts beside number, within the first member.')
M('4.13.2', 'beyond', 'Secundo recolligit determinata, remittens nos de consideratione aliquorum ad sequentia', 'Begins at 4.14.10.')
M('4.13.2', 'beyond', 'Secundo determinat de modo institutionis ipsarum, ibi, circa institutiones', 'Begins at 4.14.1.')
M('4.13.3', 'exposition', 'Et est intelligendum, quod unumquodque naturalium aliqua operatione determinatur', 'Why an office is known by its operation.')
M('4.13.5', 'mismatch', 'In prima ostendit, quod in magnis civitatibus non expedit unum principatum in plures dividi', 'Both cities are said to be "non expedit"; the exposition shows large cities want one office to a man, small cities several.')
M('4.13.7', 'exposition', 'Ista duo removet', 'Two objections put together (aliquis enim posset dicere ... Iterum posset dici); not numbered one by one, so not listed.')
M('4.13.9', 'mismatch', 'Deinde cum dicit congruit autem inquirit quos principatus oportet uniri in unum', 'Lemma "contingit autem" in the plan (4.13.5), "congruit autem" here.')
M('4.13.10', 'exposition', 'Circa primum intelligendum est, quod principatus distinguitur, sicut alia naturalia', 'His own long distinction (form and matter, remote and proximate end), by which he solves the third, second, and first questions in that order.')
M('4.13.12', 'mismatch', 'declarat quod in quadam potentia populari non est consilium', 'The plan (4.13.11) says "consilium in populari statu quoddam est".')
M('4.13.13', 'closing', 'Et consequenter recapitulat dicens, quod de his intantum determinatum sit', 'Not announced.')
M('5.9.1', 'beyond', 'Secundo de salvantibus, ibi, salvantur autem', 'Begins at 5.11.1.')
M('5.9.1', 'beyond', 'Secundo determinat de principiis corrumpentibus in speciali, ibi, corrumpuntur autem', 'Begins at 5.10.3.')
M('5.9.2', 'beyond', 'Secundo adiungit unum principium per accidens, ibi, eorum autem', 'Begins at 5.10.1.')
M('5.9.1', 'exposition', 'Principia autem corrumpentia monarchias sunt tria: contumelia, metus et contemptus', 'Counted but not numbered one by one; named in the heading, not listed.')
M('5.9.3', 'mismatch', 'fit insurrectio contra personam coniunctam monarchiae', 'The sense is an insurrection on account of insult to a person near to one ("propter contumeliam in personam coniunctam", end of the paragraph).')
M('5.9.7', 'closing', 'Sic igitur apparet ex istis, quod contumelia facta in personam coniunctam causa est insurrectionis', 'Closes the five examples.')
M('5.9.16', 'closing', 'Sic igitur multi insurrexerunt propter tales causas', 'Closes the examples of bodily affliction.')
M('6.5.6', 'doubt', 'Sed intelligendum, quod hoc utile est usque ad aliquid', 'His own limit to the third precept.')
M('6.5.7', 'doubt', 'Et est notandum quod non dicit philosophus quod praecipiendum sit in ista republica', 'His own remark: to be overlooked, not commanded or permitted; cites the Commentator.')
M('6.5.10', 'exposition', 'Circa quod est intelligendum, quod cum poenae quantitas debeat respondere quantitati delicti', 'Hidden and public penalties.')
M('6.5.18', 'closing', 'Et tunc recapitulat dicens, quod quomodo oportet instituere statum popularem', 'Not announced.')
M('7.2.4', 'exposition', 'ita quod intendit philosophus, ut videtur quantum ad primam dubitationem', 'How he takes each doubt as applied to the whole city.')
M('7.2.5', 'mismatch', 'Et primo praemittit quamdam suppositionem', 'No second is named here; it comes at 7.2.6 as "Deinde cum dicit dubitatur autem prosequitur", which is made the second member.')
M('7.2.11', 'exposition', 'Minorem propositionem ipse declarat quasi in quatuor legibus observatis apud diversos', 'Four laws counted (Carthage, Macedonia, Scythians, Iberians) but only the first numbered; not listed.')
M('7.2.12', 'pointer', 'Adiungit autem increpationem contra contrarium opinantes', 'An addition within the first argument, not announced.', 'Reproof of those who seek just rule for themselves but not for others', '7.2.2.2.2.1.2.2.a1')
M('7.2.12', 'mismatch', 'Et iterum, sicut est in aliis artibus operativis, ita in republica et legislativa', 'A further reason inside the first of the three, not counted.')
M('7.2.15', 'exposition', 'Ad cuius evidentiam est intelligendum quod actiones bellicae in civilibus per se ordinantur ad duo', 'The two proper ends of war.')
M('7.2.15', 'mismatch', 'Et hoc est quod intendit concludere primo', 'No second follows; what the lawgiver must consider comes after without a number.')
M('7.2.15', 'exposition', 'Differentiam tamen quamdam oportet esse huiusmodi statutorum legalium', 'Two grounds of difference among laws (primo ... secundo), in explaining; not listed.')
M('7.2.16', 'exposition', 'Sed est intelligendum, quod dissolutio secundae pendet ex dissolutione primae', 'Why only the first doubt is solved principally.')
M('7.2.17', 'exposition', 'Ad evidentiam primi, et quorumdam posterius dicendorum, intelligendum est', 'Free as cause of himself, as agent and as end; the free man and the slave.')
M('7.2.23', 'exposition', 'Circa primum est intelligendum quod felicitas est operatio hominis secundum intellectum', 'Practical and speculative happiness, of one man and of the city; runs through 7.2.24.')
M('7.11.2', 'beyond', 'Tertio cum dicit, qualiter autem et per quae et cetera declarat per quae et qualiter erunt bene disciplinati', 'Begins at 7.12.1.')
M('7.11.2', 'exposition', 'Circa primum est intelligendum quod ultimus finis vitae humanae non consistit principaliter', 'The end is not in the body nor in the irrational part.')
M('7.11.4', 'exposition', 'Istius principalis rationis, maiorem solum ponit philosophus cum declaratione eius', 'He supplies the minor and conclusion himself.')
M('7.11.9', 'exposition', 'Ex operibus autem docet eam redargutam dupliciter', 'His word is only "twofold"; the two are headed as arguments.')
M('7.11.12', 'mismatch', 'Deinde cum dicit adhuc autem ponit secundam rationem', 'Lemma "praeterea" in the plan (7.11.11), "adhuc autem" here.')
M('7.11.15', 'exposition', 'Circa primum est intelligendum quod si finis est, necesse est praeexistere ea quae ad finem sunt', 'The order of the habits to contemplation (primo, deinde, tertio, deinde).')
M('7.11.17', 'mismatch', 'Deinde cum dicit qui autem tangit quae sunt virtutes', 'Lemma "quid autem non habent" in the plan (7.11.16), "qui autem" here.')
M('8.3.4', 'mismatch', 'Tertio autem utilis ad deductionem est', 'Third of the uses of music, the first two unnumbered; not listed. The same words are the lemma of the next part (8.3.5).')
M('8.3.6', 'exposition', 'Et est intelligendum quod passio animae secundum quod hic loquitur', 'The passions and their bodily dispositions.')
M('8.3.7', 'exposition', 'Et est intelligendum quod omnes huiusmodi passiones in aliqua proportione calidi et frigidi', 'How like and contrary proportions raise or calm a passion.')
M('8.3.8', 'exposition', 'Intelligendum est, quod anima potest considerari secundum seipsam', 'How a soul can be called distorted from its natural habit.')
M('8.3.13', 'exposition', 'Sunt autem duo per quae determinatur, videlicet quod possibile, et quod decens', 'Counted but not numbered one by one; not listed.')
M('8.3.14', 'corollary', 'Propter quod quidam posteriorum musicorum convenienter reprobaverunt Socratem', 'Reproof of Plato for rejecting relaxed harmonies; not announced.')
M('8.3.15', 'closing', 'in musica disponente ad disciplinam oportet tria praeexistere', 'The three conditions (mean, possible, fitting), announced with the part but not numbered; not listed.')
here = Path(__file__).parent
json.dump(O, open(here / 'Pol.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(N, open(here / 'Pol.notes.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
