"""Builds out/EN-3.json (Aquinas on the Ethics, Books VII-X) from the indented outline below.

Line: <indent, 2 spaces a level><flag> en | la | said | first | ibi | unsure
flag B = broad part, P = part, A = listed member (arg). first blank = said; ibi blank = null.
A top-level flag carries its place in EN-1's tree: B=<path>^<parent id>, e.g. B=2.3^E1:2 makes id "E3:2.3", parent "E1:2".
Ids are paths, prefixed "E3:"; listed members get a1, a2, ...
Run from the folder: python3 -I out/EN-3.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
TAG = 'E3:'

OUTLINE = r"""
B=2.2.2.2^E1:2.2.2 Things that follow on or accompany the virtues | In secunda de quibusdam, quae consequuntur ad virtutes vel concomitantur eas | 2.1.1 | 7.1.1 | post haec autem dicendum aliud facientes principium | 7.1.1 makes Book X a third part here ("Tertio de fine virtutis, in X libro"); Book X is hung on E1:2 instead, as 1.4.1 says
  B Continence, imperfect in the genus of virtue | Et primo de continentia, quae est quiddam imperfectum in genere virtutis | 7.1.1 | 7.1.1
    B Continence and incontinence | Primo determinat de continentia et eius opposito | 7.1.1 | 7.1.1
      B Continence distinguished from other dispositions of its genus | Primo distinguit continentiam ab aliis quae sunt eiusdem generis | 7.1.1 | 7.1.1
        P Continence and its opposite distinguished from the other dispositions of the same genus | Primo distinguit continentiam et eius oppositum ab his quae sunt eiusdem generis | 7.1.1 | 7.1.2
          P The blameworthy dispositions about morals: vice, incontinence, and bestiality | Primo enumerat habitus seu dispositiones circa moralia vituperabiles | 7.1.1 | 7.1.2
          P The dispositions opposed to these | Secundo ponit eorum opposita | 7.1.1 | 7.1.6 | contraria autem duobus
            P The opposites of vice and incontinence: virtue and continence | Et primo proponit duo de quibus est manifestum | 7.1.6 | 7.1.6
            P The opposite of bestiality: heroic or divine virtue | ostendit quid opponatur tertio, scilicet bestialitati | 7.1.7 | 7.1.7 | ad bestialitatem autem
              P Statement that a virtue above the common human mode is opposed to bestiality | Et primo proponit quod intendit | 7.1.7 | 7.1.7
              P Manifestation that heroic virtue is opposed to bestiality | Secundo manifestat propositum | 7.1.7 | 7.1.9 | quemadmodum Homerus
                P Heroic or divine virtue as found in some men | Et primo manifestat, quod sit in hominibus quaedam virtus heroica vel divina | 7.1.9 | 7.1.9
                  A First way: Homer's saying | Uno modo per dictum Homeri | 7.1.9 | 7.1.9
                  A Second way: the common saying of the gentiles | Secundo manifestat idem per commune dictum gentilium | 7.1.9 | 7.1.9
                P Proof that heroic virtue is opposed to bestiality | Secundo ostendit, quod talis virtus opponatur bestialitati | 7.1.9 | 7.1.10 | etenim quemadmodum
                  A First argument | probat propositum duplici ratione. Primo quidem quia malitiam vel virtutem dicimus quasi propriam homini | 7.1.10 | 7.1.10
                  A Second argument | Secundam rationem ponit ibi, quia autem | 7.1.11 | 7.1.11 | quia autem
        P What has been said of these dispositions, and what remains to be said | Secundo ostendit de quibus eorum sit dictum, et de quibus restet dicendum | 7.1.1 | 7.1.13 | sed de hac quidem dispositione
          P Continuation with what precedes and what follows | Et primo continuat se ad praecedentia et sequentia | 7.1.13 | 7.1.13
          P The mode of proceeding: probable opinions, difficulties, and their solution | secundo determinat modum agendi | 7.1.13 | 7.1.14 | oportet autem
      B Determination of continence and incontinence | Secundo de ea determinat | 7.1.1 | 7.1.15 | videtur utique continentia
        B The probable opinions on continence and incontinence | primo ponit probabilia | 7.1.15 | 7.1.15
          P Probable opinions on continence and incontinence themselves | Primo proponit probabilia circa ipsam continentiam et incontinentiam | 7.1.15 | 7.1.15
            A First probable opinion | Quorum primum pertinet ad bonitatem et malitiam praedictorum | 7.1.15 | 7.1.15
            A Second probable opinion | Secundum pertinet ad rationes definitivas ipsorum | 7.1.15 | 7.1.15
            A Third probable opinion | Tertium pertinet ad operationes eorum | 7.1.15 | 7.1.15
          P Probable opinions on their comparison with other things | Secundo circa comparationem eorum ad alia | 7.1.15 | 7.1.16 | et temperatum quidem
            A First probable opinion | Quorum primum accipitur secundum comparationem continentiae ad temperantiam | 7.1.16 | 7.1.16
            A Second probable opinion | Secundum accipitur per comparationem ad prudentiam | 7.1.17 | 7.1.17
          P A probable opinion on their matter | Tertio circa eorum materiam | 7.1.15 | 7.1.18 | adhuc incontinentes
        B Difficulties against the probable opinions | secundo inducit dubitationes | 7.1.15 | 7.2.1 | dubitabit autem utique aliquis | six difficulties, each against one probable opinion (7.2.2); made parts, not listed members, because Aquinas divides the first, second, and fourth within
          P The difficulty about the act of the continent and the incontinent: whether one who knows can be incontinent | primam quidem contra tertium probabile, de actu continentis et incontinentis | 7.2.2 | 7.2.3
            P The difficulty stated | Primo proponit dubitationem | 7.2.3 | 7.2.3
            P The difficulty pursued | Secundo ibi, scientem quidem igitur et cetera, prosequitur dubitationem | 7.2.4 | 7.2.4 | scientem quidem igitur
              P Objection for one side: Socrates's argument that no one who knows is incontinent | Et primo obiicit ad unam partem | 7.2.4 | 7.2.4
              P Objection for the other side: from what plainly appears | Secundo obiicit ad aliam | 7.2.4 | 7.2.5 | iste quidem igitur
              P Exclusion of some men's solution: that the incontinent has opinion, not knowledge | Tertio excludit quorumdam solutionem | 7.2.4 | 7.2.6 | sunt autem quidam
                P The solution stated | Et primo ponit eam | 7.2.6 | 7.2.6
                P The solution excluded | excludit solutionem praedictam | 7.2.7 | 7.2.7 | sed tamen
          P The difficulty about the comparison of continence with prudence | Secundo ponit aliam contra quintum, quod erat de comparatione ad prudentiam | 7.2.2 | 7.2.8 | prudentia ergo contratendente
            P Objection for one side: that the incontinent may have prudence | Et primo obiicit ad unam partem | 7.2.8 | 7.2.8
            P Proof that this is unfitting | ostendit hoc esse inconveniens, duplici ratione | 7.2.9 | 7.2.9 | sed inconveniens
              A First argument | Quarum prima est, quod secundum hoc sequetur quod idem simul sit prudens et incontinens | 7.2.9 | 7.2.9
              A Second argument | Secundam rationem ponit ibi, cum his autem | 7.2.10 | 7.2.10 | cum his autem
          P The difficulty about the comparison of continence with temperance | tertia dubitatio est circa quartum dubitabile quod erat de comparatione ad temperantiam | 7.2.2 | 7.2.11 | adhuc si quidem
          P The difficulty about the definition of continence | quarta dubitatio est contra secundum probabile, quod erat de diffinitione continentiae | 7.2.2 | 7.2.12 | adhuc, si omni opinioni
            P The difficulty against the notion of continence: abiding in every opinion | Et primo movet dubitationem contra rationem continentiae | 7.2.12 | 7.2.12
            P The difficulty against the notion of incontinence: departing from every opinion | obiicit contra rationem incontinentiae | 7.2.13 | 7.2.13 | et si ab omni
              A First argument | Et hoc tribus rationibus. Quarum prima est | 7.2.13 | 7.2.13
              A Second argument | Secundam rationem ponit ibi: adhuc sophisticus sermo | 7.2.14 | 7.2.14 | adhuc sophisticus sermo
              A Third argument | Tertiam rationem ponit ibi, accidit autem | 7.2.15 | 7.2.15 | accidit autem
          P The difficulty about the goodness and badness of continence and incontinence | quinta dubitatio est contra primum probabile, quod erat de bonitate et malitia continentiae et incontinentiae | 7.2.2 | 7.2.16 | adhuc in persuaderi
          P The difficulty about the matter of continence and incontinence | sexta dubitatio est contra sextum probabile, de materia continentiae et incontinentiae | 7.2.2 | 7.2.17 | adhuc si circa omnia
        B Solution to the difficulties | tertio solvit | 7.1.15 | 7.3.1 | primum quidem igitur
          P The intention: the order in which the difficulties are solved | Primo igitur dicit de quo est intentio | 7.3.1 | 7.3.1
          B The solutions carried out | Secundo exequitur propositum | 7.3.1 | 7.3.3 | est autem principium
            B Whether there is continence and incontinence: solution to the first difficulty | Et primo determinat an sit continentia et incontinentia, determinando primam dubitationem | 7.3.3 | 7.3.3
              P Things needed beforehand for the solution | Primo praemittit quaedam, quae sunt necessaria ad solvendum | 7.3.4 | 7.3.5
                P The intention: two things to be known first | Primo dicit de quo est intentio | 7.3.4 | 7.3.5
                P The two things determined | Secundo exequitur | 7.3.4 | 7.3.8 | neque enim
                  P Continence and incontinence as about a determinate matter | Et primo secundum | 7.3.8 | 7.3.8
                  P Continence and incontinence as in a determinate mode about that matter | determinat primum | 7.3.9 | 7.3.9 | neque in ad haec
              P Exclusion of a false solution: that the incontinent has true opinion, not knowledge | Secundo excludit falsam solutionem | 7.3.4 | 7.3.10 | de eo quidem igitur
              P The true solution | Tertio ponit veram | 7.3.4 | 7.3.11 | sed quia dupliciter
                P Solution by distinctions | Et primo solvit dubitationem per quasdam distinctiones | 7.3.11 | 7.3.11 | | three distinctions (a counted series) made parts, because Aquinas divides the third
                  P First distinction: knowledge in habit, used and not used | Quarum prima est, quod dupliciter dicimus aliquem scire | 7.3.11 | 7.3.11
                  P Second distinction: the universal and the singular proposition | Secundam distinctionem ponit | 7.3.12 | 7.3.12 | adhuc quia duo modi
                  P Third distinction: the habit loosed and the habit bound | Tertiam distinctionem ponit | 7.3.15 | 7.3.15 | adhuc habere
                    P The distinction stated | Et primo ponit distinctionem | 7.3.15 | 7.3.15
                    P Exclusion of an objection: that the incontinent speaks words of knowledge | Secundo excludit obiectionem | 7.3.15 | 7.3.16 | dicere autem sermones
                      A First example | Et hoc probat per duo exempla | 7.3.16 | 7.3.17
                      A Second example | Secundum exemplum est de pueris | 7.3.17 | 7.3.17
                P Solution by the nature of operative knowledge | Secundo per naturam ipsius operativae scientiae | 7.3.11 | 7.3.18 | adhuc autem, et si naturaliter
                  P The truth of the question determined | Et primo determinat veritatem quaestionis | 7.3.18 | 7.3.18
                    P The natural process of practical knowledge in action | Primo proponit naturalem processum scientiae practicae in agendis | 7.3.18 | 7.3.18
                    P The impediment that befalls the incontinent | secundo ostendit impedimentum quod accidit in incontinente | 7.3.18 | 7.3.20 | quando quidem igitur
                      P Something in the incontinent that hinders | Et primo ostendit aliquid in eo esse prohibens | 7.3.20 | 7.3.20
                      P The cause of the hindrance | secundo ostendit causam prohibitionis | 7.3.20 | 7.3.22 | non contrarie autem
                      P How the hindrance ceases | tertio ostendit qualiter ista prohibitio cesset | 7.3.20 | 7.3.24 | qualiter autem
                  P Answer to Socrates's objection | Secundo respondet obiectioni Socratis | 7.3.18 | 7.3.25
            B The matter of continence and incontinence: solution to the sixth difficulty | secundo determinat materiam continentiae et incontinentiae, solvendo sextam dubitationem | 7.3.3 | 7.4.1 | utrum autem est aliquis incontinens | 7.3.3: this part also solves the third difficulty (continence and temperance) and the fifth (whether the intemperate or the incontinent is worse)
              B The matter of each | Et primo ostendit quae sit materia utriusque | 7.4.1 | 7.4.1
                P The intention: whether anyone is incontinent _simpliciter_, and about what matter | Primo dicit de quo est intentio | 7.4.1 | 7.4.1
                B The matter shown | Secundo manifestat propositum | 7.4.1 | 7.4.2 | quoniam quidem igitur
                  P The general matter: pleasures and sorrows | Et primo proponit materiam generalem ut manifestam | 7.4.2 | 7.4.2
                  B The special matter | inquirit specialem materiam praedictorum | 7.4.3 | 7.4.3 | quia autem sunt haec
                    B Continence and incontinence said diversely about diverse pleasures | Et primo ostendit, quomodo diversimode dicatur continentia et incontinentia circa diversas delectationes | 7.4.3 | 7.4.3
                      B Diversity by the difference of human pleasures among themselves | Primo ostendit, quomodo dicatur aliquis diversimode continens vel incontinens secundum differentiam humanarum delectationum adinvicem | 7.4.3 | 7.4.4
                        P The point shown | Primo ostendit propositum | 7.4.3 | 7.4.4
                          P Human pleasures distinguished: the necessary and the choiceworthy in themselves | Primo distinguit delectationes humanas | 7.4.3 | 7.4.4
                          P How one is diversely called continent or incontinent about them | Secundo ostendit quomodo circa eas diversimode dicitur aliquis continens vel incontinens | 7.4.3 | 7.4.5 | eos quidem igitur
                            P Incontinence about the pleasures not necessary: with an addition | Et primo quomodo circa non necessaria | 7.4.5 | 7.4.5
                            P Incontinence about the necessary pleasures: _simpliciter_ | Secundo quomodo circa necessaria | 7.4.5 | 7.4.7 | eorum autem qui circa corporales
                          P Corollaries | tertio infert quaedam correlaria ex dictis | 7.4.3 | 7.4.8 | et propter hoc in idem
                            A First corollary | Quorum primum est, quod in idem ponuntur incontinens et intemperatus | 7.4.8 | 7.4.8
                            A Second corollary | Secundum quod ex hoc sequitur ponit | 7.4.9 | 7.4.9 | propter quod magis
                        P Manifestation of what was said: why incontinence about things not necessary is not _simpliciter_ | Secundo manifestat quaedam quae dixerat | 7.4.3 | 7.4.10 | quia autem concupiscentiarum
                          P Why there is no incontinence _simpliciter_ about them | Et primo ostendit quare circa ea non sit simpliciter incontinentia | 7.4.10 | 7.4.10
                            P What these pleasures not necessary are | Primo proponit quales sint huiusmodi delectationes non necessariae | 7.4.10 | 7.4.10
                            P Conclusion: what zeal about them is like | secundo concludit quale sit studium circa ea | 7.4.10 | 7.4.12
                            P Conclusion: no vice or incontinence _simpliciter_ about them | tertio concludit ulterius quod circa ea non est malitia neque incontinentia simpliciter | 7.4.10 | 7.4.13 | malitia quidem igitur
                          P Why incontinence is said about them with an addition | Secundo, quare circa ea dicatur incontinentia cum additione | 7.4.10 | 7.4.14 | propter similitudinem autem
                      B Diversity by the difference of human and bestial pleasures | Secundo secundum differentiam humanarum delectationum ad bestiales | 7.4.3 | 7.5.1 | quia autem sunt quaedam
                        P The diversity of human and bestial desires and pleasures | Primo ostendit, diversitatem concupiscentiarum et delectationum humanarum et bestialium | 7.5.1 | 7.5.1
                          P The difference of pleasures: pleasant by nature and not by nature | Primo proponit differentiam delectationum | 7.5.1 | 7.5.1
                          P The difference shown by examples | Secundo manifestat quod dixerat, per exempla | 7.5.1 | 7.5.5 | dico autem bestiales
                            P Things pleasant from a pernicious nature | Et primo de his quae fiunt delectabilia propter perniciosam naturam | 7.5.5 | 7.5.5
                            P Things pleasant from ailments | exemplificat de his quae fiunt innaturaliter delectabilia propter orbitates | 7.5.6 | 7.5.6 | hi autem propter aegritudines
                            P Things pleasant from custom | exemplificat de his quae fiunt contra naturam delectabilia ex consuetudine | 7.5.7 | 7.5.7 | hi autem aegritudinales
                        P Continence and incontinence about unnatural pleasures as only in a certain respect | Secundo ostendit, quomodo diversimode circa eas dicatur continentia et incontinentia | 7.5.1 | 7.5.8 | quantis quidem igitur natura causa
                          P Proof from the condition of those who take pleasure | Primo quidem ratione accepta ex conditione eorum qui delectantur | 7.5.8 | 7.5.8
                          P Proof from the condition of the pleasant things | Secundo ratione accepta ex conditione delectabilium | 7.5.8 | 7.5.10 | habere quidem igitur
                            P Statement of the point | Et primo proponit quod intendit | 7.5.10 | 7.5.10
                              P Such desires as beyond the bounds of human vice | Primo autem duo proponit. Quorum primum est | 7.5.10 | 7.5.10
                              P Mastering or being mastered by them as continence or incontinence by likeness | Secundum ponit ibi: habentem autem | 7.5.11 | 7.5.11 | habentem autem
                            P The point made plain | Secundo manifestat propositum | 7.5.10 | 7.5.12 | omnis enim superabundans
                              P As to vice: bestial and morbid dispositions | Et primo quantum ad malitiam | 7.5.12 | 7.5.12
                                P Example in cowardice | hic exemplificat, primo quidem de timiditate | 7.5.12 | 7.5.13
                                P Example in folly | exemplificat circa insipientiam | 7.5.14 | 7.5.14 | et insipientium
                              P As to continence and incontinence | Secundo quantum ad continentiam et incontinentiam | 7.5.12 | 7.5.15 | horum autem
                                P A likeness of continence and incontinence about unnatural desires | Et primo quomodo circa praedicta est quaedam similitudo continentiae et incontinentiae | 7.5.15 | 7.5.15
                                P No continence or incontinence _simpliciter_ about unnatural desires | ostendit quod in talibus non est simpliciter continentia vel incontinentia | 7.5.16 | 7.5.16 | quemadmodum autem
                    B Comparison of the incontinences about diverse pleasures | secundo comparat incontinentias diversarum delectationum adinvicem | 7.4.3 | 7.6.1 | quoniam autem est minus turpis
                      P Incontinence of the desires of touch compared with incontinence of anger | Et primo incontinentiam concupiscentiarum tactus, quae est incontinentia simpliciter, ad incontinentiam irae | 7.6.1 | 7.6.1
                        P Statement: incontinence of anger as less shameful | Primo proponit quod intendit | 7.6.1 | 7.6.1
                        P Proof that incontinence of anger is less shameful | probat propositum quatuor rationibus | 7.6.2 | 7.6.2 | videtur enim
                          A First argument | Circa quarum primam dicit | 7.6.2 | 7.6.2
                          A Second argument | Secundam rationem ponit ibi: adhuc naturalibus | 7.6.6 | 7.6.6 | adhuc naturalibus
                          A Third argument | Tertiam rationem ponit ibi, adhuc iniustiores | 7.6.9 | 7.6.9 | adhuc iniustiores
                          A Fourth argument | Quartam rationem ponit ibi, adhuc nullus | 7.6.12 | 7.6.12 | adhuc nullus
                      P Human incontinence compared with bestial or morbid incontinence | Secundo comparat incontinentiam humanam ad incontinentiam bestialem vel aegritudinalem | 7.6.1 | 7.6.14 | ipsarum autem harum
                        P The difference of desires and pleasures restated | Primo resumit differentiam concupiscentiarum et delectationum | 7.6.14 | 7.6.14
                        P The desires about which temperance is: the human and natural | Secundo ostendit circa quas harum sit temperantia et intemperantia | 7.6.14 | 7.6.15 | harum autem circa primas
                        P Bestial vice compared with human vice | tertio comparat humanam malitiam vel incontinentiam bestiali | 7.6.14 | 7.6.17 | minus autem bestialitas
              B Continence and incontinence compared with the other habits about the same matter | Secundo comparat ea aliis habitibus qui sunt circa eamdem materiam | 7.4.1 | 7.7.1 | circa eas autem quae per tactum
                B Continence and incontinence distinguished from perseverance, softness, temperance, and intemperance: solution to the third difficulty | Primo ostendit differentiam continentis et incontinentis ad perseverativum et mollem et temperatum et intemperatum | 7.7.1 | 7.7.1
                  P The difference of incontinence from the other habits | Primo ostendit differentiam incontinentiae ad alia | 7.7.1 | 7.7.1
                    P Continence and incontinence distinguished from the other habits | Primo distinguit continentiam et incontinentiam a temperantia et intemperantia, a perseverantia et mollitie | 7.7.1 | 7.7.1
                      P Continence and incontinence distinguished from perseverance and softness | Primo distinguit continentiam et incontinentiam a perseverantia et mollitie | 7.7.1 | 7.7.1
                        P The agreement of continence and incontinence with perseverance and softness | Primo ponit convenientiam | 7.7.1 | 7.7.2
                          A First agreement | Quarum prima est secundum materiam | 7.7.2 | 7.7.2
                          A Second agreement | Secunda convenientia est quantum ad modum se habendi circa passiones | 7.7.2 | 7.7.2
                        P The difference of continence and incontinence from perseverance and softness | Secundo differentiam | 7.7.1 | 7.7.3 | horum autem hic quidem
                      P Continence and incontinence distinguished from temperance and intemperance | Secundo distinguit utramque a temperantia et intemperantia | 7.7.1 | 7.7.5 | quia autem quaedam
                    P Comparison of these habits as to goodness and badness | Secundo comparat ea secundum bonitatem et malitiam | 7.7.1 | 7.7.9 | omni autem utique videbitur
                      P The incontinent and the soft compared with the intemperate | Et primo comparat incontinentem et mollem intemperato | 7.7.9 | 7.7.9
                      P The soft compared with the incontinent, and the persevering with the continent | Secundo incontinentem molli | 7.7.9 | 7.7.10 | opponitur autem
                        P Which of them is better | primo ostendit quis eorum sit melior | 7.7.10 | 7.7.10
                        P An agreement of the soft and the incontinent made plain: being overcome by what many withstand | Secundo manifestat quamdam convenientiam supra positam | 7.7.10 | 7.7.11 | deficiens autem
                        P Exclusion of an error: that the lover of play is intemperate | Tertio excludit quemdam errorem | 7.7.10 | 7.7.14 | videtur autem et lusivus
                  P The species of incontinence | Secundo distinguit diversas incontinentiae species | 7.7.1 | 7.7.15 | incontinentiae autem
                    P The division of incontinence into precipitancy and weakness | Primo ponit divisionem | 7.7.15 | 7.7.15
                    P The members of the division explained | exponit membra divisionis | 7.7.16 | 7.7.16 | hi quidem enim
                    P Those to whom precipitancy belongs most: the choleric and the melancholic | ostendit quibus competat haec secunda species incontinentiae quae dicitur praevolatio | 7.7.18 | 7.7.18 | maxime autem et acuti
                B Whether the intemperate or the incontinent is worse: solution to the fifth difficulty | Secundo ostendit quis sit peior, utrum incontinens vel intemperatus | 7.7.1 | 7.8.1 | est autem intemperatus
                  P The comparison of the intemperate and the incontinent | Primo ostendit propositum | 7.8.1 | 7.8.1
                    P The intemperate as worse than the incontinent | Primo ostendit, intemperatum esse peiorem incontinente | 7.8.1 | 7.8.1
                      P The incontinent compared with the intemperate | Primo comparat incontinentem intemperato | 7.8.1 | 7.8.2
                        A First argument | Circa quarum primam dicit | 7.8.2 | 7.8.2
                        A Second argument | Secundam rationem ponit ibi, assimulatur autem | 7.8.3 | 7.8.3 | assimulatur autem
                        A Third argument | Tertiam rationem ponit ibi, et omnino autem | 7.8.4 | 7.8.4 | et omnino autem
                      P The two species of incontinence compared with each other | Secundo comparat duas species incontinentiae adinvicem | 7.8.1 | 7.8.5 | ipsorum autem
                        A First argument | Primo quidem, quia vincuntur a minori passione | 7.8.5 | 7.8.5
                        A Second argument | Secunda ratio est, quia debiles non sunt impraeconsiliati | 7.8.5 | 7.8.5
                    P The likeness between the incontinent and the intemperate | Secundo ostendit similitudinem inter eos | 7.8.1 | 7.8.7 | quoniam quidem igitur
                      A First agreement | Primum quidem quantum ad hoc quod incontinentia, etsi non sit malitia simpliciter, est tamen malitia secundum quid | 7.8.7 | 7.8.7
                      A Second agreement | Secundam convenientiam ponit ibi: insuper | 7.8.8 | 7.8.8 | insuper
                  P Why the intemperate does not repent and the incontinent does | Secundo manifestat quiddam quod proposuerat | 7.8.1 | 7.8.9 | quia autem hic quidem talis
                    P Why the intemperate does not repent | Et primo assignat huius rationem quare intemperatus non paenitet | 7.8.9 | 7.8.9
                    P Why the incontinent repents | secundo quare incontinens paenitet | 7.8.9 | 7.8.12 | est autem aliquis
            B What continence and incontinence are: solution to the fourth and second difficulties | Tertio ostendit quid sit continentia et incontinentia | 7.3.4 | 7.9.1 | utrum igitur continens est
              B Whether the continent abides by any reason whatever: solution to the fourth difficulty | Primo enim ostendit, utrum continens sit immansivus cuilibet rationi et incontinens a qualibet egressivus | 7.9.1 | 7.9.1
                P Continence in relation to its proper notion: abiding by reason | Primo ostendit, quomodo continentia se habeat ad propriam rationem quae accipitur secundum hoc quod est immanere rationi | 7.9.1 | 7.9.2
                  P The reason by which the continent abides with praise and from which the incontinent departs with blame | Primo ostendit, cui rationi continens laudabiliter immanet, et a qua incontinens vituperabiliter egreditur | 7.9.1 | 7.9.2
                    P The question stated | Primo movet quaestionem | 7.9.2 | 7.9.2
                    P Solution to the question: true reason per se, any reason by accident | solvit propositam quaestionem | 7.9.3 | 7.9.3 | vel secundum accidens
                  P Those who abide by reason with blame: the obstinate | Secundo ostendit, quomodo aliqui rationi vituperabiliter immanent | 7.9.1 | 7.9.6 | sunt autem quidam immansivi
                    P Who the obstinate are | Et primo ostendit qui sint | 7.9.6 | 7.9.6
                    P The obstinate compared with the continent | secundo quomodo se habeant ad continentem | 7.9.6 | 7.9.7 | qui simile quidem
                      P The likeness of the obstinate to the continent | Et dicit quod tales videntur aliquid simile habere continenti | 7.9.7 | 7.9.7
                      P The difference of the obstinate from the continent | ostendit differentiam | 7.9.8 | 7.9.8 | sunt autem alteri
                    P The obstinate compared with the incontinent | tertio quomodo se habeant ad incontinentem | 7.9.6 | 7.9.10 | sunt autem ischirognomones
                  P Those who depart from reason with praise | tertio quomodo aliqui laudabiliter a ratione egrediuntur | 7.9.1 | 7.9.11 | sunt autem quidam
                P Continence in relation to the common notion of virtue: being in the mean | Secundo ostendit, quomodo se habeat ad communem rationem virtutis quae consistit in hoc quod est in medio esse | 7.9.1 | 7.9.12 | quia autem est aliquis
                  P Continence as a mean, like temperance | Primo manifestat continentiam in medio esse, sicut et temperantiam | 7.9.12 | 7.9.12
                    P The extremes of which continence is the mean | Primo ostendit quorum continentia sit medium | 7.9.12 | 7.9.12
                    P The goodness of the mean and the badness of both extremes | ostendit, qualiter se habeant ad bonitatem et malitiam | 7.9.14 | 7.9.14 | oportet autem, si quidem
                    P Why incontinence alone seems contrary to continence | respondet tacitae quaestioni | 7.9.15 | 7.9.15 | sed propter alterum
                  P Continence sometimes called temperance by likeness | Secundo, ostendit quod quandoque continentia propter similitudinem temperantia nominatur | 7.9.12 | 7.9.17 | quia autem secundum similitudinem
                    P Continence compared with temperance | Et primo comparat secundum hoc continentiam temperantiae | 7.9.17 | 7.9.17
                      P Statement: continence sometimes named temperance by likeness | Primo proponit quod intendit | 7.9.17 | 7.9.17
                      P Wherein the likeness of continence and temperance lies | ostendit in quo sit similitudo | 7.9.18 | 7.9.18 | et enim continens
                      P The differences of continence and temperance | ponit duas differentias | 7.9.19 | 7.9.19 | sed hic quidem
                        A First difference | Quarum prima est | 7.9.19 | 7.9.19
                        A Second difference | Secunda differentia est quam ponit ibi, et hic quidem | 7.9.19 | 7.9.19 | et hic quidem
                    P Incontinence compared with intemperance | Secundo incontinentiam intemperantiae | 7.9.17 | 7.9.20 | similes autem
              B Whether the prudent can be incontinent: solution to the second difficulty | Secundo ostendit, utrum prudens possit esse incontinens | 7.9.1 | 7.10.1 | neque simul prudentem
                P Proof that the prudent cannot be incontinent | Primo ostendit quod prudentem non contingit esse incontinentem | 7.10.1 | 7.10.1
                  P Statement: the same man cannot be at once prudent and incontinent | Primo proponit quod intendit | 7.10.1 | 7.10.1
                  P Proof that the same man cannot be at once prudent and incontinent | probat propositum duabus rationibus | 7.10.2 | 7.10.2 | simul enim
                    A First argument | Quarum prima est | 7.10.2 | 7.10.2
                    A Second argument | Secundam rationem ponit ibi: adhuc non in scire | 7.10.3 | 7.10.3 | adhuc non in scire
                  P Why the prudent sometimes seem incontinent: the clever taken for prudent | assignat rationem, quare quandoque videantur prudentes esse incontinentes | 7.10.4 | 7.10.4 | dynum autem
                P How the incontinent stands to prudence | secundo ostendit quomodo se habeat incontinens ad prudentiam | 7.10.1 | 7.10.5 | et secundum quidem rationem
                  P The incontinent compared with the prudent | Primo comparat incontinentem prudenti | 7.10.5 | 7.10.5
                    P The comparison of the incontinent with the prudent | primo ponit comparationem | 7.10.5 | 7.10.5
                      P The comparison stated | Circa primum duo facit. Primo ponit comparationem | 7.10.5 | 7.10.5
                        P Statement: the incontinent near the prudent in reason, unlike him in choice | Primo proponit quod intendit | 7.10.5 | 7.10.5
                        P How they are near in reason | manifestat qualiter sint propinqui secundum rationem | 7.10.6 | 7.10.6 | neque utique
                        P How they differ in choice | manifestat quod dixerat de differentia secundum electionem | 7.10.7 | 7.10.7 | et volens quidem
                      P Corollary: the incontinent as half bad | Secundo infert corollarium ex dictis | 7.10.5 | 7.10.8 | quare semimalus
                    P A likeness: the city that has good laws and does not use them | secundo adhibet similitudinem | 7.10.5 | 7.10.10 | et assimulatur utique
                      P The likeness proposed | Primo proponit similitudinem | 7.10.10 | 7.10.10
                      P The likeness made plain | manifestat quod dixerat | 7.10.11 | 7.10.11 | est autem incontinentia
                  P The incontinent compared with one another | Secundo comparat incontinentes adinvicem | 7.10.5 | 7.10.12 | sanabilior autem
                    A First difference | Primo enim dicit, quod inter incontinentias illa est sanabilior | 7.10.12 | 7.10.12
                    A Second difference | comparat incontinentes secundum aliam differentiam | 7.10.13 | 7.10.13 | et per consuetudinem
    B Pleasure and sorrow, the matter of continence and incontinence | Secundo de delectatione et tristitia quae sunt earum materia | 7.1.1 | 7.11.1 | de delectatione autem et tristitia
      P The consideration of pleasure and sorrow as belonging to the present intention | Et primo ostendit quod haec consideratio pertinet ad praesentem intentionem | 7.11.1 | 7.11.1
        P Statement: pleasure and sorrow as belonging to the political philosopher | Primo proponit quod intendit | 7.11.1 | 7.11.1
        P Proof that pleasure and sorrow belong to the political philosopher | probat propositum tribus rationibus | 7.11.2 | 7.11.2 | iste enim finis
          A First argument | Quarum prima est | 7.11.2 | 7.11.2
          A Second argument | Secundam rationem ponit ibi: adhuc autem | 7.11.3 | 7.11.3 | adhuc autem
          A Third argument | Tertiam rationem ponit ibi, et felicitatem | 7.11.4 | 7.11.4 | et felicitatem
      B The determination of pleasure and sorrow | Secundo, exequitur propositum | 7.11.1 | 7.11.5 | his quidem igitur
        B Pleasure and sorrow in common | Et primo determinat de eis in communi | 7.11.5 | 7.11.5
          B The opinions of those who attack pleasure | Primo prosequitur opiniones impugnantium delectationem | 7.11.5 | 7.11.5
            P The opinions stated | Primo proponit opiniones impugnantium delectationes | 7.11.5 | 7.11.5
              A First opinion | Quibusdam enim videbatur, quod nulla delectatio esset bona | 7.11.5 | 7.11.5
              A Second opinion | Alii autem dixerunt, quod delectationes quaedam sunt bonae, sed multae sunt pravae | 7.11.5 | 7.11.5
              A Third opinion | Tertii autem dixerunt | 7.11.5 | 7.11.5
            B The arguments for the opinions | Secundo inducit rationes eorum | 7.11.5 | 7.11.6 | totaliter quidem igitur
              P Arguments for the first opinion: that no pleasure is good | Et primo ad primam | 7.11.6 | 7.11.6
                A First argument | Circa primum ponit sex rationes. Quarum prima | 7.11.6 | 7.11.6
                A Second argument | Secundam rationem ponit ibi adhuc temperatus | 7.11.7 | 7.11.7 | adhuc temperatus
                A Third argument | Tertiam rationem ponit ibi, adhuc prudens | 7.11.8 | 7.11.8 | adhuc prudens
                A Fourth argument | Quartam rationem ponit ibi, adhuc impedimentum | 7.11.9 | 7.11.9 | adhuc impedimentum
                A Fifth argument | Quintam rationem ponit ibi, adhuc ars | 7.11.10 | 7.11.10 | adhuc ars
                A Sixth argument | Sextam rationem ponit ibi, adhuc pueri | 7.11.11 | 7.11.11 | adhuc pueri
              P Argument for the second opinion: that not every pleasure is good | secundo ad secundam | 7.11.6 | 7.11.12 | huius autem
              P Argument for the third opinion: that no pleasure is the best | tertio ad tertiam | 7.11.6 | 7.11.13 | quod autem non optimum
            B Solution to the arguments of those who attack pleasure | Tertio solvit | 7.11.5 | 7.12.1 | quoniam autem non accidit
              P Statement: the arguments prove neither that pleasure is not good nor that it is not the best | Et primo proponit quod intendit | 7.12.1 | 7.12.1
              P The arguments solved | solvit praedictas rationes | 7.12.2 | 7.12.2 | primum quidem
                P Distinctions by which it may be known how pleasure is good or not good | Et primo praemittit quasdam distinctiones per quas potest sciri qualiter delectatio sit bona vel non bona | 7.12.2 | 7.12.2
                  P First distinction: the good _simpliciter_ and the good for someone | Dicit ergo primo, quod bonum dupliciter dicitur | 7.12.2 | 7.12.2
                    A First kind | Quarum quaedam sunt bonae simpliciter | 7.12.3 | 7.12.3
                    A Second kind | Quaedam autem delectationes simpliciter quidem videntur pravae | 7.12.3 | 7.12.3
                    A Third kind | Tertio autem gradu | 7.12.3 | 7.12.3
                    A Fourth kind | Quarto autem gradu | 7.12.3 | 7.12.3
                  P Second distinction: the good as operation and as habit | Secundam distinctionem ponit ibi: adhuc quia boni | 7.12.4 | 7.12.4 | adhuc quia boni
                P Solution to the arguments brought | Secundo solvit rationes inductas | 7.12.2 | 7.12.8 | adhuc non necessarium | the first argument for the first opinion is solved inside the first part here (7.12.10), as 7.12.13 notes
                  P Solution to the argument for the third opinion | Et primo solvit rationem inductam ad tertiam opinionem | 7.12.8 | 7.12.8
                  P Solution to the argument for the second opinion | Secundo rationem inductam ad secundam | 7.12.8 | 7.12.12 | esse autem pravas
                  P Solution to the arguments for the first opinion | Tertio rationes quae sunt inductae ad primam | 7.12.8 | 7.12.13 | impedit autem
                    P Solution to the fourth argument | Unde primo solvit quartam | 7.12.13 | 7.12.13
                    P Solution to the fifth argument | Secundo quintam | 7.12.13 | 7.12.14 | artis autem non esse
                    P Solution to the second, third, and sixth arguments | Tertio simul secundam, tertiam et sextam | 7.12.13 | 7.12.15 | temperatum autem fugere
          B The contrary truth: pleasure as a good, and some pleasure as the best | Secundo determinat contrariam veritatem | 7.11.5 | 7.13.1 | sed tamen quoniam et tristitia malum
            P The truth shown by direct arguments | Et primo per rationes ostensivas | 7.13.1 | 7.13.1
              P Pleasure as a good | Primo ostendit, quod delectatio sit bonum | 7.13.1 | 7.13.1
                P The argument from the evil of sorrow | Primo ponit rationem | 7.13.1 | 7.13.1
                P Exclusion of Speusippus's answer | Secundo excludit quamdam responsionem | 7.13.1 | 7.13.3 | ut enim Speusippus
              P Some pleasure as the best | Secundo, quod aliqua delectatio sit optimum | 7.13.1 | 7.13.7 | optimum autem nihil prohibet
                P Proof that some pleasure is the best | Et primo ostendit propositum | 7.13.7 | 7.13.7 | | two arguments made parts, not listed members, because Aquinas divides both
                  P First argument: from happiness as unimpeded operation | Primum ostendit duabus rationibus | 7.13.7 | 7.13.7
                    P The argument stated | Primo ponit rationem | 7.13.7 | 7.13.7
                      P Exclusion of a contrary argument: that some pleasures are bad | Primo excludit quandam rationem contrariam | 7.13.7 | 7.13.7
                      P The argument from unimpeded operation | inducit rationem ad propositum | 7.13.8 | 7.13.8 | forte autem necessarium
                    P The argument made plain by signs | Secundo manifestat quod dixerat per quaedam signa, inferendo quaedam corollaria ex dictis | 7.13.7 | 7.13.9 | et propter hoc omnes
                      A First corollary | Quorum primum est | 7.13.9 | 7.13.9
                      A Second corollary | Ex hoc autem concludit ulterius ibi: propter quod indiget | 7.13.10 | 7.13.10 | propter quod indiget
                      A Third corollary | Tertium corollarium infert ibi, propter indigere autem | 7.13.11 | 7.13.11 | propter indigere autem
                  P Second argument: from the sign that all pursue pleasure | quarum secunda incipit ibi | 7.13.7 | 7.13.12 | et persequi autem omnia
                    P The sign stated | Unde primo ponit ipsum | 7.13.12 | 7.13.12
                    P Exclusion of an apparent contrary: that not all seek the same pleasure | excludit quiddam quod possit reputari contrarium | 7.13.13 | 7.13.13 | sed quia non eadem
                      A First argument | Primo quidem, quia non est eadem natura et habitus optimus omnium | 7.13.13 | 7.13.13
                      A Second argument | Secundam rationem ponit ibi, forte autem | 7.13.14 | 7.13.14 | forte autem
                P The cause of the error: bodily pleasures taking to themselves the name of pleasure | Secundo assignat causam erroris | 7.13.7 | 7.13.15 | sed et assumpserunt
            P The truth shown by reduction to absurdity | Secundo ducendo ad inconveniens | 7.13.1 | 7.13.16 | manifestum autem et quoniam
              A First absurdity | Ducit autem ad tria inconvenientia. Quorum primum est | 7.13.16 | 7.13.16
              A Second absurdity | Secundo ibi: sed et triste | 7.13.17 | 7.13.17 | sed et triste
              A Third absurdity | ducit ad tertium inconveniens | 7.13.18 | 7.13.18 | neque utique
        B Bodily pleasures in particular | Secundo specialiter determinat de corporalibus delectationibus | 7.11.5 | 7.14.1 | de corporalibus autem utique
          P Statement: bodily pleasures as not choiceworthy like those good by nature | Primo proponit intentum | 7.14.1 | 7.14.1
          P The difficulty why the sorrows contrary to bodily pleasures are bad | Secundo movet dubitationem | 7.14.1 | 7.14.2 | propter quid igitur
            P The difficulty stated | Et primo proponit dubitationem | 7.14.2 | 7.14.2
            P Solution to the difficulty | secundo solvit eam | 7.14.2 | 7.14.3 | vel sic bonae
              A First solution | solvit obiectionem dupliciter. Primo enim dicit | 7.14.3 | 7.14.3
              A Second solution | Secundam solutionem ponit ibi, vel usque ad hoc | 7.14.4 | 7.14.4 | vel usque ad hoc
            P The cause of the falsity in the objection | Tertio assignat causam dictorum | 7.14.2 | 7.14.7 | quia autem non solum oportet
              P The intention: to give the cause of the falsity | Et primo dicit de quo est intentio | 7.14.7 | 7.14.7
              P The cause given | Secundo exequitur propositum | 7.14.7 | 7.14.8 | primum quidem utique
                P Why bodily pleasures seem more desirable | Et primo assignat rationem quare delectationes corporales videantur magis appetibiles | 7.14.8 | 7.14.8 | | two reasons made parts, not listed members, because Aquinas divides both
                  P First reason: bodily pleasure as medicine against sorrow | Circa primum assignat duas rationes | 7.14.8 | 7.14.8
                    P Why bodily pleasures seem more desirable: they expel sorrow | Circa primum duo facit. Primo assignat rationem quare delectationes corporales videantur magis appetibiles | 7.14.8 | 7.14.8
                    P Why pleasures do not seem good universally | Secundo assignat rationem quare delectationes non videantur bonae universaliter | 7.14.8 | 7.14.10 | et non studiosum utique
                  P Second reason: bodily pleasures as sought by those who cannot enjoy others | Quarum secunda ponitur ibi | 7.14.8 | 7.14.13 | adhuc persecutae sunt
                    P The reason stated | Primo ponit rationem | 7.14.13 | 7.14.13
                    P Why all men need some pleasure to be refreshed | Secundo manifestat quiddam quod supposuerat | 7.14.13 | 7.14.14 | etenim multis
                      P The need of pleasure in common, as to all | Et primo assignat huiusmodi rationem communiter quantum ad omnes | 7.14.14 | 7.14.14
                      P The need of pleasure in the young | secundo quantum ad iuvenes | 7.14.14 | 7.14.16 | similiter autem
                      P The need of pleasure in the melancholic | Tertio quantum ad melancholicos | 7.14.14 | 7.14.17 | melancholici autem
                P Why the other pleasures are more desirable in truth | Secundo assignat rationem quare aliae sint magis appetibiles secundum rei veritatem | 7.14.8 | 7.14.18 | quae autem sine tristitia
          P The cause of two things that happen about human pleasures | Tertio assignat causam quorumdam, quae accidunt circa delectationes | 7.14.1 | 7.14.19 | non semper autem
            P Why nothing is always pleasant to man | Quorum unum est quod nihil idem est semper delectabile homini | 7.14.19 | 7.14.19
            P Why change is most pleasant to men | assignat causam secundi accidentis circa delectationes | 7.14.21 | 7.14.21 | transmutatio autem
  B Friendship, an effect of virtue | Secundo de amicitia, quae est quidam effectus virtutis | 7.1.1 | 8.1.1 | post haec autem de amicitia
    B Preface to the treatise on friendship | Et primo prooemialiter dicit de quo est intentio | 8.1.1 | 8.1.1
      P Friendship as belonging to the consideration of moral science | Primo ostendit, quod ad moralem pertinet de amicitia tractare | 8.1.1 | 8.1.1
        A First argument | Et prima ratio quare de amicitia sit tractandum | 8.1.1 | 8.1.1
        A Second argument | Secundam rationem ponit ibi: adhuc maxime | 8.1.2 | 8.1.2 | adhuc maxime
        A Third argument | Tertiam rationem ponit ibi, naturaque inesse videtur | 8.1.4 | 8.1.4 | naturaque inesse videtur
        A Fourth argument | Quartam rationem ponit ibi, videtur autem et civitates | 8.1.5 | 8.1.5 | videtur autem et civitates
        A Fifth argument | Quintam rationem ponit ibi, et amicis quidem | 8.1.6 | 8.1.6 | et amicis quidem
        A Sixth argument | Sextam rationem ponit ibi, non solum autem | 8.1.7 | 8.1.7 | non solum autem
      P The things to be treated about friendship | Secundo ostendit quae sint circa amicitiam tractanda | 8.1.1 | 8.1.8 | dubitantur autem de ipsa
        P The doubt whether friendship is of like or of contrary | Et primo praemittit quamdam dubitationem, quae circa amicitiam apparet | 8.1.8 | 8.1.8
          P Opinions on the doubt in human things | Primo ponit diversas opiniones quorumdam in rebus humanis circa amicitiam | 8.1.8 | 8.1.8
          P Opinions on the doubt in natural things | Secundo in rebus naturalibus | 8.1.8 | 8.1.9 | et de his ipsis
        P The doubts about friendship to be determined: the human, not the natural | Secundo ostendit quales dubitationes sint circa amicitiam determinandae | 8.1.8 | 8.1.11 | naturalia quidem igitur
        P Refutation of the error that friendship has only one species | tertio excludit quorundam errorem | 8.1.8 | 8.1.12 | unam quidem enim
    B The treatment of friendship | Secundo incipit de amicitia tractare | 8.1.1 | 8.2.1 | forte autem utique
      B What friendship is | Et primo ostendit quid sit amicitia | 8.2.1 | 8.2.1
        P The four parts of the definition of friendship | Primo investigat quatuor partes definitionis amicitiae | 8.2.1 | 8.2.1
          P The part of the definition on the side of the object: the lovable | Primo autem investigat particulam quae est ex parte obiecti | 8.2.1 | 8.2.1
            P The object of friendship: the good, the pleasant, and the useful | Primo determinat obiectum amicitiae | 8.2.1 | 8.2.1
            P The doubt whether men love the good _simpliciter_ or the good for themselves | Secundo movet dubitationem | 8.2.1 | 8.2.3 | utrum igitur
            P Solution to the doubt whether men love the good _simpliciter_ or the good for themselves | Tertio solvit | 8.2.1 | 8.2.4 | videtur autem
              P The solution: each loves what is good for himself | Et primo ponit solutionem | 8.2.4 | 8.2.4
              P An objection: each loves what seems good to himself | Secundo ibi: amat autem et cetera, obiicit in contrarium | 8.2.5 | 8.2.5 | amat autem
              P Solution to the objection | Tertio ibi: differt autem et cetera, solvit | 8.2.6 | 8.2.6 | differt autem
          P The part of the definition on the quality of loving: goodwill | Secunda particula pertinet ad qualitatem amationis | 8.2.7 | 8.2.7 | tribus autem entibus
            A First way | Primo quidem, quia in tali amatione non potest esse redamatio | 8.2.7 | 8.2.7
            A Second way | Secundo, quia non sic amamus inanimata | 8.2.7 | 8.2.7
          P The part of the definition on the return of love | Tertia particula pertinet ad vicissitudinem amandi | 8.2.9 | 8.2.9 | volentes autem
          P The part of the definition on the condition of mutual love: that it be not hidden | Quarta particula sumitur secundum conditionem mutui amoris | 8.2.10 | 8.2.10 | vel apponendum
        P The definition of friendship concluded | Secundo concludit amicitiae diffinitionem | 8.2.1 | 8.2.11 | oportet igitur
      B The species of friendship | Secundo distinguit species eius | 8.2.1 | 8.3.1 | differunt autem haec ad invicem
        B The species of friendship distinguished | Et primo distinguit species amicitiae | 8.3.1 | 8.3.1
          B The species of friendship between equal persons | Primo distinguit species amicitiae, quae in aequalitate personarum salvatur | 8.3.1 | 8.3.1
            B The species between equals distinguished | Circa primum duo facit. Primo distinguit amicitiae species | 8.3.1 | 8.3.1
              B The three species in themselves | Circa primum tria facit. Primo distinguit amicitiae species | 8.3.1 | 8.3.1
                P The distinction of the three species by the three lovables | Primo ponit specierum distinctionem | 8.3.1 | 8.3.2
                P The three species each determined | Secundo determinat de singulis speciebus | 8.3.1 | 8.3.4 | qui quidem igitur
                  P The friendships of the useful and of the pleasant | Primo determinat de amicitia utilis et de ea quae est delectabilis | 8.3.4 | 8.3.4
                    P The friendships of the useful and of the pleasant as imperfect | Primo ostendit quales sint amicitiae species imperfectae | 8.3.4 | 8.3.5
                      P The friendships of the useful and of the pleasant as friendships by accident | Primo ostendit amicitias utilis et delectabilis esse amicitias per accidens | 8.3.4 | 8.3.5
                      P The friendships of the useful and of the pleasant as easily dissolved | Secundo ostendit, quod sunt facile dissolubiles | 8.3.4 | 8.3.6 | facile solubiles utique
                    P The persons to whom the friendships of the useful and of the pleasant belong | secundo ostendit quibus competunt | 8.3.4 | 8.3.7 | maxime autem in senibus
                      P The persons to whom the friendship of the useful belongs | Et primo ostendit quibus competat amicitia utilis | 8.3.7 | 8.3.7
                        A First kind | Ponit autem primo tria genera hominum quibus competit amicitia utilis | 8.3.7 | 8.3.7
                        A Second kind | Secundo ibi: et eorum qui in adolescentia | 8.3.8 | 8.3.8 | et eorum qui in adolescentia
                        A Third kind | Tertio ibi, in has autem | 8.3.9 | 8.3.9 | in has autem
                      P The persons to whom the friendship of the pleasant belongs | Secundo quibus competat amicitia delectabilis | 8.3.7 | 8.3.10 | iuvenum autem amicitia
                        P The friendship of the pleasant as belonging to the young | Primo ostendit quibus competat huiusmodi amicitia | 8.3.10 | 8.3.10
                        P The friendships of the young as easily changed | Secundo ibi: aetate autem et cetera, ostendit horum amicitias esse facile mutabiles dupliciter | 8.3.11 | 8.3.11 | aetate autem
                          P Change on the side of the pleasant things | Primo quidem ex parte delectabilium | 8.3.11 | 8.3.11
                          P Change on the side of the lovers | Secundo ibi: et amativi autem et cetera, ostendit idem ex parte amantium | 8.3.12 | 8.3.12 | et amativi autem
                  P The friendship of the good, perfect friendship | Secundo determinat de amicitia honesti | 8.3.4 | 8.3.13 | perfecta autem est bonorum
                    P Statement that the friendship of the good is perfect | Et primo proponit huiusmodi amicitiam esse perfectam | 8.3.13 | 8.3.13
                    P Proof from the conditions of the friendship of the good | Secundo ibi: isti enim bona et cetera, probat quod dixerat, ostendendo conditiones huius amicitiae | 8.3.14 | 8.3.14 | isti enim bona
                      P The friendship of the good as per se, not by accident | Et primo ostendit quod huiusmodi amicitia est per se et non per accidens | 8.3.14 | 8.3.14
                        P The friendship of the good as per se | Primo ostendit praedictam amicitiam esse per se et non per accidens | 8.3.14 | 8.3.14
                        P The friendship of the good as greatest | Secundo ibi, volentes autem bona et cetera, ex hoc concludit quod talis amicitia sit maxima | 8.3.15 | 8.3.15 | volentes autem bona
                        P The friendship of the good as lasting | Tertio ibi, permanet igitur et cetera, concludit ulterius | 8.3.16 | 8.3.16 | permanet igitur
                      P The friendship of the good as lacking nothing | Secundo ostendit quod nihil ei deest | 8.3.14 | 8.3.17 | et est uterque simpliciter bonus
                        P The friendship of the good as containing what is in the other friendships | Primo ostendit quod haec amicitia comprehendit in se ea quae sunt in aliis amicitiis | 8.3.17 | 8.3.17
                        P The friendship of the good as therefore lasting | Secundo ibi: talis autem amicitia et cetera, concludit iterum quod talis amicitia rationabiliter est diu permansiva | 8.3.18 | 8.3.18 | talis autem amicitia
                        P The friendship of the good as therefore greatest | Tertio ibi: maxime itaque et cetera, concludit iterum hanc amicitiam esse maximam | 8.3.19 | 8.3.19 | maxime itaque
                      P The friendship of the good as rare | Tertio quod est rara | 8.3.14 | 8.3.20 | raras autem verisimile
                        P Proof that the friendship of the good is rare | Primo ostendit propositum duabus rationibus | 8.3.20 | 8.3.20
                          A First argument | Quarum prima est, quia haec amicitia est virtuosorum | 8.3.20 | 8.3.20
                          A Second argument | Secundam rationem ponit ibi, adhuc autem | 8.3.21 | 8.3.21 | adhuc autem
                        P Objection excluded: those who seem quickly made friends | Secundo ibi: qui autem cito et cetera, excludit obiectionem | 8.3.22 | 8.3.22 | qui autem cito
                        P Summary: the friendship of the good as perfect | Tertio ibi: haec quidem igitur et cetera, epilogando concludit quod praedicta amicitia est perfecta | 8.3.23 | 8.3.23 | haec quidem igitur
                  P The other friendships compared with perfect friendship | Tertio comparat alias amicitias ad istam | 8.3.4 | 8.4.1 | quae autem propter delectabile
                    P Likeness of the other friendships to perfect friendship | Primo ostendit in quo aliae amicitiae sint similes perfectae | 8.4.1 | 8.4.1
                      P Likeness in the cause of loving | Primo ostendit similitudinem aliarum amicitiarum ad perfectam quantum ad causam amandi | 8.4.1 | 8.4.1
                      P Likeness in lastingness | Secundo ibi, maxime autem et cetera, ostendit similitudinem quantum ad permanentiam amicitiae | 8.4.2 | 8.4.2 | maxime autem
                        P How the friendships of the useful and of the pleasant last | primo ostendit quomodo etiam amicitiae utilis et delectabilis sint permansivae | 8.4.2 | 8.4.2
                          P The modes in which the friendships of the useful and of the pleasant last | primo ponit duos modos quibus praedictae duae amicitiae sunt permanentes | 8.4.2 | 8.4.2
                            A First mode | Primo ergo ponit primum modum permanentiae | 8.4.2 | 8.4.2
                            A Second mode | Secundum modum permanentiae ponit ibi: multi autem rursus | 8.4.4 | 8.4.4 | multi autem rursus
                          P The mode in which the friendships of the useful and of the pleasant fail to last | secundo ponit modum in quo deficiunt a permanentia | 8.4.2 | 8.4.5 | qui autem non delectabile
                        P Which of the friendships of the useful and of the pleasant lasts longer | secundo quae earum sit permanentior | 8.4.2 | 8.4.6 | qui autem propter utile
                    P Differences of the other friendships from perfect friendship | Secundo in quo ab ea differant | 8.4.1 | 8.4.7 | propter delectationem quidem igitur
                      A First difference | ponit duas differentias duarum amicitiarum ad perfectam. Primo ergo concludit ex praemissis | 8.4.7 | 8.4.7
                      A Second difference | Secundam differentiam ponit ibi, et sola autem | 8.4.8 | 8.4.8 | et sola autem
                    P Summary on the species of friendship | tertio epilogat quae dicta sunt | 8.4.1 | 8.4.10 | species autem amicitiae
              B The three species compared with the act of friendship | Secundo determinat de eis per comparationem ad actum | 8.3.1 | 8.5.1 | quemadmodum autem in virtutibus
                P Friendship by habit and by act | Et circa hoc duo facit. Primo distinguit amicitiam per habitum et actum | 8.5.1 | 8.5.1
                  P The distinction of friendship by habit and act | Circa primum tria facit. Primo distinguit amicitiam per habitum et actum | 8.5.1 | 8.5.1
                  P Friendship lost for lack of its act | secundo ostendit quomodo quidam privantur amicitia propter defectum actus | 8.5.1 | 8.5.2 | si autem diuturna
                    P Loss of friendship for lack of its act, in three kinds of men | Et primo ostendit propositum | 8.5.2 | 8.5.2
                      A First kind | Primo quidem circa eos, qui diu abinvicem separantur | 8.5.2 | 8.5.2
                      A Second kind | Secundo ibi: non videntur autem et cetera, ostendit idem circa senes et severos | 8.5.3 | 8.5.3 | non videntur autem
                      A Third kind | Tertio ibi: qui autem recipiunt et cetera, ostendit idem circa tertium genus hominum | 8.5.4 | 8.5.4 | qui autem recipiunt
                    P Proof that living together is the proper act of friendship | Secundo probat quod supposuerat, ibi, nihil enim sic est | 8.5.2 | 8.5.5 | nihil enim sic est
                  P The friendship of the good as greatest by reason of the act of friendship | tertio ostendit amicitiam bonorum esse maximam ex ratione ipsius actus amicitiae | 8.5.1 | 8.5.6 | maxime quidem igitur
                P Proof that friendship is said by habit as well as by act | Secundo probat quod supposuerat, ibi, assimilatur autem amatio | 8.5.1 | 8.5.7 | assimilatur autem amatio
                  P Statement: love as a passion, friendship as a habit | Primo proponit quod intendit | 8.5.7 | 8.5.7
                  P Proof that friendship is a habit | Secundo ibi: amatio enim et cetera, probat propositum duabus rationibus | 8.5.8 | 8.5.8 | amatio enim
                    A First argument | Quarum prima est quia amatio simplex potest etiam ad inanimata esse | 8.5.8 | 8.5.8
                    A Second argument | Secundam rationem ponit ibi: et bona volunt | 8.5.9 | 8.5.9 | et bona volunt
                  P Reply to a tacit objection: the friend loved for his own sake as good for the lover | Tertio ibi: et amantes amicum et cetera, respondet cuidam tacitae obiectioni | 8.5.10 | 8.5.10 | et amantes amicum
              B The three species compared with the subject, the friends themselves | Tertio per comparationem ad subiectum | 8.3.1 | 8.6.1 | in severis autem et senibus
                P Fitness and unfitness of some men for friendship | Primo enim agit de aptitudine et ineptitudine quorumdam ad amicitiam | 8.6.1 | 8.6.1
                P The number of friends | Secundo agit de multitudine amicorum | 8.6.1 | 8.6.3 | multis autem esse
                  P Proof that there are not many friends in perfect friendship | Primo enim ostendit, quod secundum perfectam amicitiam, quae est bonorum, non contingit habere multos amicos | 8.6.3 | 8.6.3
                    A First argument | Quarum prima est, quia cum talis amicitia sit perfecta et maxima | 8.6.3 | 8.6.3
                    A Second argument | Secundam rationem ponit ibi: multos autem | 8.6.4 | 8.6.4 | multos autem
                    A Third argument | Tertiam rationem ponit ibi, oportet autem | 8.6.5 | 8.6.5 | oportet autem
                  P Many friends in the friendships of the useful and of the pleasant | Secundo ostendit quod hoc contingit in aliis duabus amicitiis | 8.6.3 | 8.6.6 | propter utile autem
                    A First reason | Primo quidem, quia multi inveniuntur tales | 8.6.6 | 8.6.6
                    A Second reason | Secundo, quia non requiritur experientia longi temporis | 8.6.6 | 8.6.6
                  P The friends of the useful and of the pleasant compared | Tertio comparat utrosque amicos ad invicem | 8.6.3 | 8.6.7 | horum autem magis
                    P Statement: the friendship of the pleasant as more friendship than that of the useful | Et primo proponit quod intendit | 8.6.7 | 8.6.7
                    P Proof that the friendship of the pleasant is more friendship | Secundo ibi: magis enim in his et cetera, probat propositum duabus rationibus | 8.6.8 | 8.6.8 | magis enim in his
                      A First argument | Quarum prima est quia in amicitia delectabilis amici magis se liberaliter amant | 8.6.8 | 8.6.8
                      A Second argument | Secundam rationem ponit ibi: et beati autem | 8.6.9 | 8.6.9 | et beati autem
                    P Corollary: friends in virtue as pleasant to one another | Tertio ibi: propter quod amicos et cetera, infert quoddam corollarium ex dictis | 8.6.10 | 8.6.10 | propter quod amicos
                P The friends of men in power as divided | tertio de distinctione eorum | 8.6.1 | 8.6.11 | qui autem in potestatibus
                  P Statement: men in power have some friends useful, others pleasant | Primo proponit quod intendit | 8.6.11 | 8.6.11
                  P Proof that the friends of men in power are divided | Secundo ibi: neque enim delectabiles et cetera, probat propositum | 8.6.12 | 8.6.12 | neque enim delectabiles
                  P Reply to an objection: the virtuous man as both pleasant and useful | Tertio ibi: delectabilis autem et cetera, respondet cuidam obiectioni | 8.6.13 | 8.6.13 | delectabilis autem
            B The species between equals as consisting in equality | Secundo ostendit eas in aequalitate existere | 8.3.1 | 8.6.15 | sunt autem igitur dictae amicitiae
              P Proof that the species between equals consist in equality | Primo ostendit propositum | 8.6.15 | 8.6.15
              P The two lesser species as less friendships than perfect friendship | Secundo ibi: quoniam autem et cetera, ostendit quomodo duae species se habeant ad rationem amicitiae | 8.6.16 | 8.6.16 | quoniam autem
          B The species of friendship between unequal persons | Secundo distinguit species amicitiae, quae est inter inaequales personas | 8.3.1 | 8.7.1 | altera est autem amicitiae species
            B What belongs in common to the distinction of friendships between unequals | Primo determinat ea quae in communi pertinent ad talium amicitiarum distinctionem | 8.7.1 | 8.7.1
              P Friendships of the one who exceeds with the one exceeded | Primo agit de amicitiis superexcedentis ad superexcessum | 8.7.1 | 8.7.2
                P This genus of friendship distinguished from the preceding friendships | Primo distinguit huiusmodi amicitiae genus a praecedentibus amicitiis | 8.7.1 | 8.7.2
                P These friendships distinguished from one another | Secundo distinguit huiusmodi amicitias abinvicem | 8.7.1 | 8.7.3 | differunt autem
                  P Statement that these friendships differ in species | Et primo proponit quod intendit | 8.7.3 | 8.7.3
                    A First difference | Unam quidem secundum diversas relationes superabundantiae | 8.7.3 | 8.7.3
                    A Second difference | Alia vero differentia est secundum diversam relationem excedentis et excessi | 8.7.3 | 8.7.3
                  P Proof that these friendships differ in species | Secundo ibi: altera enim et cetera ostendit propositum duabus rationibus | 8.7.4 | 8.7.4 | altera enim
                    A First argument | Quarum prima est, quia cum amicitia dicatur secundum habitum et secundum actum | 8.7.4 | 8.7.4
                    A Second argument | Secundam rationem ponit ibi: altera autem | 8.7.5 | 8.7.5 | altera autem
                P The conservation of these friendships | Tertio ostendit quomodo huiusmodi amicitiae conservantur | 8.7.1 | 8.7.6 | eadem quidem utique
                  P Conservation by rendering what is due in loving and being loved | Primo ostendit quod conservantur per hoc quod invicem sibi exhibent quae oportet secundum amare et amari | 8.7.6 | 8.7.6
                    P Conservation by rendering to each what is due | Primo ostendit quomodo praedictae amicitiae conservantur per hoc quod sibiinvicem exhibent quae oportet | 8.7.6 | 8.7.6
                    P What is due as rendered by proportion | Secundo ostendit quod ista considerantur secundum analogiam | 8.7.6 | 8.7.7 | analogon autem
                    P Proportion and equality as differently in justice and in friendship | Tertio ostendit quomodo hoc diversimode competat iustitiae et amicitiae | 8.7.6 | 8.7.8 | non similiter autem
                      P The difference: equality last in justice, first in friendship | Et primo ponit differentiam | 8.7.8 | 8.7.8
                      P The difference made plain by a sign | Secundo manifestat per signum | 8.7.8 | 8.7.9 | manifestum autem
                        P The sign: no friendship between men far apart | Primo proponit signum | 8.7.9 | 8.7.9
                        P Examples of the sign | Secundo ibi: manifestissimum autem et cetera, ponit triplex exemplum | 8.7.10 | 8.7.10 | manifestissimum autem
                          A First example | Primum quidem de diis | 8.7.10 | 8.7.10
                          A Second example | Secundum autem exemplum ponit de regibus | 8.7.10 | 8.7.10
                          A Third example | Tertium exemplum ponit de optimis et sapientissimis viris | 8.7.10 | 8.7.10
                        P Reply to a tacit question: how great a distance friendship allows | Tertio ibi: certa quidem et cetera, respondet tacitae quaestioni | 8.7.11 | 8.7.11 | certa quidem
                      P The doubt whether friends wish their friends the greatest goods | Tertio solvit quamdam dubitationem | 8.7.8 | 8.7.12 | et unde dubitatur
                        P The doubt stated | Et primo movet eam | 8.7.12 | 8.7.12
                        P Solution to the doubt whether friends wish their friends the greatest goods | Secundo ibi: si itaque et cetera, solvit praedictam dubitationem, dupliciter | 8.7.13 | 8.7.13 | si itaque
                          A First solution | Primo quidem quia, cum dictum est supra quod amicus vult bona amico eius gratia | 8.7.13 | 8.7.13
                          A Second solution | Secundam solutionem ponit ibi: forte autem | 8.7.14 | 8.7.14 | forte autem
                  P Loving and being loved in relation to friendship | Secundo ostendit quomodo amare et amari se habeant ad amicitiam | 8.7.6 | 8.8.1 | multi autem videntur
                    P Loving as more proper to friendship than being loved | Primo ostendit quod amare magis est proprium amicitiae quam amari | 8.8.1 | 8.8.1
                      P Why some wish more to be loved than to love | Primo ostendit quare aliqui magis volunt amari, quam amare | 8.8.1 | 8.8.1
                        P Statement: many wish more to be loved than to love, from love of honor | Primo proponit quod intendit | 8.8.1 | 8.8.1
                        P The statement proved by a sign: the love of flattery | Secundo ibi, propter quod amatores et cetera, probat quod dixerat per signum | 8.8.2 | 8.8.2 | propter quod amatores
                        P Being loved as near to being honored | Tertio ibi: amari autem et cetera, exponit quiddam quod dixerat | 8.8.3 | 8.8.3 | amari autem
                      P Being loved compared with being honored | Secundo comparat id quod est amari, ei quod est honorari | 8.8.1 | 8.8.4 | non propter seipsum autem
                        P Why some wish to be honored: by accident | Primo ostendit, quare aliqui volunt honorari | 8.8.4 | 8.8.4
                        P Being loved as desired for itself | Secundo ibi: in amari autem et cetera, dicit quod homines gaudent de hoc quod amantur, etiam secundum seipsum | 8.8.6 | 8.8.6 | in amari autem
                        P Conclusion: being loved as better than being honored | Tertio ibi: propter quod videbitur et cetera, concludit propositum | 8.8.7 | 8.8.7 | propter quod videbitur
                      P Loving as more proper to friendship | Tertio ostendit, quod amare magis proprium est amicitiae, quam amari | 8.8.1 | 8.8.8 | videtur autem in amare magis
                    P Friendship conserved by loving according to worth | secundo ostendit, quod per hoc quod est amare secundum dignitatem sive proportionaliter amicitia conservatur | 8.8.1 | 8.8.10 | magis autem amicitia
                      P Friendship as lasting by proportionate loving | Primo ostendit quomodo amicitia sit permansiva secundum hoc quod est amare proportionaliter | 8.8.10 | 8.8.10
                      P The species of friendship compared in lastingness | Secundo comparat quantum ad praedicta diversas amicitiae species | 8.8.10 | 8.8.12 | et maxime quidem eorum
                        P The most lasting friendship: of the virtuous | Et primo ostendit quae amicitia sit maxime permansiva | 8.8.12 | 8.8.12
                        P The least lasting friendship: of the wicked | Secundo ibi: mali autem et cetera, ostendit quae amicitia sit minime permansiva | 8.8.13 | 8.8.13 | mali autem
                        P The friendships of the useful and of the pleasant as midway in lastingness | Tertio ibi: utiles autem et cetera, ostendit quae amicitiae circa hoc medio modo se habeant | 8.8.14 | 8.8.14 | utiles autem
              P Friendships that seem to be between contraries | secundo agit de amicitiis quae videntur esse inter contrarios | 8.7.1 | 8.8.15 | ex contrariis autem
                P The species of friendship in which friendship between contraries occurs | Et primo ostendit in qua specie amicitiae hoc contingat quod videatur esse amicitia inter contraria | 8.8.15 | 8.8.15
                  P Friendship between contraries as chiefly in the friendship of the useful | Primo ostendit quod huiusmodi contrarietas amicorum maxime videtur esse in amicitia utilis | 8.8.15 | 8.8.15
                  P Friendship between contraries in the friendship of the pleasant | Secundo ibi: hic autem utique et cetera, ostendit quomodo hoc etiam possit pertinere ad amicitiam delectabilis | 8.8.16 | 8.8.16 | hic autem utique
                  P Corollary: the lover who claims to be loved as much as he loves | Tertio ibi, propter quod videntur et cetera, infert quoddam corollarium ex dictis | 8.8.17 | 8.8.17 | propter quod videntur
                P How a contrary desires its contrary: by accident | Secundo ostendit quomodo contrarium appetat suum contrarium | 8.8.15 | 8.8.18 | forte autem
            B Distinction of friendships between unequals by their special accounts | Secundo determinat de distinctione harum amicitiarum secundum speciales earum rationes | 8.7.1 | 8.9.1 | videtur autem quemadmodum
              B The species of friendship as following political communities | Primo ostendit quod huiusmodi amicitiarum species consequuntur politicas communicationes | 8.9.1 | 8.9.1
                P Proof that all friendship consists in communication | primo probat primum | 8.9.1 | 8.9.1
                  P All friendship as consisting in communication | Primo ostendit quod amicitia omnis in communicatione consistit | 8.9.1 | 8.9.2
                    A First way | Primo, quidem per rationem | 8.9.2 | 8.9.2
                    A Second way | Secundo ibi, appellant igitur et cetera, ostendit idem ex usu loquendi | 8.9.3 | 8.9.3 | appellant igitur
                    A Third way | Tertio ibi: et proverbium et cetera, probat idem per commune proverbium | 8.9.4 | 8.9.4 | et proverbium
                  P Friendship as differing with the difference of communication | Secundo ostendit quod amicitia secundum diversitatem communicationis diversificatur | 8.9.1 | 8.9.5 | sunt autem fratribus
                    P Friendships as diverse by diverse communications | Primo ostendit diversitatem amicitiarum secundum diversitatem communicationis | 8.9.5 | 8.9.5
                    P The just as diverse by diverse communications | Secundo ibi, differunt autem et cetera, ostendit quod etiam iustitia diversificatur secundum diversas communicationes | 8.9.6 | 8.9.6 | differunt autem
                    P The just as increased with friendship | Tertio ibi: et augmentationem et cetera, ostendit, quomodo iustitia diversificatur secundum differentiam amicitiae | 8.9.7 | 8.9.7 | et augmentationem
                P Proof that all communications are reduced to the political community | secundo secundum | 8.9.1 | 8.9.9 | communicationes autem omnes
                  P All communications as like the political community | Primo ostendit, quod omnes communicationes similitudinem habent cum communicatione politica | 8.9.9 | 8.9.9
                  P All other communications as contained under the political | Secundo ostendit, quod omnes aliae continentur sub politica | 8.9.9 | 8.9.11 | aliae quidem igitur
                    P Other communications as ordered to some particular utility | Primo ostendit, quomodo quaedam aliarum communicationum ordinantur ad aliquam particularem utilitatem | 8.9.11 | 8.9.11
                    P Communications for pleasure as also for some utility | Secundo ibi, quaedam autem et cetera, ostendit, quod etiam communicationes, quae videntur fieri propter delectationem, fiunt propter aliquid utile | 8.9.12 | 8.9.12 | quaedam autem
                    P All these communications as under the political | Tertio ibi: omnes autem et cetera, ostendit ex praemissis quod omnes praedictae communicationes sub politica continentur | 8.9.13 | 8.9.13 | omnes autem
                P Conclusion: friendships distinguished according to the political community | Tertio infert conclusionem | 8.9.1 | 8.9.15 | omnes itaque communicationes
              B The species of friendship distinguished by the political communities | Secundo distinguit amicitiarum species secundum distinctiones politicarum | 8.9.1 | 8.10.1 | politicae autem sunt tres species
                B Division of the species of friendship by the political communities | Primo distinguit amicitiarum species, secundum distinctionem politicae communicationis | 8.10.1 | 8.10.1
                  B The political communities distinguished | Primo distinguit politicas communicationes adinvicem | 8.10.1 | 8.10.1
                    P The species of political community | Primo distinguit species communicationis politicae | 8.10.1 | 8.10.2
                      P The three right polities: kingship, aristocracy, and timocracy | Primo assignat species politicarum | 8.10.1 | 8.10.2
                      P The polities compared | Secundo comparat eas adinvicem | 8.10.1 | 8.10.3 | harum autem
                      P The corruptions of the polities | Tertio ostendit, quomodo corrumpantur | 8.10.1 | 8.10.4 | transgressio autem regni
                        P The corruption of kingship: tyranny | Et primo de corruptione regni | 8.10.4 | 8.10.4
                          P Tyranny as the corruption of kingship, one with it in genus | Primo quidem proponit quod intendit | 8.10.4 | 8.10.4
                          P The difference of tyranny and kingship | Secundo assignat differentiam eorum adinvicem | 8.10.5 | 8.10.5 | | "Circa primum duo facit" in 8.10.4; the second part is announced only at 8.10.5
                        P The corruption of aristocracy: oligarchy | Secundo de corruptione aristocratiae | 8.10.4 | 8.10.7 | ex aristocratia autem
                        P The corruption of timocracy: democracy | Tertio de corruptione timocratiae | 8.10.4 | 8.10.8 | ex timocratia autem
                    P The species of household community in the likeness of the polities | Secundo ad earum similitudinem assignat species communicationis oeconomicae | 8.10.1 | 8.10.10 | similitudines autem
                      P What in households answers to kingship and tyranny | Et primo ostendit quid in his respondeat regno et tyrannidi | 8.10.10 | 8.10.10
                        P Statement: a likeness of the polities in households | Primo proponit quod intendit | 8.10.10 | 8.10.10
                        P What in households answers to kingship and its opposite | Secundo ibi: patris quidem enim et cetera, ostendit quid in huiusmodi respondeat regno. Et eius opposito | 8.10.11 | 8.10.11 | patris quidem enim
                          P What answers to kingship: the rule of father over sons | Et primo quid respondeat regno | 8.10.11 | 8.10.11
                          P What answers to tyranny in households | Secundo ibi: in Persis autem et cetera, ostendit quid respondeat in domibus tyrannidi | 8.10.12 | 8.10.12 | in Persis autem
                            A First mode | Quorum unus est secundum quod apud Persas patres se habent ad filios | 8.10.12 | 8.10.12
                            A Second mode | Secundus autem modus est quo domini se habent ad servos | 8.10.12 | 8.10.12
                      P What in households answers to aristocracy and oligarchy | Secundo quid aristocratiae et oligarchiae | 8.10.10 | 8.10.13 | viri autem et uxoris
                        P What answers to aristocracy: the rule of husband and wife | Primo ostendit quid respondeat aristocratiae | 8.10.13 | 8.10.13
                        P What answers to oligarchy in households | Secundo ibi, omnium autem et cetera, ponit duos modos respondentes oligarchiae | 8.10.14 | 8.10.14 | omnium autem
                          A First mode | Quorum unus est, quando vir vult omnia disponere | 8.10.14 | 8.10.14
                          A Second mode | Alius autem modus est, quando uxores totaliter principantur | 8.10.14 | 8.10.14
                      P What in households answers to timocracy and democracy | Tertio quid timocratiae et democratiae | 8.10.10 | 8.10.15 | timocraticus autem
                        P What answers to timocracy: the rule of brothers | Et primo quid respondeat timocratiae | 8.10.15 | 8.10.15
                        P What answers to democracy: dwellings without a master | Secundo ibi, democratia autem et cetera, ostendit quid respondeat democratiae | 8.10.16 | 8.10.16 | democratia autem
                  B Species of friendship according to each polity | Secundo distinguit, secundum eas, amicitiarum species | 8.10.1 | 8.11.1 | secundum unamquamque autem
                    P Statement: a species of friendship for each polity | Primo proponit quod intendit | 8.11.1 | 8.11.1
                    P The species of friendship according to the polities made plain | Secundo ibi: regi quidem et cetera, manifestat propositum | 8.11.2 | 8.11.2 | regi quidem
                      P Friendship in the right polities | Et primo quidem quantum ad politias rectas | 8.11.2 | 8.11.2
                        P Friendship according to kingship | Primo ostendit qualiter sit amicitia secundum regnum | 8.11.2 | 8.11.2
                          P Friendship between king and subjects | Primo ostendit qualiter sit amicitia inter regem et subditos | 8.11.2 | 8.11.2
                          P Paternal friendship compared with royal friendship | Secundo comparat amicitiam paternam amicitiae regali | 8.11.2 | 8.11.3 | talis autem et paterna
                            P Likeness of paternal friendship to royal | Primo comparat amicitiam paternam regali | 8.11.3 | 8.11.3
                            P Difference of paternal friendship from royal: the greatness of benefits | Secundo ibi: differt autem et cetera, ostendit differentiam utriusque amicitiae | 8.11.4 | 8.11.4 | differt autem
                            P Proof that paternal friendship is like royal | Tertio ibi: et natura enim et cetera, probat, quod dixerat | 8.11.5 | 8.11.5 | et natura enim
                            P Agreement of all these friendships: superiority and the just by worth | Quarto ibi: in superexcessu autem et cetera, ostendit in quo conveniant omnes huiusmodi amicitiae | 8.11.6 | 8.11.6 | in superexcessu autem
                        P Friendship according to aristocracy: of husband and wife | Secundo qualiter secundum aristocratiam | 8.11.2 | 8.11.7 | sed et viri ad uxorem
                        P Friendship according to timocracy: of brothers | Tertio qualiter secundum timocratiam | 8.11.2 | 8.11.8 | quod autem fratrum
                      P Friendship in the corrupt polities | Secundo quantum ad politias perversas | 8.11.2 | 8.11.9 | in transgressionibus autem
                        P Little friendship in the corrupt polities | Primo ostendit, quod in huiusmodi politiis est parum de amicitia | 8.11.9 | 8.11.9
                        P The least friendship: in tyranny | Secundo ostendit in qua earum sit minimum de amicitia | 8.11.9 | 8.11.10 | et minime in pessima
                          P Statement: little or no friendship in tyranny | Primo proponit quod intendit | 8.11.10 | 8.11.10
                          P Proof that there is least friendship in tyranny | Secundo probat propositum | 8.11.10 | 8.11.11 | in quibus enim nihil
                          P How the statement is to be understood: friendship with the slave as man | Tertio ostendit qualiter debeat intelligi quod dictum est | 8.11.10 | 8.11.13 | secundum quod quidem igitur
                        P The most friendship: in democracy | tertio in qua earum sit plurimum | 8.11.9 | 8.11.14 | quae autem in democratiis
                B Subdivision of the species of friendship | Secundo subdividit huiusmodi amicitiae species | 8.10.1 | 8.12.1 | in communicatione quidem igitur
                  P The common principle of dividing friendships | Primo ponit commune principium dividendi amicitias | 8.12.1 | 8.12.1
                    P The principle: all friendship consists in communication | Primo proponit commune principium distinguendi amicitias | 8.12.1 | 8.12.1
                    P Friendships less plainly distinguished by communication: of kin and of companions | Secundo ibi: dividet autem utique et cetera, distinguit secundum communicationem species amicitiae, de quibus minus videtur | 8.12.2 | 8.12.2 | dividet autem utique
                    P Friendships more plainly distinguished by communication: of citizens and the like | Tertio ibi: politicae autem et cetera, distinguit secundum hoc amicitias, de quibus magis videtur | 8.12.3 | 8.12.3 | politicae autem
                  P Some friendships in particular | secundo specialiter agit de quibusdam amicitiis | 8.12.1 | 8.12.4 | sed et cognata videtur
                    P The friendship of kin | Et primo de amicitia cognata | 8.12.4 | 8.12.4
                      P The friendship of kin distinguished | Primo distinguit cognatam amicitiam | 8.12.4 | 8.12.4
                        P The friendship of father and son | Primo agit de amicitia patris ad filium | 8.12.4 | 8.12.4
                          P Paternal friendship as the principle of the other friendships of kin | Primo proponit, quomodo se habeat paterna amicitia ad alias consanguineorum amicitias | 8.12.4 | 8.12.4
                          P The reason of paternal and filial friendship | Secundo ibi, parentes quidem enim et cetera, assignat rationem huius amicitiae | 8.12.5 | 8.12.5 | parentes quidem enim
                          P Paternal friendship compared with filial | Tertio ibi: magis autem sciunt et cetera, comparat amicitiam paternam ad filialem | 8.12.6 | 8.12.6 | magis autem sciunt
                            P Paternal friendship preferred to filial | Primo praefert amicitiam paternam filiali | 8.12.6 | 8.12.6
                              A First argument | Circa primum ponit tres rationes. Quarum prima talis est | 8.12.6 | 8.12.6
                              A Second argument | Secundam rationem ponit ibi: et magis quo approximatur | 8.12.7 | 8.12.7 | et magis quo approximatur
                              A Third argument | Tertiam rationem ponit ibi, sed cum multitudine | 8.12.8 | 8.12.8 | sed cum multitudine
                            P Maternal friendship preferred to paternal | Secundo praefert amicitiam maternam paternae | 8.12.6 | 8.12.9 | ex his autem manifestum
                            P The second argument made plain: parents love children as themselves | Tertio manifestat quiddam quod dixerat | 8.12.6 | 8.12.10 | parentes quidem enim
                        P The friendship of brothers | Secundo de amicitia fratrum adinvicem | 8.12.4 | 8.12.11 | fratres autem adinvicem
                          P The reason of fraternal friendship: birth from the same parents | Primo ponit rationem huius amicitiae | 8.12.11 | 8.12.11
                          P What strengthens fraternal friendship: being reared together | Secundo ostendit per quid huiusmodi amicitia confirmetur | 8.12.11 | 8.12.12 | magnum autem
                        P The friendship of other kin | Tertio de amicitia aliorum consanguineorum | 8.12.4 | 8.12.13 | nepotes autem
                      P The properties of the several friendships of kin | Secundo proprietates partium singularium assignat | 8.12.4 | 8.12.14 | est autem ad parentes quidem
                        P The properties of paternal friendship | Et primo paternae | 8.12.14 | 8.12.14
                          A First property | Circa primum ponit duas proprietates. Quarum prima est | 8.12.14 | 8.12.14
                          A Second property | Secundam proprietatem ponit ibi: habet autem | 8.12.15 | 8.12.15 | habet autem
                        P The property of fraternal friendship | Secundo fraternae | 8.12.14 | 8.12.16 | sunt autem et in fraterna
                        P The property of friendship among other kin | Tertio eius quae est inter alios consanguineos | 8.12.14 | 8.12.17 | analogum autem
                    P The friendship of husband and wife | Secundo de amicitia quae est inter virum et uxorem | 8.12.4 | 8.12.18 | viro autem et uxori
                      P The reasons of conjugal friendship | Primo assignat rationes huius amicitiae | 8.12.18 | 8.12.18
                        P The proper reasons of conjugal friendship | Primo ponit proprias rationes huius amicitiae | 8.12.18 | 8.12.18
                          P The reason common to men and other animals: man as by nature conjugal | Primo ponit propriam rationem huius amicitiae quae communiter competit tam hominibus quam aliis animalibus | 8.12.18 | 8.12.18
                            A First argument | Quarum prima est quia ea quae sunt priora et necessariora magis videntur ad naturam pertinere | 8.12.19 | 8.12.19
                            A Second argument | Secunda ratio est, quia procreatio filiorum | 8.12.19 | 8.12.19
                          P The reason proper to men: the sharing of the works of life | Secundo ponit rationem quae proprie se habet ad homines | 8.12.18 | 8.12.20 | aliis quidem igitur
                        P Conjugal friendship and the common reasons of friendship | Secundo ostendit quomodo haec amicitia se habeat ad communes rationes amicitiae | 8.12.18 | 8.12.22 | propter haec autem
                      P What strengthens conjugal friendship: children | Secundo ostendit per quid huiusmodi amicitia confirmetur | 8.12.18 | 8.12.23 | coniunctio autem
                      P Reply to the question how husband and wife should live together | Tertio respondet cuidam quaestioni | 8.12.18 | 8.12.24 | qualiter autem convivendum
        B Complaints in the species of friendship | Secundo ostendit, in quibus amicitiae speciebus fiant accusationes seu conquestiones | 8.3.1 | 8.13.1 | trinis itaque existentibus
          P What must be observed in friendships to avoid complaints | Primo ostendit, quid oporteat in amicitiis observari ad querimonias vitandas | 8.13.1 | 8.13.1
          P The friendships in which complaints arise | Secundo ostendit in quibus amicitiis fiunt querimoniae | 8.13.1 | 8.13.3 | fiunt autem accusationes
            P Statement: complaints only or most in the friendship of the useful | Et primo proponit quod intendit | 8.13.3 | 8.13.3
            P The statement made plain | Secundo manifestat propositum | 8.13.3 | 8.13.4 | qui quidem enim
              P No complaints in the friendship of virtue | Et primo ostendit quod in amicitia quae est propter virtutem non fit accusatio vel querela | 8.13.4 | 8.13.4
              P Few complaints in the friendship of the pleasant | Secundo, quod nec etiam multum fit in amicitia quae est propter delectabile | 8.13.4 | 8.13.6 | non omnino autem
              P Most complaints in the friendship of the useful | Tertio ostendit quod maxime fit accusatio et querela in amicitia quae est propter utile | 8.13.4 | 8.13.7 | quae autem propter utile
          P The reason for complaints | Tertio ostendit quae sit ratio querimoniae | 8.13.1 | 8.13.8 | videtur autem quemadmodum iustum
            P The reason for complaints among equals | Et primo quantum ad aequales | 8.13.8 | 8.13.8
              P The reason for complaints in the friendship of the useful, and their avoidance | Circa primum duo facit. Primo assignat rationem | 8.13.8 | 8.13.8
                P The reason for complaints in the friendship of the useful | primo assignat rationem querelarum, quae sunt in amicitia utilis | 8.13.8 | 8.13.8
                  P The reason proposed: legal and moral utility | Primo proponit rationem | 8.13.8 | 8.13.8
                  P The reason explained | Secundo exponit quod dixerat | 8.13.8 | 8.13.10 | est autem legalis quidem
                    P Legal utility | Et primo quantum ad utilitatem legalem | 8.13.10 | 8.13.10
                    P Moral utility | Secundo quantum ad moralem | 8.13.10 | 8.13.11 | moralis autem
                P How such complaints are to be avoided | Secundo docet huiusmodi querelas vitare | 8.13.8 | 8.13.13 | potenti autem
              P The doubt whether return is measured by the benefit received or by the deed of the giver | Secundo movet dubitationem | 8.13.8 | 8.13.15 | dubitationem autem habet
                P The doubt stated | Et primo proponit dubitationem | 8.13.15 | 8.13.15
                P The reason for the doubt | Secundo ibi: patientes quidem enim et cetera, assignat rationem dubitationis | 8.13.16 | 8.13.16 | patientes quidem enim
                P Solution to the doubt whether return is measured by the benefit received or by the deed of the giver | Tertio ibi: igitur propter utile et cetera, solvit dubitationem | 8.13.17 | 8.13.17 | igitur propter utile
            P The reason for complaints among unequals | Secundo quantum ad inaequales | 8.13.8 | 8.14.1 | differunt autem, et in his
              P The dispute in friendships by superiority | Primo proponit controversiam quae in talibus amicitiis fieri consuevit | 8.14.1 | 8.14.1
              P The reason for the dispute | Secundo assignat controversiae rationem | 8.14.1 | 8.14.2 | existimat enim melior
                P The reason that moves the greater | Et primo ponit rationem quae movet maiores | 8.14.2 | 8.14.2
                P The reason the lesser bring | Secundo rationem quam inducunt minores | 8.14.2 | 8.14.4 | indigens autem
              P The truth about the dispute determined | tertio determinat veritatem | 8.14.1 | 8.14.5 | videtur autem uterque
                P The truth stated: more honor to the one who excels, more gain to the needy | Et primo proponit veritatem | 8.14.5 | 8.14.5
                P The truth made plain | Secundo manifestat eam | 8.14.5 | 8.14.6 | virtutis quidem enim
                  P The truth made plain by reason | Et primo per rationem | 8.14.6 | 8.14.6
                  P The truth made plain by example: the cities | Secundo per exemplum | 8.14.6 | 8.14.7 | sic autem habere
                  P Proof that it is enough to return what is possible | Tertio probat quiddam quod dixerat | 8.14.6 | 8.14.9 | possibile enim
                P Corollary: a son may not disown his father, but a father may disown his son | tertio infert quoddam corollarium ex dictis | 8.14.5 | 8.14.10 | propter quod et utique
                  P The corollary concluded | Et primo concludit ex dictis | 8.14.10 | 8.14.10
                  P Proof of the corollary | Secundo ibi: debentem enim et cetera, manifestat, quod dictum est, duabus rationibus | 8.14.11 | 8.14.11 | debentem enim
                    A First argument | Quarum prima est quia filius, cum sit constitutus debitor patri | 8.14.11 | 8.14.11
                    A Second argument | Secundam rationem ponit ibi simul autem forte | 8.14.12 | 8.14.12 | simul autem forte
      B The properties of friendship | tertio determinat quasdam amicitiae proprietates in IX libro | 8.2.1 | 9.1.1 | in omnibus autem dissimilium specierum
        B The properties of friendship set out | Et primo ponit proprietates amicitiae | 9.1.1 | 9.1.2
          B Conservation and dissolution of friendship | Primo determinat ea quae pertinent ad conservationem et dissolutionem amicitiae | 9.1.1 | 9.1.2
            B Conservation of friendship | Primo determinat ea quae pertinent ad conservationem amicitiae | 9.1.1 | 9.1.2
              P What conserves friendship between unlike persons: the proportional return | Primo proponit id quod est amicitiae conservativum | 9.1.1 | 9.1.2
              P Disturbance of friendship through lack of the proportional | Secundo ostendit quomodo per huius defectum amicitia turbatur | 9.1.1 | 9.1.3 | hic quidem igitur inventa est
                P Why no such disturbance befalls exchange in justice: money as common measure | Primo proponit causam quare huiusmodi perturbatio contingere non potest circa iustitiae commutationem | 9.1.3 | 9.1.3
                P How friendship is disturbed through lack of the proportional | ostendit quomodo propter defectum analogi amicitia perturbatur | 9.1.4 | 9.1.4 | in amicitia autem
                  P Disturbance when no return is made | Et primo ostendit ex eo quod non fit recompensatio ab uno amico alteri | 9.1.4 | 9.1.4
                    P Cause of the disturbance: love or service not repaid | primo ponit causam perturbationis amicitiae | 9.1.4 | 9.1.4
                    P Friendships in which the disturbance happens | Secundo ostendit in quibus amicitiis hoc contingat | 9.1.4 | 9.1.5 | accidunt autem talia
                  P Disturbance when something other than what was sought is returned | Secundo ex eo quod non recompensatur id quod quaerebatur | 9.1.4 | 9.1.6 | contendunt autem
              P Remedies against disturbance of friendship | Tertio docet remedia contra huiusmodi periculum | 9.1.1 | 9.1.7 | dignitatem autem
                P What is to be observed to keep the peace of friendship | Primo docet quae sint observanda, ad hoc quod pax amicitiae conservetur | 9.1.7 | 9.1.8
                  P The one whose part it is to judge the worthy return | Primo ostendit ad quem pertineat aestimare dignam recompensationem in amicitiis | 9.1.7 | 9.1.8
                    P Judgment of the worthy return as belonging to the one who first received | Primo ostendit, quod aestimatio dignae recompensationis pertinet ad eum qui primo accepit beneficium | 9.1.7 | 9.1.8
                    P Accusation in friendship from the failure of those who first receive | Secundo ostendit quomodo ex eius defectu sequitur accusatio in amicitiis | 9.1.7 | 9.1.9 | praeaccipientes autem
                  P How the return is to be made | Secundo ostendit qualiter huiusmodi recompensatio fiat | 9.1.7 | 9.1.10 | in quibus autem non fit
                    P The return in friendships of virtue | Et primo quantum ad amicitias quae sunt secundum virtutem | 9.1.10 | 9.1.10
                    P The return in the other friendships | Secundo quantum ad alias amicitias | 9.1.10 | 9.1.12 | non tali autem existente
                      P Statement: the return as fixed by the one who first received the benefit | Primo proponit quod intendit | 9.1.12 | 9.1.12
                      P Proof that the one who first received fixes the return | Secundo probat propositum | 9.1.12 | 9.1.13 | quantum enim
                        P Proof by reason | Et primo per rationem | 9.1.13 | 9.1.13
                        P Proof by the authority of law | Secundo per auctoritatem legis | 9.1.13 | 9.1.14 | alicubi autem
                      P Answer to an unspoken question: the benefit valued as before it was had | Tertio respondet tacitae quaestioni | 9.1.12 | 9.1.15 | oportet autem forte
                P Doubts about benefits to friends and their repayment | Secundo determinat quamdam dubitationem | 9.1.7 | 9.2.1 | dubitationem autem habent
                  P Statement of the doubts about benefits | Et primo movet dubitationes | 9.2.1 | 9.2.1
                    A First doubt | Quarum prima est | 9.2.1
                    A Second doubt | Secunda dubitatio est | 9.2.1
                    A Third doubt | Tertia dubitatio est | 9.2.1
                  P Solution to the doubts about benefits | Secundo solvit eas | 9.2.1 | 9.2.2 | igitur omnia talia
                    P Solution in general: not all things are owed to the same person | Et primo solvit in generali | 9.2.2 | 9.2.2
                    P Solution in particular | secundo solvit in speciali | 9.2.2 | 9.2.3 | et beneficia quidem
                      P Solution to the third doubt: repayment to a benefactor before a gift to a friend | Et primo solvit tertiam dubitationem | 9.2.3 | 9.2.3
                        P What is commonly to be observed | Primo docet quid sit communiter observandum | 9.2.3 | 9.2.3
                        P A case in which the rule fails: ransom from robbers | ponit casum in quo fallit hoc quod dicitur | 9.2.4 | 9.2.4 | forte autem neque hoc
                        P How the rule is to be kept | ostendit qualiter sit observandum quod prius dictum est | 9.2.5 | 9.2.5 | quod igitur dictum est
                          P The rule as universal, unless the gift excels in virtue or necessity | Et primo ostendit propositum | 9.2.5 | 9.2.5
                          P Corollary: no certainty in reasonings about human actions | Secundo infert quoddam corollarium ex dictis | 9.2.5 | 9.2.7 | quod quidem igitur
                      P Solution to the first doubt, and with it the second | Secundo solvit primam, per quam etiam datur intelligi solutio secundae | 9.2.3 | 9.2.9 | quoniam quidem igitur non eadem
                        P Not all things as owed to the father | Et primo ostendit quod non omnia sunt patri exhibenda | 9.2.9 | 9.2.9
                        P What is owed to whom | Secundo determinat quae quibus exhibenda sint | 9.2.9 | 9.2.11 | videbitur autem utique
                          P What is owed to parents, elders, friends, and others | Et primo manifestat propositum | 9.2.11 | 9.2.11
                          P Where the judgment is easy and where hard | Secundo ostendit in quibus hoc sit facile et in quibus difficile | 9.2.11 | 9.2.13 | eorum quidem igitur
            B Dissolution of friendship | Secundo determinat quaedam, quae pertinent ad dissolutionem ipsius | 9.1.1 | 9.3.1 | habet autem dubitationem et de eo
              P When friendship is to be dissolved | Primo inquirit quando debeat dissolvi amicitia | 9.3.1 | 9.3.1
                P Dissolution of friendship with those changed from their former condition | Primo inquirit de dissolutione amicitiae ad eos qui mutantur a pristina conditione | 9.3.1 | 9.3.1
                  P The doubt whether friendship with the changed is to be dissolved | Primo proponit dubitationem | 9.3.1 | 9.3.1
                  P Solution for friendship of the useful and the pleasant | Secundo ponit solutionem quantum ad amicitiam utilis et delectabilis | 9.3.1 | 9.3.2 | vel ad eos quidem
                    P How friendships of the useful and the pleasant are dissolved | Et primo ostendit qualiter huiusmodi amicitiae dissolvantur | 9.3.2 | 9.3.2
                    P Just accusations in such friendships: love feigned as for virtue | Secundo ostendit quomodo circa eas fiant iustae accusationes | 9.3.2 | 9.3.3 | accusabit autem
                  P Solution for friendship of virtue | tertio quantum ad amicitiam quae est propter virtutem | 9.3.1 | 9.3.5 | si autem acceptet
                    P Friendship as to be dissolved with those who do not remain in virtue | Et primo ostendit quod ad eos qui non permanent in virtute est amicitia dissolvenda | 9.3.5 | 9.3.5
                      P The question restated: whether one turned wicked is still to be loved | Primo iterat quaestionem | 9.3.5 | 9.3.5
                      P Solution to the question whether one turned wicked is still to be loved | solvit hanc quaestionem | 9.3.6 | 9.3.6 | vel non possibile
                    P How friendship with one turned wicked is to be dissolved | Secundo quomodo sit dissolvenda | 9.3.5 | 9.3.7 | utrum igitur
                      P The question whether it is to be dissolved at once | Et primo proponit quaestionem | 9.3.7 | 9.3.7
                      P Solution: at once only with the incurable | solvit quaestionem | 9.3.8 | 9.3.8 | vel non omnibus
                P Dissolution of friendship when one friend stays as he was and the other grows in virtue | Secundo de dissolutione amicitiae ad eos qui in eodem statu permanent | 9.3.1 | 9.3.9 | si autem hic quidem permaneat
                  P The question whether the one who has grown may keep the other as friend | Et primo movet quaestionem | 9.3.9 | 9.3.9
                  P Solution to the question whether the one who has grown may keep the other as friend | solvit quaestionem | 9.3.10 | 9.3.10 | vel non contingit
              P Conduct toward a friend after the dissolution of friendship | Secundo ostendit qualiter homo se debeat habere ad amicum post amicitiae dissolutionem | 9.3.1 | 9.3.11 | utrum igitur nihil alienius
                P The question whether a former friend is owed no more than a stranger | Et primo movet quaestionem | 9.3.11 | 9.3.11
                P Solution: something owed for past friendship, unless it ended for great wickedness | solvit quaestionem | 9.3.12 | 9.3.12 | si autem memoriam
          B The effects of friendship | Secundo determinat de amicitiae effectibus | 9.1.1 | 9.4.1 | amicabilia autem quae ad amicos
            B What the effects of friendship are, and to whom they belong | Et primo ostendit, qui sunt effectus amicitiae | 9.4.1 | 9.4.1
              P The effects of friendship named | Primo ponit, qui sunt amicitiae effectus | 9.4.1 | 9.4.1
                P Origin of the works of friendship: what a man has toward himself | Primo ponit originem effectuum sive actuum amicitiae | 9.4.1 | 9.4.1
                P Enumeration of the works of friendship | Secundo enumerat huiusmodi effectus vel actus | 9.4.1 | 9.4.2 | ponunt enim amicum
                  A First work | Et ponit tria: quorum primum consistit in voluntaria exhibitione beneficiorum | 9.4.2 | 9.4.2
                  A Second work | Secundum pertinet ad benevolentiam | 9.4.3 | 9.4.3 | vel volentem esse
                  A Third work | Tertium pertinet ad concordiam | 9.4.4 | 9.4.4 | hi autem
              P The works of friendship in the good | secundo ostendit quomodo ad eos se habeant boni | 9.4.1 | 9.4.6 | ad se ipsum autem
                P The good man toward himself | Et primo ostendit qualiter se habeat circa haec bonus ad se ipsum | 9.4.6 | 9.4.6
                  P Statement: the works of friendship as belonging to the virtuous man toward himself | Primo proponit quod intendit | 9.4.6 | 9.4.6
                  P Reason: the virtuous man as the measure of each man | Secundo assignat rationem cuiusdam quod dixerat | 9.4.6 | 9.4.7 | videtur enim
                  P The principal point made plain | Tertio manifestat principale propositum | 9.4.6 | 9.4.8 | iste enim
                    P Beneficence of the virtuous man toward himself | Et primo ostendit, quod virtuoso convenit respectu suiipsius id quod pertinet ad beneficientiam | 9.4.8 | 9.4.8
                    P Benevolence of the virtuous man toward himself | Secundo id quod pertinet ad benevolentiam | 9.4.8 | 9.4.10 | et vivere autem vult
                    P Concord of the virtuous man with himself | tertio id quod pertinet ad concordiam | 9.4.8 | 9.4.12 | sed et convivere
                      P Concord with himself as to living together | Et primo quantum ad convictum | 9.4.12 | 9.4.12
                      P Concord with himself as to the passions | ostendit, quod virtuosus habet concordiam ad seipsum secundum passiones | 9.4.13 | 9.4.13 | condoletque
                P The good man toward his friend | secundo quomodo se habeat ad alterum | 9.4.6 | 9.4.15 | ad amicum autem
                P The question whether there is friendship toward oneself | tertio movet quandam quaestionem | 9.4.6 | 9.4.16 | ad se ipsum autem
              P The works of friendship in the wicked | tertio quomodo ad praedicta se habeant mali | 9.4.1 | 9.4.17 | videntur autem dicta
                P The works of friendship as not belonging to the wicked | Et primo ostendit quod haec non possunt convenire malis | 9.4.17 | 9.4.17
                  P Statement: the works of friendship as not belonging to the wicked | Primo proponit quod intendit | 9.4.17 | 9.4.17
                  P Explanation: the wicked as lacking each work toward themselves | Secundo manifestat propositum | 9.4.17 | 9.4.18 | differunt autem
                    P No beneficence of the wicked toward themselves | Et primo ostendit quod pravis non convenit respectu suiipsorum opus amicitiae quod pertinet ad beneficentiam | 9.4.18 | 9.4.18
                    P No benevolence of the wicked toward themselves | Secundo, quod neque illud quod pertinet ad benevolentiam | 9.4.18 | 9.4.19 | quibus autem multa
                    P No concord of the wicked with themselves | tertio quod nec etiam illud quod pertinet ad concordiam | 9.4.18 | 9.4.20 | quaeruntque mali
                      P No concord as to living together | Et primo quantum ad convictum | 9.4.20 | 9.4.20
                      P No concord as to the passions | manifestat quod non habent secum concordiam quantum ad passiones | 9.4.21 | 9.4.21 | neque gaudent
                      P Removal of a doubt: whether the wicked grieve and delight at once | removet quandam dubitationem | 9.4.22 | 9.4.22 | si autem non possibile
                P Corollary: wickedness to be fled with all zeal | Secundo infert quoddam corollarium ex dictis | 9.4.17 | 9.4.23 | si utique
            B The effects of friendship in particular | Secundo determinat de eis | 9.4.1 | 9.5.1 | benevolentia autem
              B Benevolence | Primo quidem de benevolentia, quae consistit in interiori affectu respectu personae | 9.5.1 | 9.5.1
                P Benevolence as not friendship | Primo ostendit quod benevolentia non est amicitia | 9.5.1 | 9.5.1
                  P Benevolence as not friendship, signified as a habit | Primo ostendit quod benevolentia non est amicitia, quae significatur per modum habitus | 9.5.1 | 9.5.1
                    P Statement: benevolence as like friendship but not the same | Primo proponit quod intendit | 9.5.1 | 9.5.1
                    P Proof that benevolence is not friendship | probat propositum per duo media | 9.5.2 | 9.5.2 | fit enim
                      A First middle | Quorum primum est | 9.5.2 | 9.5.2
                      A Second middle | Secundum medium est | 9.5.2 | 9.5.2
                  P Benevolence as not love, signified as a passion | Secundo, quod non est amatio, quae significatur per modum passionis | 9.5.1 | 9.5.3 | sed neque amatio
                    A First argument | Quarum prima est, quod benevolentia non habet distensionem animi | 9.5.3 | 9.5.3
                    A Second argument | Secundam rationem ponit | 9.5.4 | 9.5.4 | et amatio quidem
                P Benevolence as the principle of friendship | Secundo ostendit quod est amicitiae principium | 9.5.1 | 9.5.5 | videtur utique
                  P Benevolence as principle of friendship, as delight in sight is of love | Primo ostendit benevolentiam esse amicitiae principium | 9.5.5 | 9.5.5
                  P The friendship of which benevolence is the principle | Secundo ostendit cuius amicitiae principium sit | 9.5.5 | 9.5.7 | non eam quae propter utile
                    P Benevolence as not the principle of friendship for the useful or the pleasant | Et primo ostendit cuius non sit principium | 9.5.7 | 9.5.7
                      P Statement | Primo ponit quod intendit | 9.5.7 | 9.5.7
                      P Proof: no benevolence in those friendships | probat propositum | 9.5.8 | 9.5.8 | non enim
                    P Benevolence as the principle of friendship for virtue | Secundo cuius sit principium | 9.5.7 | 9.5.10 | totaliter autem
              B Concord | Secundo de concordia, quae etiam in affectu consistit, sed respectu eorum quae sunt personae | 9.5.1 | 9.6.1 | amicabile autem
                P What concord is | Et primo ostendit quid sit concordia | 9.6.1 | 9.6.1
                  P What concord is in itself | Circa primum duo facit: primo ostendit quid sit concordia | 9.6.1 | 9.6.1
                    P The genus of concord: a kind of friendship, not agreement in opinion | Primo determinat genus concordiae | 9.6.1 | 9.6.1
                    P The matter of concord | Secundo materiam ipsius | 9.6.1 | 9.6.2 | neque circa quodcumque
                      P What concord is not about: speculative things | Et primo ostendit circa quae non sit concordia | 9.6.2 | 9.6.2
                      P What concord is about | ostendit circa quae sit concordia | 9.6.3 | 9.6.3 | sed civitates
                        P Concord about things to be done, in general | Et primo ostendit in generali, quod est circa operabilia | 9.6.3 | 9.6.3
                        P Concord about things to be done, in particular: things of some greatness, open to all | ostendit in speciali circa quae operabilia sit concordia | 9.6.4 | 9.6.4 | et horum circa quae
                  P Concord and political friendship | secundo quomodo se habeat ad amicitiam politicam | 9.6.1 | 9.6.7 | politica autem amicitia
                P Those in whom concord is found | secundo ostendit quibus conveniat | 9.6.1 | 9.6.8 | est autem talis
                  P Concord in the good | Et primo ostendit quod invenitur in bonis | 9.6.8 | 9.6.8
                  P No concord in the wicked | Secundo ostendit quod non invenitur in pravis | 9.6.8 | 9.6.10 | pravos autem
              B Beneficence | Tertio de beneficentia, quae consistit in exteriori effectu | 9.5.1 | 9.7.1 | benefactores autem
                P What happens about beneficence: benefactors loving more than they are loved | Et primo proponit id quod circa eam accidit | 9.7.1 | 9.7.1
                P The question how this can be, against reason | movet super hoc quaestionem | 9.7.2 | 9.7.2 | et ut praeter rationem
                P Solution to the question why benefactors love more | solvit praedictam quaestionem, assignans rationem praedicti accidentis | 9.7.3 | 9.7.3 | pluribus quidem igitur
                  P The apparent reason: the debt, as with lenders | Et primo ponit rationem apparentem | 9.7.3 | 9.7.3
                  P The true reasons | Secundo assignat rationes veras | 9.7.3 | 9.7.5 | videbitur autem | four reasons made parts, not listed members, because Aquinas divides the first and second
                    P First reason: the benefactor loving the one benefited as his work | Circa quarum primam duo facit | 9.7.5 | 9.7.5
                      P This reason preferred to the apparent reason | Primo praefert hanc rationem ei quam supra posuit | 9.7.5 | 9.7.5
                      P The reason stated: as the artisan loves his work | ponit primam rationem | 9.7.6 | 9.7.6 | quod et in artificibus
                    P Second reason: the benefactor's good as in his act | Secundam rationem ponit ibi simul autem | 9.7.9 | 9.7.9 | simul autem
                      P The reason stated | Primo proponit rationem | 9.7.9 | 9.7.9
                      P Proof that the noble good is more pleasant and lovable than the useful | probat quod supposuerat, dupliciter | 9.7.10 | 9.7.10 | delectabilis autem
                        A First proof | Primo quidem quia delectabile quidem circa praesens est ipse actus | 9.7.10 | 9.7.10
                        A Second proof | probat idem | 9.7.11 | 9.7.11 | et memoria
                    P Third reason: loving as like doing | Tertiam rationem ponit ibi, et amatio quidem | 9.7.13 | 9.7.13 | et amatio quidem
                    P Fourth reason: what is done with labor as loved more | Quartam rationem ponit ibi, adhuc autem | 9.7.14 | 9.7.14 | adhuc autem
        B Doubts about what has been determined of friendship | Secundo movet quasdam dubitationes circa praedeterminata | 9.1.1 | 9.8.1 | dubitatur autem utrum oportet
          B Doubts on the part of the lover | Et primo ex parte amantis | 9.8.1 | 9.8.1
            B The lover's love for himself: whether one should love oneself most | Primo solvit dubitationem de amore amantis quem habet ad seipsum | 9.8.1 | 9.8.1
              P The doubt whether one should love oneself most or another | Primo proponit dubitationem | 9.8.1 | 9.8.1
              P The doubt shown to be reasonable | Secundo ostendit eam esse rationabilem | 9.8.1 | 9.8.2 | increpant enim
                P Objection for one side: love of self as blamed | Et primo obiicit pro una parte | 9.8.2 | 9.8.2
                  P Men's rebuke of those who love themselves most | Circa primum primo inducit hoc quod homines increpant illos, qui maxime amant seipsos | 9.8.2 | 9.8.2
                  P The wicked as doing all for themselves, the virtuous for the noble and for friends | inducit, quod homo pravus omnia facit propter suam utilitatem | 9.8.3 | 9.8.3 | videturque
                P Objection for the other side: a man as most a friend to himself | Secundo pro alia | 9.8.2 | 9.8.4 | rationibus autem his
                  A First argument | Primo quidem, quia sicut communiter homines dicunt | 9.8.4 | 9.8.4
                  A Second argument | Secundo ibi: et reliqua et cetera, inducit pro hac parte id quod dictum est | 9.8.5 | 9.8.5 | et reliqua
                  A Third argument | Tertio ibi: sed et proverbia et cetera, inducit ad idem quaedam proverbia | 9.8.6 | 9.8.6 | sed et proverbia
                P The question concluded to be doubtful | Tertio concludit dubitabilitatem quaestionis | 9.8.2 | 9.8.7 | dubitatur autem
              P Solution to the doubt whether one should love oneself most | Tertio solvit | 9.8.1 | 9.8.8 | forte igitur tales
                P The way of solving: by distinguishing what each side says truly | Et primo determinat modum solvendi | 9.8.8 | 9.8.8
                P The solution by distinction of the lover of self | Secundo solvit | 9.8.8 | 9.8.9 | in opprobrium quidem igitur
                  P The lover of self in the sense that is blamed | Et primo ostendit qualiter dicatur amator sui, secundum quod vituperatur | 9.8.9 | 9.8.9
                    P The blamed lover of self: one who gives himself more of bodily goods | Primo manifestat propositum | 9.8.9 | 9.8.9
                    P Proof that the many call such men lovers of self | Secundo probat quod dixerat | 9.8.9 | 9.8.11 | quoniam autem talia
                  P The lover of self in the sense that is praised | Secundo qualiter dicatur, secundum quod laudatur | 9.8.9 | 9.9.1 | videbitur autem utique
                    P Another way of being a lover of self | Primo ostendit esse quemdam modum quo aliquis est amator sui, alium a praedicto | 9.9.1 | 9.9.1
                      P The lover of self as one who gives himself the goods of reason | Primo ostendit illum esse amatorem sui qui sibi tribuit abundantiam bonorum rationis | 9.9.1 | 9.9.1
                        P Statement: one who excels in works of virtue as more a lover of self | Primo proponit quod intendit | 9.9.1 | 9.9.1
                        P Proof that one who excels in works of virtue loves himself most | probat propositum duabus rationibus | 9.9.2 | 9.9.2 | tribuit enim
                          A First argument | Quarum prima est quia tanto aliquis magis amat seipsum | 9.9.2 | 9.9.2
                          A Second argument | Secundam rationem ponit | 9.9.3 | 9.9.3 | et largitur
                        P Proof that a man is most of all his intellect | probat quod supposuerat | 9.9.4 | 9.9.4 | quemadmodum autem
                          A First argument | Quarum prima est, quod civitas maxime videtur esse id quod est principalissimum in ea | 9.9.4 | 9.9.4
                          A Second argument | Secundam rationem ponit | 9.9.5 | 9.9.5 | et continens
                          A Third argument | Tertiam rationem ponit | 9.9.6 | 9.9.6 | et egisse videntur
                      P The virtuous man as such a lover of self | Secundo ostendit quod virtuosus est talis | 9.9.1 | 9.9.7 | quoniam quidem igitur
                      P This love of self as differing in species from the blamed | Tertio ostendit hunc modum amandi se esse differentem a praemisso | 9.9.1 | 9.9.8 | secundum alteram speciem
                        A First difference | quarum una est ex parte actionis | 9.9.8 | 9.9.8
                        A Second difference | Alia vero differentia est ex parte finis | 9.9.8 | 9.9.8
                    P This love of self as praiseworthy | Secundo ostendit quod secundum hunc modum esse amatorem sui est laudabile | 9.9.1 | 9.9.9 | circa bonas quidem igitur
                      P Proof that this love of self is praiseworthy | Et primo ostendit propositum | 9.9.9 | 9.9.9
                        P The lover of self by reason as praised | Primo ostendit, quod ille qui amat seipsum secundum rationem est laudandus | 9.9.9 | 9.9.9
                        P The lover of self by reason as useful to himself and others | ostendit quod etiam est utilis et sibi et aliis | 9.9.10 | 9.9.10 | omnibus autem
                        P Two corollaries on the good and the wicked man's love of self | infert duo corollaria ex praedictis | 9.9.11 | 9.9.11 | quare bonum
                          A First corollary | Quorum primum est oportunum esse quod bonus amet se ipsum | 9.9.11 | 9.9.11
                          A Second corollary | Secundo ponit | 9.9.12 | 9.9.12 | malo quidem igitur
                      P Exclusion of the charge that the lover of self does nothing for another | Secundo excludit ab eo qui secundo modo amat seipsum id propter quod amator sui vituperatur | 9.9.9 | 9.9.13 | verum enim quod de studioso
                        P Statement: the virtuous man as doing much for his friends | Primo proponit quod intendit | 9.9.13 | 9.9.13
                        P Explanation: the greater good kept for himself in what he yields | Secundo manifestat propositum | 9.9.13 | 9.9.14 | paucum enim tempus
                          P Death for a friend | Et primo quantum ad mortem quam virtuosus sustinet pro amico | 9.9.14 | 9.9.14
                          P Contempt of external goods for a friend | Secundo quantum ad hoc quod propter amicum contemnit exteriora bona | 9.9.14 | 9.9.16 | et pecunias
                            P Contempt of money | Et primo quantum ad pecuniam | 9.9.16 | 9.9.16
                            P Contempt of honors and offices | ostendit idem circa honores et dignitates | 9.9.17 | 9.9.17 | et circa honores
                          P Virtuous actions yielded to a friend | Tertio quantum ad actiones virtuosas quas quandoque virtuosus amico concedit | 9.9.14 | 9.9.18 | contingit autem
                        P Conclusion: the truth of the question | Tertio epilogando concludit veritatem quaestionis | 9.9.13 | 9.9.19 | sic quidem igitur
            B The lover's love for another: whether the happy man needs friends | Secundo de amore amantis quem habet ad alterum | 9.8.1 | 9.10.1 | dubitatur autem, et circa felicem
              P The doubt whether the happy man needs friends | Et primo proponit dubitationem | 9.10.1 | 9.10.1
              P The doubt shown to be reasonable by objections on both sides | Secundo ostendit dubitationem esse rationabilem | 9.10.1 | 9.10.2 | nihil enim aiunt
                P Objections for the negative side | Et primo obiicit ad partem negativam | 9.10.2 | 9.10.2
                  P Objection by reason: the self-sufficiency of the blessed | Primo quidem per rationem | 9.10.2 | 9.10.2
                  P Objection by a proverb: when the god gives good, what need of friends | inducit ad idem quoddam proverbium | 9.10.3 | 9.10.3 | unde: cum Daemon
                P Objections for the affirmative side | Secundo ad partem affirmativam | 9.10.2 | 9.10.4 | assimilatur autem | three arguments made parts, not listed members, because Aquinas divides the second
                  P First argument: the friend as the greatest of external goods | Videtur enim esse inconveniens, quod omnia exteriora bona dentur felici | 9.10.4 | 9.10.4
                  P Second argument: the happy man's need of friends to benefit | Secundam rationem ponit ibi: sique amici | 9.10.5 | 9.10.5 | sique amici
                    P The argument stated | Primo ponit rationem | 9.10.5 | 9.10.5
                    P A doubt concluded from it: whether friends are needed more in good fortune or in bad | concludit ex praemissis quamdam dubitationem | 9.10.6 | 9.10.6 | propter quod et quaeritur
                  P Third argument: the blessed man as not solitary | Tertiam rationem ponit ibi, inconveniens autem | 9.10.7 | 9.10.7 | inconveniens autem
              P Solution to the doubt whether the happy man needs friends | Tertio solvit | 9.10.1 | 9.10.8 | quid igitur
                P How those who deny it speak truly: no need of useful or pleasant friends | Et primo ostendit, quomodo verum dicant qui negant felicem indigere amicis | 9.10.8 | 9.10.8
                P How they speak falsely: need of friends for virtue | Secundo quomodo dicant falsum | 9.10.8 | 9.10.10 | hoc autem non est
                  P Proof by moral reasons | Et primo hoc ostendit quibusdam rationibus moralibus | 9.10.10 | 9.10.10
                    A First argument | Cuius prima ratio est | 9.10.10 | 9.10.10
                    A Second argument | Secundam rationem ponit | 9.10.13 | 9.10.13 | existimant autem
                    A Third argument | Tertiam rationem ponit | 9.10.15 | 9.10.15 | fiet autem
                  P Proof by a more natural reason | Secundo per quamdam rationem magis naturalem | 9.10.10 | 9.11.1 | naturalius autem intendentibus
                    P A friend as choiceworthy to the happy man | Et primo ostendit quod felici eligibile est habere amicum | 9.11.1 | 9.11.1
                      P Statement: a virtuous friend as naturally choiceworthy to the virtuous man | Primo proponit quod intendit | 9.11.1 | 9.11.1
                      P Proof that a virtuous friend is choiceworthy | probat propositum | 9.11.2 | 9.11.2 | natura enim
                        P What is choiceworthy and pleasant to the virtuous man as to himself | Et primo ostendit quid sit naturaliter eligibile et delectabile virtuoso respectu suiipsius | 9.11.2 | 9.11.2
                          P To be and to live as choiceworthy to the virtuous man | Primo ostendit quod virtuoso naturaliter est eligibile esse et vivere | 9.11.2 | 9.11.2
                            P The minor premise: living as naturally good and pleasant | Minorem ponit | 9.11.3 | 9.11.3 | vivere autem
                              P What living consists in: sensing or understanding | Primo enim manifestat in quo consistat vivere | 9.11.3 | 9.11.3
                              P Living as naturally good and pleasant, being determinate | ostendit quod vivere sit naturaliter bonum et delectabile | 9.11.4 | 9.11.4 | vivere autem
                              P Removal of a doubt: a wicked or sorrowful life excluded | removet dubium | 9.11.7 | 9.11.7 | non oportet autem
                            P Conclusion: living as most good and pleasant to the virtuous | infert conclusionem praedictae rationis | 9.11.8 | 9.11.8 | si autem ipsum vivere
                          P Perceiving that one lives as choiceworthy and pleasant | Secundo ostendit quod est sibi delectabile et eligibile hoc sentire | 9.11.2 | 9.11.9 | videns autem quia videt
                        P What is choiceworthy and pleasant to the virtuous man as to his friend | Secundo ostendit quid sit sibi eligibile et delectabile respectu amici | 9.11.2 | 9.11.10 | ut autem ad seipsum
                    P A friend as needed by the happy man | Secundo concludit ulterius quod felix amico indiget | 9.11.1 | 9.11.13 | quod autem est ipsi eligibile
          B Doubts on the part of the beloved | Secundo ex parte amatorum | 9.8.1 | 9.12.1 | utrum igitur quam plurimos
            B The number of friends | Quarum prima est de numero amicorum | 9.12.1 | 9.12.1 | | Aquinas counts three doubts here ("Ponit autem circa hoc tres dubitationes"), but marks each with ibi and gives each a lectio with its own division: made broad parts, not listed members
              P The doubt whether one should make as many friends as possible | Primo proponit dubitationem | 9.12.1 | 9.12.1
              P Solution to the doubt about the number of friends | solvit praedictam quaestionem | 9.12.2 | 9.12.2 | his quidem igitur
                P Few friends of the useful | Et primo quantum ad amicitiam utilis | 9.12.2 | 9.12.2
                P Few friends of the pleasant | Secundo ostendit idem in amicitia delectabilis | 9.12.4 | 9.12.4
                P A determinate number of friends for virtue | solvit quaestionem quantum ad amicos secundum virtutem | 9.12.5 | 9.12.5 | studiosos autem
                  P Proof by reason | Et primo ostendit propositum per rationem | 9.12.5 | 9.12.5
                    P The question taken up again: a measure, as in the multitude of a city | Primo resumit quaestionem | 9.12.5 | 9.12.5
                    P Solution: a determinate number of friends | solvit quaestionem dicens quod etiam non oportet esse immensa multitudo amicorum | 9.12.6 | 9.12.6 | et amicorum
                      A First argument | Quarum prima est, quod plures possunt esse amici | 9.12.6 | 9.12.6
                      A Second argument | Secundam rationem ponit | 9.12.7 | 9.12.7 | adhuc autem
                      A Third argument | Tertiam rationem ponit | 9.12.8 | 9.12.8 | difficile autem
                    P Conclusion: as many as suffice for living together | concludit propositum ex dictis | 9.12.9 | 9.12.9 | forte igitur bene habet
                  P Proof by experience | Secundo per experimentum | 9.12.5 | 9.12.10 | sic autem videtur habere
            B The need of friends in good fortune and in bad | Secunda de necessitate ipsorum | 9.12.1 | 9.13.1 | utrum autem in bonis fortunis
              P The doubt whether friends are needed more in good fortune or in bad | Primo proponit dubitationem | 9.13.1 | 9.13.1
              P Solution: friends more necessary in misfortune, nobler in good fortune | Secundo solvit eam | 9.13.1 | 9.13.2 | necessarium magis quidem
              P Proof that friends are needed in both fortunes | tertio probat quiddam quod supposuerat | 9.13.1 | 9.13.3 | est enim et praesentia
                P Statement: the presence of friends as pleasant in both fortunes | Et primo proponit quod intendit | 9.13.3 | 9.13.3
                P Proof that the presence of friends is pleasant in both fortunes | probat propositum | 9.13.4 | 9.13.4 | alleviantur enim
                  P The presence of friends in misfortune | Et primo quantum ad infortunia | 9.13.4 | 9.13.4
                    P Sorrow lightened by the presence of grieving friends | Primo manifestat propositum | 9.13.4 | 9.13.4
                    P The cause of the lightening | inquirit, quae sit causa huius, quod dictum est | 9.13.5 | 9.13.5 | propter quod
                      A First cause | Quarum prima sumitur ex exemplo eorum, qui portant aliquod pondus grave | 9.13.5 | 9.13.5
                      A Second cause | Secunda causa melior est | 9.13.7 | 9.13.7
                    P Sorrow mixed in the presence of a grieving friend | ostendit, quod praesentia amici condolentis habet quamdam tristitiam admixtam | 9.13.9 | 9.13.9 | videtur autem
                      P The mixture of pleasure and sorrow in a grieving friend's presence | Et primo ostendit propositum | 9.13.9 | 9.13.9
                      P Corollary: the manly as unwilling to make friends grieve | Secundo infert quoddam corollarium ex dictis | 9.13.9 | 9.13.10 | propter quod viriles quidem
                  P The presence of friends in good fortune | Secundo quantum ad bonas fortunas | 9.13.4 | 9.13.12 | in bonis fortunis
                  P Corollary: moral lessons on calling friends and going to them | Tertio infert quoddam correlarium ex dictis | 9.13.4 | 9.13.13
                    P Lessons for those who call friends | Et primo quantum ad eos, qui convocant amicos | 9.13.13 | 9.13.13
                      A First lesson | Primo quidem concludens ex praemissis | 9.13.13 | 9.13.13
                      A Second lesson | Secundum documentum est | 9.13.14 | 9.13.14
                      A Third lesson | Tertium documentum est | 9.13.15 | 9.13.15
                    P Lessons for those who go to friends unbidden | Secundo quantum ad eos, qui sponte ad amicos accedunt | 9.13.13 | 9.13.16 | ire autem e converso
                      A First lesson | Quorum primum est | 9.13.16 | 9.13.16
                      A Second lesson | Secundum documentum est | 9.13.17 | 9.13.17
                      A Third lesson | Tertium documentum est | 9.13.18 | 9.13.18
            B Living together with friends | tertia de convictu eorum | 9.12.1 | 9.14.1 | utrum igitur quemadmodum
              P The question whether living together is to friends what sight is to lovers | Primo proponit quaestionem | 9.14.1 | 9.14.1
              P The truth made plain: living together as most choiceworthy in friendship | Secundo manifestat veritatem | 9.14.1 | 9.14.3 | communicatio enim
                A First argument | Quarum prima est, quia amicitia in communicatione consistit | 9.14.3 | 9.14.3
                A Second argument | Secundam rationem ponit | 9.14.4 | 9.14.4 | et ut ad se ipsum
                A Third argument | Tertiam rationem ponit | 9.14.5 | 9.14.5 | et quod aliquando est
              P Corollary on the friendship of the wicked and of the good | Tertio infert corollarium ex dictis | 9.14.1 | 9.14.7 | fit igitur
                P The friendship of the wicked as evil | concludit ex praemissis primo quidem circa pravos | 9.14.7 | 9.14.7
                P The friendship of the virtuous as good | concludit quantum ad bonos | 9.14.8 | 9.14.8 | quae autem eorum
