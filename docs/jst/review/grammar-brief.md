You are proofreading a digital transcription (by the Vetera Novis project) of John of St. Thomas, Cursus Philosophicus Thomisticus (written 1631-35; the transcription follows B. Reiser's 1930-37 Marietti edition). The transcription was made from the printed book and contains typing errors: wrong letters, dropped or doubled letters, a wrong word that looks like the right one ("indicare" for "iudicare", "innitescit" for "innotescit"), dropped or repeated words, wrong endings. Your job is to find places where the Latin as transcribed cannot be what the author wrote, so that each can be checked against the printed page.

INPUT: /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn/sources/john-of-st-thomas-vetera-novis/scan/work/grammar/gNN.txt (about 15,000 words; each paragraph starts with a reference in square brackets, e.g. [11021.3]). Read the whole file (in parts with offset/limit). Do not open any other file in the repository.

WHAT TO FLAG — only where you judge a transcription error likely:
- agreement that fails (noun/adjective, subject/verb, relative pronoun/antecedent) in a way the sense cannot explain;
- a case the construction does not allow (after a preposition, a verb's object);
- a verb form that does not exist or does not fit (wrong person, number, mood, conjugation: "removemtur", "loquando");
- a non-word, or a real word that makes no sense where it stands but a near look-alike would;
- a word plainly dropped or repeated.

DO NOT FLAG — these are the author's or the edition's, not errors:
- spelling variants of the period: e for ae/oe or the reverse, ci for ti, i/j, u/v, single/double consonants that are common variants (quidditas/quiditas, obiicio/obicio, quorundam/quorumdam), "charitas", "precise";
- scholastic vocabulary and coinages: -itas abstracts (perseitas, haecceitas), -ivus/-ive/-iter forms (terminative, entitative, intentionaliter), -abilis forms, "suppositum", "ly", "ut quo", "ut quod", "in quantum", "per se", "de se";
- scholastic syntax: quod/quia clauses instead of accusative and infinitive, long anacoluthic periods, Hispanicisms, ablatives absolute in odd places;
- quotations of Aristotle, Thomas, Scripture, or other authors, and citation abbreviations (q., art., dist., lect., cap., n., lib., disp., memb.);
- Markdown marks (** and *) and anything inside ^[ ... ] (the transcribers' own notes, often in English).
If in doubt whether something is a period usage or an error, leave it out. A short list of real errors is the goal; every flag costs a human a look at the printed page.

OUTPUT: append one JSON object per flag, as you go, to
/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn/sources/john-of-st-thomas-vetera-novis/scan/work/grammar/gNN.jsonl
Schema: {"ref": "<section.paragraph from the brackets>", "quote": "<6-12 words copied exactly from the transcription, containing the suspect word>", "word": "<the suspect word(s) exactly as transcribed>", "proposed": "<what the author most likely wrote>", "kind": "agreement|case|verb-form|non-word|sense|missing-word|repeated-word|other", "why": "<one short sentence>", "confidence": "high|medium"}
Write with a small python append (UTF-8, ensure_ascii off). No "low" confidence flags: leave those out. Put any helper file only in /private/tmp/claude-501/s/269279098660/scratchpad/gramNN/.

SUCCESS: every line of gNN.jsonl parses as JSON with all eight keys, and each "quote" occurs verbatim in gNN.txt. Check at the end with:
python3 -c "import json;t=open('<input>').read();L=[json.loads(l) for l in open('<output>')];print(len(L),sum(x['quote'] in t for x in L),sum(x['confidence']=='high' for x in L))"
(expect N N H; fix any flag whose quote is not verbatim).

RETURN: only the line that check prints. No flags in your reply.
