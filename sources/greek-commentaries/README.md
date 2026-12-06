# Greek commentaries on Aristotle, from our TLG

Saved 2026-12-05 (owner: "get me all commentaries on Aristotle in our tlg files"). Prep for the commentary layer; nothing reads these yet.

76 works, 463,802 edition lines, about 5.1 million words: every commentary, paraphrase and set of scholia on an Aristotelian work in our TLG (the E disc, 1999), which is the whole *Commentaria in Aristotelem Graeca* in Greek plus a few later editions of scholia and excerpts.

## Files

- `<TLG id>.jsonl`, one edition line a row, in the edition's order. Fields are listed in `derive.py`'s docstring: `c` the page (with volume where the TLG gives one, e.g. `15/21`), `n` the line, `t` the text, and where present `h` (headings, including lemma heads such as "p. 402a1 …"), `i` (indent: 1 starts a paragraph), `sp` (spaced-out words, Aristotle quoted), `b` (bold lemmata), `sk` (speaker).
- `works.json`, the catalogue: TLG id, commentator, title, the Aristotle work(s) commented on (`target`, in the site's abbreviations; `PN` where Michael takes the Parva naturalia as a whole), kind, the TLG's edition line, citation levels (`cit`), and counts.
- `derive.py` makes both from the Diogenes export: `python3 -I derive.py <…/Diogenes-Resources/xml/tlg>`.

## How it was made

- TLG files: the copy in `~/Documents/CLAUDE CODE ARISTOTLE PROJECT/TLG Files/TLG` (iCloud; `brctl download` each file first, as they are kept in the cloud only). The copy the Diogenes prefs name, in OneDrive, would not download on 2026-12-05. The manifests' `../TLG Files/TLG` does not exist on this machine.
- Export: Diogenes 4.7.2, `perl xml-export.pl -c tlg -n AAAA -y` (verse mode, as `pipeline/aristotle_pipeline/stage1_greek.py`), run in `/Applications/Diogenes.app/Contents/server` with `TLG_DIR` set. The export is raw TLG and stays out of the repo; these files are derived line-level Greek, which may be committed (owner's rule, 2026-10-03, extended 2026-11-20).
- Text as in `docs/mockups/2026-11-30-commentary-compare/tools/tlg_notes.py`: tags dropped, XML escapes undone (so Hayduck's ⟨ ⟩ show as printed), the TLG's elision mark `'` as `’`, NFC. Unlike `tlg_notes.py`, words broken at a line end are left broken, with the hyphen, as printed; join them when reading running text.

## Checks (2026-12-05)

- Word counts against the TLG canon's own count (`wct` in DOCCAN2), for the 72 works that have one: every work within 1%, always a little under the canon (−0.2% to −0.8%, headings included). The gap is not lost text: the canon's figure counts every space-separated token in the TLG file, layout codes included (`@1`, `%`, `#2` …). For the four authors with one work in a file (0615, 2036, 4030, 9004), the file's word tokens plus its code tokens equal the canon's figure exactly, and these files hold as many words as the TLG file or a few more.
- The derive stops if any text in an export's body lies outside a line, or if a work yields no lines.
- The Greek of the De anima mock-up (Themistius, Philoponus, Simplicius and Sophonias on 402a1–403a2, taken from the TLG on 2026-12-02/03 by `tlg_notes.py`): all 157 paragraphs are found word for word in these files.

## Left out, on purpose

In the CAG or listed beside it, but not commentaries on Aristotle: Porphyry's *Isagoge* (2034.006) and the commentaries on it by Ammonius (4016.001), Elias (4020.001) and David (4021.002); David's *Prolegomena philosophiae* (4021.001); Alexander's own works in the CAG Supplementum (0732.001, .010–.014: *De mixtione*, *De anima*, *Mantissa*, *Quaestiones*, *Ethical problems*, *De fato*); Priscian on Theophrastus (4014.001); the Anonymus Londinensis (0643); Aristophanes of Byzantium's epitome of the *Historia animalium* (0644.001). Olympiodorus' *Prolegomena* (4019.001) is kept: it opens his course on the *Categories* (CAG XII.1).

Listed in the canon but no separate text: cross-references (`X01` keys) to works already here, e.g. "Priscian" on De anima = 4013.005, "Andronicus"'s EN paraphrase = 4033.003, ps.-Alexander on the *Sophistical Refutations* = 4034.008, David on the *Categories* = 4020.002. Michael of Ephesus on *Metaphysics* E–N is inside Alexander's commentary, 0732.004 (CAG I prints it under his name).

Not in Greek at all, so not in the TLG: Themistius on *De caelo* and on *Metaphysics* Λ (Hebrew and Latin only, CAG V.4–5).

## The works

| TLG | Commentator | Work | On | Kind | Edition | Words |
|---|---|---|---|---|---|---:|
| 0615.001 | Aspasius | In ethica Nichomachea commentaria | EN | commentary | Ed. Heylbut, G. Berlin: Reimer, 1889; Commentaria in Aristotelem Graeca 19.1. | 71,551 |
| 0732.004 | Alexander | In Aristotelis metaphysica commentaria | Meta | commentary | Ed. Hayduck, M. Berlin: Reimer, 1891; Commentaria in Aristotelem Graeca 1. | 334,243 |
| 0732.005 | Alexander | In Aristotelis analyticorum priorum librum i commentarium | APr | commentary | Ed. Wallies, M. Berlin: Reimer, 1883; Commentaria in Aristotelem Graeca 2.1. | 157,252 |
| 0732.006 | Alexander | In Aristotelis topicorum libros octo commentaria | Top | commentary | Ed. Wallies, M. Berlin: Reimer, 1891; Commentaria in Aristotelem Graeca 2.2. | 182,446 |
| 0732.007 | Alexander | In librum de sensu commentarium | Sens | commentary | Ed. Wendland, P. Berlin: Reimer, 1901; Commentaria in Aristotelem Graeca 3.1. | 50,469 |
| 0732.008 | Alexander | In Aristotelis meteorologicorum libros commentaria | Mete | commentary | Ed. Hayduck, M. Berlin: Reimer, 1899; Commentaria in Aristotelem Graeca 3.2. | 84,810 |
| 0732.015 | Alexander | In analytica posteriora commentariorum fragmenta | APo | fragments | Ed. Wallies, M. Berlin: Reimer, 1883; Commentaria in Aristotelem Graeca 2.1. | 1,482 |
| 2001.038 | Themistius | Analyticorum posteriorum paraphrasis | APo | paraphrase | Ed. Wallies, M. Berlin: Reimer, 1900; Commentaria in Aristotelem Graeca 5.1. | 23,614 |
| 2001.039 | Themistius | In Aristotelis physica paraphrasis | Phys | paraphrase | Ed. Schenkl, H. Berlin: Reimer, 1900; Commentaria in Aristotelem Graeca 5.2. | 83,089 |
| 2001.040 | Themistius | In Aristotelis libros de anima paraphrasis | DA | paraphrase | Ed. Heinze, R. Berlin: Reimer, 1899; Commentaria in Aristotelem Graeca 5.3. | 54,758 |
| 2001.041 | Themistius | (Sophoniae) in parva naturalia commentarium | Mem Somn Insomn DivSomn | paraphrase | Ed. Wendland, P. Berlin: Reimer, 1903; Commentaria in Aristotelem Graeca 5.6. | 15,143 |
| 2001.042 | Themistius | Quae fertur in Aristotelis analyticorum priorum librum i paraphrasis | APr | paraphrase | Ed. Wallies, M. Berlin: Reimer, 1884; Commentaria in Aristotelem Graeca 23.3. | 74,234 |
| 2034.007 | Porphyrius | In Aristotelis categorias expositio per interrogationem et responsionem | Cat | commentary | Ed. Busse, A. Berlin: Reimer, 1887; Commentaria in Aristotelem Graeca 4.1. | 30,305 |
| 2036.001 | Dexippus | In Aristotelis categorias commentarium | Cat | commentary | Ed. Busse, A. Berlin: Reimer, 1888; Commentaria in Aristotelem Graeca 4.2. | 22,762 |
| 4013.001 | Simplicius | In Aristotelis quattuor libros de caelo commentaria | Cael | commentary | Ed. Heiberg, J.L. Berlin: Reimer, 1894; Commentaria in Aristotelem Graeca 7. | 262,211 |
| 4013.002 | Simplicius | De caelo i (interpretatio Graeca ex Kc) | Cael | commentary | Ed. Heiberg, J.L. Berlin: Reimer, 1894; Commentaria in Aristotelem Graeca 7. | 487 |
| 4013.003 | Simplicius | In Aristotelis categorias commentarium | Cat | commentary | Ed. Kalbfleisch, K. Berlin: Reimer, 1907; Commentaria in Aristotelem Graeca 8. | 169,467 |
| 4013.004 | Simplicius | In Aristotelis physicorum libros commentaria | Phys | commentary | Ed. Diels, H. Berlin: Reimer, 9:1882; 10:1895; Commentaria in Aristotelem Graeca 9 : 10. | 524,457 |
| 4013.005 | Simplicius | In Aristotelis libros de anima commentaria [Sp.?] (fort. auctore Prisciano Lydo) | DA | commentary | Ed. Hayduck, M. Berlin: Reimer, 1882; Commentaria in Aristotelem Graeca 11. | 131,244 |
| 4015.001 | Joannes Philoponus | In Aristotelis categorias commentarium | Cat | commentary | Ed. Busse, A. Berlin: Reimer, 1898; Commentaria in Aristotelem Graeca 13.1. | 63,906 |
| 4015.002 | Joannes Philoponus | In Aristotelis analytica priora commentaria | APr | commentary | Ed. Wallies, M. Berlin: Reimer, 1905; Commentaria in Aristotelem Graeca 13.2. | 151,679 |
| 4015.003 | Joannes Philoponus | In Aristotelis analytica posteriora commentaria (prooemium e codd. BRL) | APo | commentary | Ed. Wallies, M. Berlin: Reimer, 1909; Commentaria in Aristotelem Graeca 13.3. | 1,588 |
| 4015.004 | Joannes Philoponus | In Aristotelis analytica posteriora commentaria | APo | commentary | Ed. Wallies, M. Berlin: Reimer, 1909; Commentaria in Aristotelem Graeca 13.3. | 137,355 |
| 4015.005 | Joannes Philoponus | In Aristotelis meteorologicorum librum primum commentarium | Mete | commentary | Ed. Hayduck, M. Berlin: Reimer, 1901; Commentaria in Aristotelem Graeca 14.1. | 51,878 |
| 4015.006 | Joannes Philoponus | In Aristotelis libros de generatione et corruptione commentaria | GC | commentary | Ed. Vitelli, H. Berlin: Reimer, 1897; Commentaria in Aristotelem Graeca 14.2. | 101,557 |
| 4015.007 | Joannes Philoponus | In libros de generatione animalium commentaria | GA | commentary | Ed. Hayduck, M. Berlin: Reimer, 1903; Commentaria in Aristotelem Graeca 14.3. | 93,229 |
| 4015.008 | Joannes Philoponus | In Aristotelis libros de anima commentaria | DA | commentary | Ed. Hayduck, M. Berlin: Reimer, 1897; Commentaria in Aristotelem Graeca 15. | 230,700 |
| 4015.009 | Joannes Philoponus | In Aristotelis physicorum libros commentaria | Phys | commentary | Ed. Vitelli, H. Berlin: Reimer, 16:1887; 17:1888; Commentaria in Aristotelem Graeca 16 : 17. | 292,680 |
| 4016.002 | Ammonius | In Aristotelis categorias commentarius | Cat | commentary | Ed. Busse, A. Berlin: Reimer, 1895; Commentaria in Aristotelem Graeca 4.4. | 27,147 |
| 4016.003 | Ammonius | In Aristotelis librum de interpretatione commentarius | Int | commentary | Ed. Busse, A. Berlin: Reimer, 1897; Commentaria in Aristotelem Graeca 4.5. | 95,121 |
| 4016.004 | Ammonius | In Aristotelis analyticorum priorum librum i commentarium | APr | commentary | Ed. Wallies, M. Berlin: Reimer, 1899; Commentaria in Aristotelem Graeca 4.6. | 14,260 |
| 4016.005 | Ammonius | In Aristotelis analytica priora [Sp.] | APr | commentary | Ed. Wallies, M. Berlin: Reimer, 1899; Commentaria in Aristotelem Graeca 4.6. | 19,583 |
| 4017.001 | Syrianus | In Aristotelis metaphysica commentaria | Meta | commentary | Ed. Kroll, W. Berlin: Reimer, 1902; Commentaria in Aristotelem Graeca 6.1. | 75,574 |
| 4018.001 | Asclepius | In Aristotelis metaphysicorum libros A-Z commentaria | Meta | commentary | Ed. Hayduck, M. Berlin: Reimer, 1888; Commentaria in Aristotelem Graeca 6.2. | 174,212 |
| 4019.001 | Olympiodorus | Prolegomena | Cat | prolegomena | Ed. Busse, A. Berlin: Reimer, 1902; Commentaria in Aristotelem Graeca 12.1. | 10,020 |
| 4019.002 | Olympiodorus | In Aristotelis categorias commentarium | Cat | commentary | Ed. Busse, A. Berlin: Reimer, 1902; Commentaria in Aristotelem Graeca 12.1. | 48,288 |
| 4019.003 | Olympiodorus | In Aristotelis meteora commentaria | Mete | commentary | Ed. Stüve, G. Berlin: Reimer, 1900; Commentaria in Aristotelem Graeca 12.2. | 104,384 |
| 4019.008 | Olympiodorus | Scholia in Aristotelis librum de interpretatione (e cod. Vat. Urbin. gr. 35) | Int | scholia | Ed. Tarán, L. Meisenheim am Glan: Hain, 1978; Beiträge zur klassischen Philologie 95. | 2,573 |
| 4020.002 | Elias | Eliae (olim Davidis) in Aristotelis categorias commentarium | Cat | commentary | Ed. Busse, A. Berlin: Reimer, 1900; Commentaria in Aristotelem Graeca 18.1. | 56,062 |
| 4020.003 | Elias | Commentarius in Aristotelis analytica priora | APr | commentary | Ed. Westerink, L.G., 1961; Mnemosyne, ser. 4, vol. 14. | 2,172 |
| 4026.001 | Anonymi In Aristotelis Artem Rhetoricam Rhet. | In Aristotelis artem rhetoricam commentarium | Rhet | commentary | Ed. Rabe, H. Berlin: Reimer, 1896; Commentaria in Aristotelem Graeca 21.2. | 99,113 |
| 4026.002 | Anonymi In Aristotelis Artem Rhetoricam Rhet. | Fragmentum commentarii in Aristotelis rhetorica | Rhet | fragments | Ed. Rabe, H. Berlin: Reimer, 1896; Commentaria in Aristotelem Graeca 21.2. | 2,086 |
| 4026.003 | Anonymi In Aristotelis Artem Rhetoricam Rhet. | Fragmentum paraphrasis in Aristotelis rhetorica | Rhet | paraphrase | Ed. Rabe, H. Berlin: Reimer, 1896; Commentaria in Aristotelem Graeca 21.2. | 958 |
| 4027.001 | Anonymi In Aristotelis Categorias | Paraphrasis categoriarum | Cat | paraphrase | Ed. Hayduck, M. Berlin: Reimer, 1883; Commentaria in Aristotelem Graeca 23.2. | 32,415 |
| 4030.001 | Sophonias | In Aristotelis libros de anima paraphrasis | DA | paraphrase | Ed. Hayduck, M. Berlin: Reimer, 1883; Commentaria in Aristotelem Graeca 23.1. | 70,198 |
| 4031.001 | Eustratius | In Aristotelis analyticorum posteriorum librum secundum commentarium | APo | commentary | Ed. Hayduck, M. Berlin: Reimer, 1907; Commentaria in Aristotelem Graeca 21.1. | 105,218 |
| 4031.002 | Eustratius | In Aristotelis ethica Nicomachea i commentaria | EN | commentary | Ed. Heylbut, G. Berlin: Reimer, 1892; Commentaria in Aristotelem Graeca 20. | 44,715 |
| 4031.003 | Eustratius | In Aristotelis ethica Nicomachea vi commentaria | EN | commentary | Ed. Heylbut, G. Berlin: Reimer, 1892; Commentaria in Aristotelem Graeca 20. | 59,786 |
| 4032.001 | Anonymi In Aristotelis Librum Primum Analyticorum Posteriorum Commentarium | In primum librum analyticorum posteriorum commentarium | APo | commentary | Ed. Hayduck, M. Berlin: Reimer, 1907; Commentaria in Aristotelem Graeca 21.1. | 5,069 |
| 4033.001 | Anonymi In Aristotelis Ethica Nicomachea | In ethica Nicomachea ii-v commentaria | EN | commentary | Ed. Heylbut, G. Berlin: Reimer, 1892; Commentaria in Aristotelem Graeca 20. | 49,009 |
| 4033.002 | Anonymi In Aristotelis Ethica Nicomachea | In ethica Nicomachea vii commentaria | EN | commentary | Ed. Heylbut, G. Berlin: Reimer, 1892; Commentaria in Aristotelem Graeca 20. | 23,978 |
| 4033.003 | Anonymi In Aristotelis Ethica Nicomachea | In ethica Nicomachea paraphrasis (pseudepigraphum olim a Constantino Palaeocappa confectum et olim sub auctore He | EN | paraphrase | Ed. Heylbut, G. Berlin: Reimer, 1889; Commentaria in Aristotelem Graeca 19.2. | 98,957 |
| 4034.001 | Michael | In ethica Nicomachea ix-x commentaria | EN | commentary | Ed. Heylbut, G. Berlin: Reimer, 1892; Commentaria in Aristotelem Graeca 20. | 64,004 |
| 4034.002 | Michael | In parva naturalia commentaria | PN | commentary | Ed. Wendland, P. Berlin: Reimer, 1903; Commentaria in Aristotelem Graeca 22.1. | 49,558 |
| 4034.003 | Michael | In libros de partibus animalium commentaria | PA | commentary | Ed. Hayduck, M. Berlin: Reimer, 1904; Commentaria in Aristotelem Graeca 22.2. | 40,625 |
| 4034.004 | Michael | In libros de animalium motione commentarium | MA | commentary | Ed. Hayduck, M. Berlin: Reimer, 1904; Commentaria in Aristotelem Graeca 22.2. | 9,608 |
| 4034.005 | Michael | In librum de animalium incessu commentarium | IA | commentary | Ed. Hayduck, M. Berlin: Reimer, 1904; Commentaria in Aristotelem Graeca 22.2. | 13,608 |
| 4034.006 | Michael | In librum quintum ethicorum Nicomacheorum commentarium | EN | commentary | Ed. Hayduck, M. Berlin: Reimer, 1901; Commentaria in Aristotelem Graeca 22.3. | 28,123 |
| 4034.008 | Michael | In Aristotelis sophisticos elenchos commentarius (+ Pseudo-Alexander 1) (olim sub auctore Alexandro Aphrodisiens | SE | commentary | Ed. Wallies, M. Berlin: Reimer, 1898; Commentaria in Aristotelem Graeca 2.3. | 71,570 |
| 4034.009 | Michael | In Aristotelis sophisticos elenchos commentarius (selecta) (+ Pseudo-Alexander 2 % commentarium 5) | SE | commentary | Ed. Ebbesen, S. Leiden: Brill, 1981; Corpus Latinum commentariorum in Aristotelem Graecorum 7. | 5,829 |
| 4165.001 | Anonymi In Aristotelis Librum De Interpretatione | Commentarium in librum de interpretatione (e cod. Paris. gr. 2064) (fort. auctore quodam Alexandrino vel Constant | Int | commentary | Ed. Tarán, L. Meisenheim am Glan: Hain, 1978; Beiträge zur klassischen Philologie 95. | 19,925 |
| 4187.006 | Leo Magentinus | Commentarium in Aristotelis sophisticos elenchos (excerpta e cod. Vat. gr. 244) | SE | commentary | Ed. BülowJacobsen, A., Ebbesen, S., 1982; Cahiers de l’Institut du moyenâge grec et latin 43. | 729 |
| 4187.008 | Leo Magentinus | Commentarium in Aristotelis sophisticos elenchos (excerpta praecipue e cod. Vat. gr. 244) | SE | commentary | Ed. Ebbesen, S. Leiden: Brill, 1981; Corpus Latinum commentariorum in Aristotelem Graecorum 7. | 4,917 |
| 4187.009 | Leo Magentinus | Commentarium in Aristotelis categorias (excerptum e cod. Vat. gr. 244) | Cat | commentary | Ed. Ebbesen, S. Leiden: Brill, 1981; Corpus Latinum commentariorum in Aristotelem Graecorum 7. | 397 |
| 4193.002 | Anonymi In Aristotelis Sophisticos Elenchos | Scholia in sophisticos elenchos (+ commentarium 2) | SE | scholia | Ed. Ebbesen, S. Leiden: Brill, 1981; Corpus Latinum commentariorum in Aristotelem Graecorum 7. | 14,597 |
| 4193.003 | Anonymi In Aristotelis Sophisticos Elenchos | Scholia in sophisticos elenchos (excerpta e codd. Hierosol. S. Sepulchri 150, Paris. Coislin. 327, Vat. Reg. gr. | SE | scholia | Ed. Ebbesen, S. Leiden: Brill, 1981; Corpus Latinum commentariorum in Aristotelem Graecorum 7. | 7,189 |
| 4193.004 | Anonymi In Aristotelis Sophisticos Elenchos | Scholia in sophisticos elenchos (excerpta) (+ commentarium 1) | SE | scholia | Ed. Ebbesen, S. Leiden: Brill, 1981; Corpus Latinum commentariorum in Aristotelem Graecorum 7. | 4,082 |
| 4193.010 | Anonymi In Aristotelis Sophisticos Elenchos | Commentarium in sophisticos elenchos (+ Anonymus Mutinensis) (excerpta e codd. Mutinensi, busta 1.II.6; Vat. gr. | SE | commentary | Ed. Ebbesen, S. Leiden: Brill, 1981; Corpus Latinum commentariorum in Aristotelem Graecorum 7. | 1,155 |
| 4193.012 | Anonymi In Aristotelis Sophisticos Elenchos | In Aristotelis sophisticos elenchos paraphrasis | SE | paraphrase | Ed. Hayduck, M. Berlin: Reimer, 1884; Commentaria in Aristotelem Graeca 23.4. | 29,500 |
| 4201.001 | Joannes Chortasmenus | In Aristotelis sophisticos elenchos (excerpta e codd. Bolon., B.U. gr. 3637; Lond., B.L. Harl. 5697; Flor. Laur. | SE | commentary | Ed. Ebbesen, S. Leiden: Brill, 1981; Corpus Latinum commentariorum in Aristotelem Graecorum 7. | 986 |
| 5015.001 | Scholia In Aristotelem | Scholia in Aristotelis sophisticos elenchos (scholia recentiora) (e cod. Vat. Urb. gr. 35) | SE | scholia | Ed. BülowJacobsen, A., Ebbesen, S., 1982; Cahiers de l’Institut du moyenâge grec et latin 43. | 12,188 |
| 5015.002 | Scholia In Aristotelem | Scholia in Aristotelis sophisticos elenchos (scholia recentiora) | SE | scholia | Ed. Ebbesen, S. Leiden: Brill, 1981; Corpus Latinum commentariorum in Aristotelem Graecorum 7. | 1,396 |
| 5015.003 | Scholia In Aristotelem | Scholia in Aristotelis ethica Nicomachea (scholia vetera et recentiora) (e cod. Paris. gr. 1854) | EN | scholia | Ed. Cramer, J.A. Oxford: Oxford University Press, 1839, Repr. 1967. | 16,956 |
| 9004.001 | Anonymi In Aristotelis Librum Alterum Analyticorum Posteriorum Commentarium | Anonymi in analyticorum posteriorum librum alterum commentarium | APo | commentary | Ed. Wallies, M. Berlin: Reimer, 1909; Commentaria in Aristotelem Graeca 13.3. | 16,524 |
| 9019.001 | Stephanus | In Aristotelis librum de interpretatione commentarium | Int | commentary | Ed. Hayduck, M. Berlin: Reimer, 1885; Commentaria in Aristotelem Graeca 18.3. | 26,020 |
| 9020.001 | Stephanus | In artem rhetoricam commentaria | Rhet | commentary | Ed. Rabe, H. Berlin: Reimer, 1896; Commentaria in Aristotelem Graeca 21.2. | 21,036 |