B=2.3^E1:2 The end of virtue: completion of the treatise on happiness | In tertia complet suum tractatum de felicitate | 1.4.1 | 10.1.1 | post haec autem de delectatione
  B The end of virtue in man himself | Et primo quidem de fine virtutis qui est hominis in seipso | 10.1.1 | 10.1.1
    B Pleasure | Primo determinat de delectatione, quae a quibusdam esse ponitur finis virtutis | 10.1.1 | 10.1.1
      B Preface: that pleasure is to be treated | Primo prooemialiter ostendit quod determinandum est de delectatione | 10.1.1 | 10.1.1
        P Statement of the intention to treat pleasure | Primo proponit quod intendit | 10.1.1 | 10.1.2
        P Proof that pleasure is to be treated | probat quod de delectatione sit agendum, tribus rationibus | 10.1.3 | 10.1.3 | maxime enim
          P First argument, from the affinity of pleasure to the human race | Quarum prima sumitur ex affinitate delectationis ad nos | 10.1.3 | 10.1.3 | | three counted reasons made parts, not listed members, because Aquinas divides the third
          P Second argument, from the relation of pleasure to virtue | Secundam rationem ponit ibi: videtur autem | 10.1.4 | 10.1.4 | videtur autem
          P Third argument, from the doubt about pleasure | Tertiam rationem ponit ibi, aliterque | 10.1.6 | 10.1.6 | aliterque
            P The diverse opinions on pleasure | Primo enumerat diversas opiniones circa delectationem | 10.1.6 | 10.1.6
            P Refutation of the opinion that pleasure should be called evil though it is not | secundo reprobat quiddam quod in opinionibus dictum est | 10.1.6 | 10.1.8 | ne forte autem
      B The treatment of pleasure | Secundo prosequitur suum propositum | 10.1.1 | 10.2.1 | Eudoxus igitur delectationem
        B Others' opinions on pleasure | Et primo prosequitur opiniones aliorum | 10.2.1 | 10.2.1
          B Eudoxus's opinion placing pleasure among goods | Primo prosequitur opinionem ponentium delectationem in genere bonorum | 10.2.1 | 10.2.1
            P Eudoxus's arguments that pleasure is among goods | Primo ponit rationes ex quibus probabat Eudoxus delectationem esse in genere bonorum | 10.2.1 | 10.2.2
              P The argument from pleasure itself | Primo ostendit, quomodo Eudoxus probabat delectationem esse de genere bonorum ex parte ipsius delectationis | 10.2.1 | 10.2.2
                P Eudoxus's opinion and argument | primo ponit opinionem et rationem Eudoxi | 10.2.1 | 10.2.2
                P Why Eudoxus's opinion and argument were believed | Secundo ostendit, quare eius opinioni et rationi credebatur | 10.2.1 | 10.2.3 | credebantur autem
              P The argument from the contrary | Secundo quomodo hoc probabat ex parte contrarii | 10.2.1 | 10.2.4 | non minus autem
            P Eudoxus's arguments that pleasure is the greatest good | Secundo ponit rationes, ex quibus probabat eam esse maximum bonum | 10.2.1 | 10.2.5 | maxime autem eligibile
              P First argument, from what is chosen for nothing else | Quarum prima est | 10.2.5 | 10.2.5 | | two counted reasons made parts, because Aquinas divides the second
              P Second argument, from pleasure added to any good | Secundam rationem ponit ibi: appositamque | 10.2.6 | 10.2.6 | appositamque
                P The second argument stated | Primo ponit ipsam rationem | 10.2.6 | 10.2.6
                P The defect of the second argument | ostendit defectum huius rationis | 10.2.7 | 10.2.7 | videtur autem
          B The Platonists' opinion that pleasure is not a good | Secundo prosequitur opinionem contrariam | 10.2.1 | 10.2.8 | tali utique (...) ratione
            B The Platonists' replies to Eudoxus's arguments, and their refutation | Primo ostendit, quomodo obviant praemissis rationibus | 10.2.8 | 10.2.8
              P Plato's use of the argument from addition against Eudoxus | Primo ostendit, quomodo ratione superius inducta, ad ostendendum delectationem esse optimum, utebantur ad contrarium | 10.2.8 | 10.2.8
                P Plato's argument from addition | Primo manifestat, quomodo Plato praemissa ratione ad oppositum utebatur | 10.2.8 | 10.2.8
                P Refutation of Plato's argument from addition | secundo solvit processum Platonis | 10.2.8 | 10.2.10 | manifestum autem
              P The Platonists' replies to Eudoxus's other arguments, and their refutation | Secundo ostendit, quomodo obviabant aliis rationibus | 10.2.8 | 10.2.11 | instantes autem
                P The reply to the argument from pleasure itself, and its refutation | primo quomodo obviabant rationi quae sumebatur ex parte ipsius delectationis | 10.2.11 | 10.2.11
                P The reply to the argument from the contrary, and its refutation | secundo quomodo obviabant rationi quae sumebatur ex parte contrarii | 10.2.11 | 10.2.15 | videtur autem
            B The Platonists' arguments against Eudoxus's position | ponit rationes eorum, quas in contrarium adducunt | 10.2.8 | 10.3.1 | non tamen si non qualitatum
              P Arguments that pleasure is not among goods, and their refutation | Primo proponit rationes ad ostendendum quod delectatio non sit de genere bonorum | 10.3.1 | 10.3.1
                P First argument, from the good as a quality, and its refutation | Quarum prima talis est | 10.3.1 | 10.3.1 | | four counted reasons made parts, because Aquinas divides the second and third
                P Second argument, from pleasure as indeterminate, and its refutation | Secundam rationem ponit ibi: dicunt autem | 10.3.3 | 10.3.3 | dicunt autem
                  P The second argument stated | Et primo ponit ipsam rationem Platonicorum | 10.3.3 | 10.3.3
                  P Refutation of the second argument | destruit huiusmodi processum | 10.3.4 | 10.3.4 | siquidem igitur
                P Third argument, from pleasure as motion or generation, and its refutation | Tertiam rationem ponit ibi, perfectumque | 10.3.10 | 10.3.10 | perfectumque
                  P The third argument stated | Primo ponit ipsam rationem | 10.3.10 | 10.3.10
                  P Refutation of the third argument | excludit hanc rationem dupliciter | 10.3.11 | 10.3.11 | non bene autem
                    P Refutation as to pleasure being a motion | Primo quidem quantum ad hoc, quod dicunt delectationem esse motionem | 10.3.11 | 10.3.11
                    P Refutation as to pleasure being a generation | excludit rationem Platonicorum quantum ad hoc, quod ponebant delectationem esse generationem | 10.3.14 | 10.3.14 | et generatio
                      P Proof that pleasure is not a generation | Primo ostendit, quod delectatio non sit generatio | 10.3.14 | 10.3.14
                      P The origin of the opinion that pleasure is a generation | Secundo ostendit originem huius opinionis | 10.3.14 | 10.3.16 | opinio autem
                P Fourth argument, from shameful pleasures, and its refutation | hic excludit quartam, quae sumitur ex turpitudine quarumdam delectationum | 10.4.1 | 10.4.1 | Ad proferentes autem
                  A First reply | Primo quidem, ut aliquis dicat, quod huiusmodi turpia non sunt simpliciter delectabilia | 10.4.2 | 10.4.2
                  A Second reply | Secundam obviationem ponit ibi, vel sic utique | 10.4.3 | 10.4.3 | vel sic utique
                  A Third reply | Tertiam obviationem ponit ibi, vel specie | 10.4.4 | 10.4.4 | vel specie
              P Arguments that pleasure is not good per se and universally | Secundo ponit rationes ad ostendendum quod delectatio non sit per se et universaliter bonum | 10.3.1 | 10.4.5 | manifestare autem
                A First argument | Circa quarum primam dicit | 10.4.5 | 10.4.5
                A Second argument | Secundam rationem ponit ibi: nullusque utique | 10.4.6 | 10.4.6 | nullusque utique
                A Third argument | Tertiam rationem ponit ibi, et circa multa | 10.4.7 | 10.4.7 | et circa multa
        B The truth about pleasure | Secundo determinat veritatem | 10.2.1 | 10.5.1 | quid autem est vel quale quid
          B Pleasure as not in the genus of motion | Et primo ostendit delectationem non esse in genere motus, seu generationis | 10.5.1 | 10.5.1
            P The intention and the mode of proceeding | Primo dicit de quo est intentio, et modum agendi | 10.5.1 | 10.5.1
            P Proof that pleasure is not a motion | exequitur propositum | 10.5.2 | 10.5.2 | videtur enim
              P A principle: pleasure, like sight, complete at any time | Primo praemittit quoddam principium necessarium ad propositum ostendendum | 10.5.2 | 10.5.2
              P The arguments that pleasure is not a motion | Secundo ostendit propositum | 10.5.2 | 10.5.4 | propter quod neque motus
                P First argument, from pleasure as complete at any time | Quarum prima talis est | 10.5.4 | 10.5.4 | | two counted reasons made parts, because Aquinas divides the first
                  P The conclusion of the first argument | Circa hanc autem rationem primo ponit conclusionem | 10.5.5 | 10.5.5
                  P The major premise: every motion in time and toward an end | ponit maiorem praemissae rationis | 10.5.6 | 10.5.6 | in tempore enim
                    P The major premise shown in generation | Et hoc manifestat primo quidem circa generationem | 10.5.6 | 10.5.6
                    P The major premise shown in local motion | manifestat idem in motu locali | 10.5.9 | 10.5.9 | similiter autem | the minor premise follows at 10.5.13 ("subiungit minorem") without being announced as a part
                P Second argument, from pleasure in the now | Secundam rationem ponit ibi: videbitur autem | 10.5.14 | 10.5.14 | videbitur autem
              P Conclusion: pleasure neither motion nor generation | Tertio concludit principale intentum | 10.5.2 | 10.5.16 | ex his autem manifestum
          B The nature and properties of pleasure | Secundo determinat naturam et proprietatem ipsius | 10.5.1 | 10.6.1 | sensus autem omnis
            B What pleasure is, and its properties | Et primo ostendit quid sit delectatio | 10.6.1 | 10.6.1
              P What pleasure is | Circa primum duo facit. Primo ostendit quid sit delectatio | 10.6.1 | 10.6.1
                P Pleasure as a perfection of operation | Primo ostendit quod delectatio est quaedam operationis perfectio | 10.6.1 | 10.6.1
                  P The perfect operation | Primo ostendit quae sit perfecta operatio | 10.6.1 | 10.6.2
                    P The perfect operation: of a well-disposed sense toward the best object | Circa primum duo facit. Primo ostendit propositum | 10.6.1 | 10.6.2
                    P A doubt whether the sense or the animal operates | facit mentionem de quadam dubitatione | 10.6.3 | 10.6.3 | ipsum autem
                  P Pleasure as the perfection of operation | Secundo ostendit quod perfectio operis sit delectatio | 10.6.1 | 10.6.4 | haec autem utique
                  P How pleasure perfects operation | Tertio ostendit qualiter delectatio operationem perficiat | 10.6.1 | 10.6.6 | perficit autem operationem
                P Clarification of what was said of pleasure as perfection | secundo manifestat quaedam quae dixerat | 10.6.1 | 10.6.7 | secundum unumquemque autem
                  P Pleasure in every sense | Et primo dicit, manifestum esse quod secundum unumquemque sensum est delectatio | 10.6.7 | 10.6.7
                  P The most pleasant operation: of the strongest sense toward the best object | manifestat aliud praemissorum | 10.6.8 | 10.6.8 | manifestum autem
                  P The mode in which pleasure perfects operation: as a supervening end | manifestat quod supra dictum est de modo quo delectatio perficit operationem | 10.6.9 | 10.6.9 | perficit autem
              P Properties of pleasure | Secundo ex hoc determinat quasdam delectationis proprietates | 10.6.1 | 10.6.11 | usquequo autem
                P The duration of pleasure | Et primo agit de duratione delectationis | 10.6.11 | 10.6.11
                  P How long pleasure lasts | Primo ostendit quamdiu debeat durare delectatio | 10.6.11 | 10.6.11
                  P Why pleasure cannot be continuous | assignat rationem quare delectatio non possit esse continua | 10.6.12 | 10.6.12 | qualiter igitur
                  P Why new things please more | assignat rationem quare nova magis delectant | 10.6.13 | 10.6.13 | quaedam autem delectant
                P The desirability of pleasure | Secundo de eius appetibilitate | 10.6.11 | 10.6.15 | appetere autem
                  P Why all desire pleasure | Primo manifestat propositum | 10.6.15 | 10.6.15
                  P The doubt whether life is desired for pleasure or pleasure for life | movet quamdam dubitationem ex dictis | 10.6.16 | 10.6.16 | utrum autem
            B The difference of pleasures | Secundo agit de differentia delectationum adinvicem | 10.6.1 | 10.7.1 | unde videntur
              B The difference of pleasures on the part of operations | Primo determinat de differentia delectationum quae sumitur ex parte operationum | 10.7.1 | 10.7.1
                B The difference of pleasures in species | Primo ostendit, quomodo delectationes differant specie secundum differentiam operationum | 10.7.1 | 10.7.1
                  P Proof by argument that pleasures differ in species as operations do | Primo ostendit per rationem | 10.7.1 | 10.7.1
                  P The same shown by signs | Secundo manifestat idem per signa | 10.7.1 | 10.7.4 | apparebit autem utique
                    P First sign: operation strengthened by its proper pleasure | Et primo per hoc, quod operatio per propriam delectationem confortatur | 10.7.4 | 10.7.4 | | two signs made parts, because Aquinas divides the second
                    P Second sign: operation hindered by alien pleasure | secundo per hoc quod per extraneam delectationem impeditur | 10.7.4 | 10.7.6 | adhuc autem magis
                      P The difference of pleasures shown from the hindrance | Et primo ex hoc ostendit differentiam delectationum | 10.7.6 | 10.7.6
                      P Alien pleasures compared with proper sorrows | Secundo comparat extraneas delectationes propriis tristitiis | 10.7.6 | 10.7.10 | fere enim alienae
                B The difference of pleasures in goodness and badness | Secundo, quomodo differant in bonitate et malitia | 10.7.1 | 10.8.1 | differentibus autem operationibus
                  P The moral goodness and badness of pleasures | Et primo quantum ad bonitatem moralem | 10.8.1 | 10.8.1
                    P Pleasures as differing in virtue and vice as operations do | Primo proponit quod intendit | 10.8.1 | 10.8.1
                    P Proof from the desires | Secundo probat propositum | 10.8.1 | 10.8.2 | etenim concupiscentiae
                  P The natural goodness of pleasures: purity and impurity | Secundo quantum ad bonitatem naturalem quae attenditur secundum puritatem et impuritatem | 10.8.1 | 10.8.7 | differt autem visus
              B The difference of pleasures on the part of the subject | Secundo de differentia delectationum quae sumitur ex parte subiecti | 10.7.1 | 10.8.8 | videtur autem esse | 10.8.8 calls this the difference "ex parte obiecti"; heading follows 10.7.1, which matches the matter (animals and men)
                P The pleasures of animals of diverse species | Et primo quantum ad animalia diversarum specierum | 10.8.8 | 10.8.8
                P The pleasures of men, who are of one species | Secundo quantum ad homines qui sunt unius speciei | 10.8.8 | 10.8.10 | differunt autem non parum
                  P The diversity of men's pleasures | Et primo ostendit quod hominum sint diversae delectationes | 10.8.10 | 10.8.10
                  P The truer pleasure in the virtuous | Secundo ostendit quod in virtuoso sit verior delectatio | 10.8.10 | 10.8.13 | videtur autem in omnibus
                  P The chief pleasure among the pleasures of the virtuous | tertio ostendit quae sit potior delectatio inter delectationes virtuosi | 10.8.10 | 10.8.15 | earum autem
    B Happiness | secundo determinat de felicitate, quae secundum omnes est finis virtutis | 10.1.1 | 10.9.1 | dictis autem his quae circa virtutes
      P Continuation with what precedes | Et primo continuat se ad praecedentia | 10.9.1 | 10.9.1
        P The matters treated before | Primo narrat ea quae supra tractata sunt | 10.9.1 | 10.9.1
        P What remains: happiness | Secundo dicit de quo restat dicendum | 10.9.1 | 10.9.1
        P The mode of treating happiness | Tertio determinat modum tractandi de felicitate | 10.9.1 | 10.9.1
      B The treatment of happiness | Secundo exequitur propositum | 10.9.1 | 10.9.2 | diximus autem
        B The genus of happiness: operation, not habit | Et primo manifestat genus felicitatis, ostendens quod non est habitus, sed operatio | 10.9.2 | 10.9.2
          A First absurdity | quorum unum est | 10.9.2 | 10.9.2
          A Second absurdity | Aliud autem inconveniens est | 10.9.3 | 10.9.3
        B Happiness as an operation according to virtue | Secundo ostendit, quod est operatio secundum virtutem | 10.9.2 | 10.9.4 | operationum autem
          P Happiness among the operations choiceworthy in themselves | Primo ostendit felicitatem contineri sub operationibus, quae sunt secundum se eligibiles | 10.9.4 | 10.9.4
            P Operations divided: choiceworthy for another, and choiceworthy in themselves | Primo ponit quamdam operationum divisionem | 10.9.4 | 10.9.4
            P Happiness placed among the operations choiceworthy in themselves | ostendit quod felicitas contineatur sub illis operationibus quae sunt eligibiles secundum se ipsas | 10.9.5 | 10.9.5 | manifestum
          P Operations choiceworthy in themselves divided: of virtue and of play | Secundo dividit huiusmodi operationes in operationes virtutis et operationes ludi | 10.9.4 | 10.9.6 | tales autem esse videntur
          P Happiness as in operations of virtue, not of play | tertio ostendit sub quibus harum felicitas contineatur | 10.9.4 | 10.9.7 | refugiunt autem et ad tales
            P Why happiness seems to some to be in play | Et primo ostendit, quare videatur quibusdam felicitas esse in operatione ludi | 10.9.7 | 10.9.7
            P Refutation of the reason for placing happiness in play | secundo excludit rationem ad hoc inductam | 10.9.7 | 10.9.9 | nullum autem forte signum
            P Proof that happiness is not in play | tertio determinat veritatem | 10.9.7 | 10.9.12 | etenim inconveniens
              A First argument | Quarum prima sumitur ex hoc, quod felicitas est finis | 10.9.12 | 10.9.12
              A Second argument | Secundam rationem ponit ibi, videtur autem | 10.9.14 | 10.9.14 | videtur autem
        B The virtue whose operation happiness is | Tertio investigat cuius virtutis sit operatio | 10.9.2 | 10.10.1 | si autem felicitas
          B Happiness in general: the operation of the best virtue | Et primo ostendit hoc in generali | 10.10.1 | 10.10.1
            A First sign | Et primo quidem, per comparationem ad ea quae infra intellectum sunt | 10.10.3 | 10.10.3 | | signs that the intellect is the best in man (10.10.2, "Ponit tamen signa quaedam"); listed under this part, which has no announced subdivision
            A Second sign | Secundo vero, ponit signa excellentiae intellectus per comparationem ad superiora | 10.10.4 | 10.10.4
          B Happiness in particular: the operation of speculative virtue | Secundo in speciali | 10.10.1 | 10.10.7 | quoniam autem est speculativa
            B Perfect happiness in the operation of speculative virtue | Primo ostendit, quod in operatione speculativae virtutis consistit perfecta felicitas | 10.10.7 | 10.10.7
              B Perfect happiness as consisting in speculation | Primo ostendit, quod perfecta felicitas consistit in operatione speculationis | 10.10.7 | 10.10.7
                B Happiness as consisting in speculative operation | Primo ostendit, quod felicitas consistit in operatione speculativa | 10.10.7 | 10.10.7
                  P Statement that happiness consists in speculative operation | Circa primum duo facit. Primo proponit quod intendit | 10.10.7 | 10.10.7
                  P Proof that happiness consists in speculative operation | probat propositum sex rationibus | 10.10.8 | 10.10.8 | optima et enim
                    A First argument | Prima ergo ratio talis est | 10.10.8 | 10.10.8
                    A Second argument | Secundam rationem ponit ibi: adhuc autem continuissima | 10.10.9 | 10.10.9 | adhuc autem continuissima
                    A Third argument | Tertiam rationem ponit ibi, existimamusque | 10.10.11 | 10.10.11 | existimamusque
                    A Fourth argument | Quartam rationem ponit ibi, et quae dicitur | 10.10.14 | 10.10.14 | et quae dicitur
                    A Fifth argument | Quintam rationem ponit ibi, videbitur autem utique | 10.10.18 | 10.10.18 | videbitur autem utique
                    A Sixth argument | hic addit sextam quae procedit ex quadam conditione felicitatis | 10.11.1 | 10.11.1 | Videturque felicitas
                B The speculative life in relation to man | Secundo ostendit qualiter se habeat ad hominem | 10.10.7 | 10.11.8 | talis autem utique erit
                  P The speculative life as above the life according to man | Et primo ostendit propositum | 10.11.8 | 10.11.8
                  P Refutation of the error that man should mind human and mortal things | Secundo excludit errorem | 10.11.8 | 10.11.10 | oportet autem non secundum suadentes
              B Speculative happiness preferred to active happiness | Secundo praefert hanc felicitatem felicitati quae consistit in actione | 10.10.7 | 10.12.1 | secundo autem qui secundum aliam virtutem
                P Statement of a secondary happiness, in the operation of the moral virtues | Et primo proponit quod intendit | 10.12.1 | 10.12.1
                P Proof that speculative happiness is better than active | ostendit propositum quatuor rationibus | 10.12.2 | 10.12.2 | secundum ipsam enim
                  A First argument | Quarum prima est | 10.12.2 | 10.12.2
                  A Second argument | Secundam rationem ponit ibi: videbitur autem utique | 10.12.7 | 10.12.7 | videbitur autem utique
                  A Third argument | Tertiam rationem ponit ibi, perfecta autem felicitas | 10.12.11 | 10.12.11 | perfecta autem felicitas
                  A Fourth argument | Quartam rationem ponit ibi: signum autem | 10.12.14 | 10.12.14 | signum autem
            B Perfect happiness in relation to things outside it: lower goods and God | Secundo comparat felicitatem perfectam ad res exteriores | 10.10.7 | 10.13.1 | opus erit autem
              P The happy man in relation to lower goods | Et primo ostendit, quomodo se habeat felix ad bona inferiora | 10.13.1 | 10.13.1
                P How far the happy man needs external goods | Primo ostendit quantum indigeat felix exterioribus et terrenis bonis | 10.13.1 | 10.13.1
                  P The happy man's need of external goods | Primo ostendit, quod felix indiget exterioribus bonis | 10.13.1 | 10.13.1
                  P The happy man as not needing many and great external goods | secundo ostendit quod non indiget multis et magnis | 10.13.1 | 10.13.3 | non tamen existimandum
                P Confirmation from the authority of the wise | Secundo confirmat per auctoritatem sapientium | 10.13.1 | 10.13.5 | et Solon autem
                  P The sayings of the wise | Et primo proponit eorum dicta | 10.13.5 | 10.13.5
                    P Solon's saying | Primo introducit dictum Solonis | 10.13.5 | 10.13.5
                    P Anaxagoras's saying | inducit ad idem sententiam Anaxagorae | 10.13.6 | 10.13.6 | videtur autem
                  P The sayings of the wise as to be believed here | Secundo ostendit in proposito eis esse credendum | 10.13.5 | 10.13.7 | consonare itaque
              P The happy man in relation to God | Secundo quomodo se habeat ad Deum | 10.13.1 | 10.13.8 | secundum intellectum autem
  B The end of virtue in respect of the common good: legislation | Secundo autem de fine virtutis in respectu ad bonum commune, quod est bonum totius civitatis | 10.1.1 | 10.14.1 | utrum igitur si et de his
    B The necessity of legislation | Primo ostendit necessariam esse legispositionem | 10.14.1 | 10.14.1
      P The question whether the treatise on the human good is complete | Primo movet quaestionem | 10.14.1 | 10.14.1
      P The truth: something further required | determinat veritatem; ostendens, quod adhuc aliquid aliud requiritur | 10.14.2 | 10.14.2 | vel quemadmodum dicitur
        P The need to become good, not only to know virtue | Et primo ostendit, quod requiritur aliquem fieri bonum | 10.14.2 | 10.14.2
        P Custom of good life as required to become good | Secundo ostendit, quod ad hoc quod aliquis fiat bonus, requiritur consuetudo vitae bonae | 10.14.2 | 10.14.3 | siquidem igitur essent sermones
          P Persuasive speech as not enough | Et primo ostendit, quod ad hoc non sufficit solus sermo persuasivus | 10.14.3 | 10.14.3
          P Custom as necessary | Secundo ostendit, quod necessaria est consuetudo | 10.14.3 | 10.14.7 | amabile autem
            A First opinion | Quidam enim dicunt, quod homines fiunt boni per naturam | 10.14.7 | 10.14.7 | | the three opinions on how men become good (nature, exercise, doctrine), "Circa quae triplex est opinio"
            A Second opinion | quidam vero dicunt, quod homines fiunt boni per exercitium | 10.14.7 | 10.14.7
            A Third opinion | alii vero dicunt, quod homines fiunt boni per doctrinam | 10.14.7 | 10.14.7
        P Legislation as required for good custom | tertio ostendit quod ad hanc consuetudinem habendam requiritur legis positio | 10.14.2 | 10.14.12 | ex iuvene autem
          P All made good by law | Et primo ostendit, quod per legem omnes fiunt boni | 10.14.12 | 10.14.12
            P Proof that all are made good by law | Circa primum duo facit. Primo ostendit propositum | 10.14.12 | 10.14.12
              P Law as needed for the young | Primo ostendit propositum quantum ad iuvenes | 10.14.12 | 10.14.12
              P Law as needed for others also | Secundo quantum ad alios | 10.14.12 | 10.14.14 | non sufficiens autem
            P A sign from the practice of legislators | Secundo inducit ad hoc quoddam signum | 10.14.12 | 10.14.15 | propter quod existimant
          P Proof that men cannot fittingly be made good without law | Secundo ostendit, quod hoc sine lege congrue fieri non potest | 10.14.12 | 10.14.17 | si igitur, quemadmodum dictum est
            A First argument | Quarum prima est | 10.14.17 | 10.14.17
            A Second argument | Secundam rationem ponit ibi: et hominum quidem | 10.14.18 | 10.14.18 | et hominum quidem
    B The necessity of becoming a legislator | secundo necessarium esse, quod aliquis fiat legis positivus | 10.14.1 | 10.15.1 | in sola autem Lacedaemoniorum
      P Statement that someone must become a legislator | Et primo proponit quod intendit | 10.15.1 | 10.15.1
      P Proof that someone must become a legislator | Secundo probat propositum | 10.15.1 | 10.15.3 | communes quidem enim
        A First argument | Dicit ergo primo manifestum esse | 10.15.3 | 10.15.3
        A Second argument | Secundam rationem ponit ibi adhuc autem | 10.15.6 | 10.15.6 | adhuc autem
    B How one becomes a legislator | tertio ostendit quomodo possit fieri legis positivus | 10.14.1 | 10.16.1 | igitur post hoc intendendum
      P The intention: whence one becomes a legislator | Et primo dicit de quo est intentio | 10.16.1 | 10.16.1
      P Inquiry into how one becomes a legislator | exequitur propositum | 10.16.2 | 10.16.2 | vel quemadmodum
        P The insufficiency of the ways of earlier men | Et primo ostendit, quod ea quibus priores utebantur, non sufficiebant ad hoc quod aliquis fieret legis positivus | 10.16.2 | 10.16.2
          P How one ought to become a legislator: as in the other practical sciences | Primo ostendit qualiter oporteret aliquem fieri legispositivum | 10.16.2 | 10.16.2
          P This way as not observed | secundo ostendit hoc non observari | 10.16.2 | 10.16.3 | vel non simile videtur
            P The diversity of those who deal with legislation: sophists and men engaged in political life | Et primo proponit eorum diversitatem | 10.16.3 | 10.16.3
            P The insufficiency of both | Secundo ostendit eorum insufficientiam | 10.16.3 | 10.16.5 | qui videbuntur utique
              P The insufficiency of men engaged in political life | Et primo civiliter conversantium | 10.16.5 | 10.16.5
                P Statement: such men act from experience rather than understanding | Primo proponit quod intendit de defectu civiliter conversantium | 10.16.5 | 10.16.5
                P Proof by signs | probat propositum per duo signa | 10.16.6 | 10.16.6 | neque enim scribentes
                  A First sign | Quorum primum est | 10.16.6 | 10.16.6
                  A Second sign | Secundum signum est | 10.16.7 | 10.16.7
                P Refutation of the error that experience of political life is useless | excludit errorem | 10.16.8 | 10.16.8 | non tamen parvum
              P The insufficiency of the sophists | Secundo sophistarum | 10.16.5 | 10.16.9 | sophistarum autem
                P Statement: the sophists far from teaching politics | Et circa hoc tria facit. Primo proponit quod intendit | 10.16.9 | 10.16.9
                P Proof by signs | ostendit propositum per signa | 10.16.10 | 10.16.10 | non enim utique
                  A First sign | Et primo quantum ad hoc quod dixerat eos nescire quale quid est | 10.16.10 | 10.16.10
                  A Second sign | Secundum signum ponit | 10.16.11 | 10.16.11
                P Refutation of the error that collecting written laws is wholly useless | concludit ex praemissis exclusionem cuiusdam erroris | 10.16.15 | 10.16.15 | forte igitur
        P Conclusion: legislation and the whole polity to be treated next | Secundo concludit hoc sibi tractandum esse | 10.16.2 | 10.16.16 | relinquentibus igitur
          P The task as falling to him | Et primo ostendit hoc sibi imminere | 10.16.16 | 10.16.16
          P The order of the coming treatment, in the Politics | ostendit quo ordine hoc executurus sit | 10.16.17 | 10.16.17 | primum quidem igitur
"""


def build(dest=None):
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
        if depth == 0:
            path, parent = flag.split('=', 1)[1].split('^')
            flag, nid = 'B', f'{TAG}{path}'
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
    dest = dest or HERE / 'out/EN-3.json'
    Path(dest).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(len(out), 'nodes')


if __name__ == '__main__':
    build()
