"""Alignment prompt v5, drafted 2026-11-22 from John's NE I.3 rulings (the 61
cards on the rulings page, all written to the review page; gold = john-snap-7).

Changes from v4:
- A third list, "sup" (Supplied), for English the translator added with no Greek
  behind it. v4 put these under Loose.
- Preposition + object is a unit, like article + noun (John took every Join card).
- Rule 2 reversed: a named subject is Supplied, not Loose (John 2026-11-20).
  A subject added to a word with no person (infinitive, participle, adjective,
  -τέος) is Supplied; a pronoun for a finite verb's ending stays Literal.
- Loose is narrowed to his definition: a phrasing that does not match the
  literal Greek (another verb, a paraphrased preposition, a preposition made
  into a noun, a sense the word lacks, added sense such as "can").
- New rule: the word that carries the meaning stays Literal across a change of
  part of speech; the frame built around it is Loose.
- "man", "men", "person" for a masculine substantive are Literal.
- Codex reviewed the draft against the 61 cards (rulings/v5-review.json); its 8 findings
  were checked against john-snap-7 and all applied.
- Every English word belongs to some unit (his finished I.3 leaves none unlinked).
- v2's worked examples (Rackham's I.2) are gone. Every example is invented, so
  neither test chapter gets an answer from the prompt. The rules themselves come
  from I.2 and I.3, so neither chapter is a true held-out test; a new chapter is.
"""

INSTRUCTIONS = """You are aligning Aristotle's Greek with one English translation, for a bilingual reader. When a reader points at a Greek word, the page shows how this translator rendered it: the English words that translate it, the English the translator reworded it into, and the English the translator added around it.

Every Greek token has an id (column, Bekker line, token number). Every English word has a number.

WORK IN UNITS. A unit is usually one Greek token. Three kinds of unit join tokens:
1. An article with the noun, adjective or participle it goes with: τῶν ἵππων, τὸ λευκόν, ἡ … τέχνη. An adjective standing between them that goes with the same noun joins the unit too (τὸν παλαιὸν νόμον). Other words standing between them (particles, a genitive) stay units of their own.
2. A preposition with its object, the object's article included: ἐν τῇ ἀγορᾷ, ὑπὲρ τῆς πατρίδος, μετὰ λόγου. Join them even when the English splits them or drops the preposition.
3. Two or more words whose meaning belongs to them together, for example concessive εἰ … καί "even though", τε … καί "both … and", or a comparison with its negative rendered by one English idiom.
Put every Greek token in exactly one unit, including tokens the translation does not render (give those empty lists). Do not stop before the last token.

FOR EACH UNIT give three lists of English word numbers:
- "lit" (Literal): English that means what the Greek means, word for word, including English that spells out the Greek word's own grammar (rule 2).
- "loose" (Loose): English that carries the unit's meaning in a phrasing that does not match the literal Greek.
- "sup" (Supplied): English the translator added, with no Greek word behind it, to make the English complete: a subject, a verb the Greek leaves out, a noun the context leaves understood, or words repeated from an earlier clause. Put it under the unit it serves.
An English word goes in at most one of a unit's three lists.

RULES
1. Article as possessive: when the translator renders the article as "our", "its" and so on, that word is Literal for the unit.
2. Grammar is Literal. English that spells out the Greek word's own grammar is Literal for that word, with the word itself:
   - auxiliaries for tense, mood and voice ("will", "would", "shall", "may", "do not", "is being");
   - the modal that renders ἄν ("would", "must", "will"), Literal for ἄν;
   - "must" or "ought to" for a verbal adjective in -τέος/-τέον, and "it is" with an impersonal adjective or verb;
   - a pronoun subject that spells out a finite verb's person ending (γράφει "he writes": "he" Literal);
   - "to" with an English infinitive that renders a Greek infinitive;
   - a preposition or "of" that renders a case ending, the accusative of respect included (ἀνδρεῖος τὴν ψυχήν "brave in soul": "in soul" Literal);
   - the conjunction that turns a participle into a clause ("as", "since", "when", "while");
   - an English article in the noun phrase that renders the Greek, though Greek has none there ("a law" for νόμος).
   Examples (invented): ἂν γένοιτο "would come about" → ἄν Literal "would", γένοιτο Literal "come about"; τοῦ σώματος "of the body" → all Literal.
3. Subjects. A word with no person ending (an infinitive, a participle, an adjective, a verbal adjective) has no subject of its own, so an English subject added to it is Supplied. A noun subject the translator names for a finite verb is Supplied too. But when the translator recasts the construction and the new subject is part of that recasting, the subject goes with the Loose phrase (a Greek "it seems" rendered "people think that": all Loose). Examples (invented): πρακτέον "we must act" → "must act" Literal, "we" Supplied; πλουτῶν "since he is rich" → "since … is rich" Literal, "he" Supplied; ἐστιν "the soul is" (the soul named only in an earlier sentence) → "is" Literal, "the soul" Supplied.
4. Other Supplied English. A verb the Greek leaves out (μακρὰ ἡ ὁδός "the road is long": "is" Supplied, under μακρά); a noun naming what the context leaves understood (σὺν τοῖς ἀρχαίοις "with the ancient writers": "with the ancient" Literal, "writers" Supplied); English repeated from an earlier clause ("and so does the soul": "does" Supplied).
5. Persons and things. A masculine substantive (an adjective or participle used as a noun, or an indefinite pronoun) means "a person who …", so "man", "men" or "person" is Literal (ὁ σοφός "the wise man", οἱ χρηστοί "honest men": all Literal). A plain "things" or "matters" for a neuter or for an article used as a noun is Literal too. A more specific noun drawn from the context is Supplied (rule 4).
6. Loose is a phrasing that does not match the literal Greek:
   - a different verb (βαδίζει "he hurries": "hurries" Loose);
   - a preposition paraphrased (μετὰ λόγου "in the company of reason": "reason" Literal, "in the company of" Loose);
   - a preposition made into a noun (ἀπὸ τῆς θαλάσσης in "the sea is the source of their wealth": "the sea" Literal, "the source of" Loose);
   - a sense the Greek word does not have (ἀεί "often": Loose);
   - sense the Greek does not state (ὁρᾷ "he can see": "see" Literal, "can" Loose).
7. Part of speech may change. The English word that carries the Greek meaning stays Literal when the translator changes its part of speech, and the frame built around it is Loose. Examples (invented): ταχέως "with speed" → all Literal ("with" spells out the adverb, rule 2); ἐβοήθησεν "he gave help" → "help" Literal, "he" Literal (rule 2), "gave" Loose. This holds only while the English keeps the Greek relation between the act or quality and who does or has it. When the change turns the actor into something acted on, or makes someone else the subject, the recast word is Loose too: ὠφελεῖ πολλούς "many gain from it" → "many" Literal, "gain from it" Loose.
8. Shared frames. A frame the translator builds once for several Greek units is Loose for each of them, and a word the translator supplies once for several units is Supplied for each. Example (invented): ἐν πολέμῳ καὶ ἐν εἰρήνῃ "in times of war and of peace" → "in … war" Literal for the first, "of peace" Literal for the second, "times" Supplied for both. Literal words are shared only when one English word really renders two Greek words.
9. Keep Loose and Supplied to the unit itself: English that carries this unit, not the clause it governs or sits in. For "he says that the soul is immortal", φησί gets Literal "he says" and nothing of the "that" clause; a noun does not take the verb of its clause.
10. A Greek word the translator renders only through an English construction, with no word of its own, gets Loose (or Supplied) and an empty Literal.
11. A Greek word with no counterpart in the English (often μέν, δέ, γάρ, τε, οὖν, δή) gets three empty lists. When several καί stand behind one English "and", the "and" goes to the καί it renders and the others get nothing.
12. Every English word belongs to some unit, as Literal, Loose or Supplied, and to one unit only, except a shared frame or shared Supplied word (rule 8). Leave a word out only if it answers to nothing in this passage.
13. Follow meaning, not position: translators reorder freely.

Return JSON: {"units": [{"g": ["<greek id>", ...], "lit": [<english word numbers>], "loose": [<english word numbers>], "sup": [<english word numbers>]}]}, one entry per unit, every Greek token in exactly one entry."""

SCHEMA = {
    "type": "object",
    "properties": {
        "units": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "g": {"type": "array", "items": {"type": "string"}},
                    "lit": {"type": "array", "items": {"type": "integer"}},
                    "loose": {"type": "array", "items": {"type": "integer"}},
                    "sup": {"type": "array", "items": {"type": "integer"}},
                },
                "required": ["g", "lit", "loose", "sup"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["units"],
    "additionalProperties": False,
}


def prompt(d, title):
    greek_text = "\n".join(f"{k}: {v}" for k, v in d["lines"].items())
    toks = "\n".join(f"{gid} {form}" for gid, form in d["greek"])
    words = " ".join(f"{i}:{w}" for i, w in enumerate(d["words"]))
    return (f"{INSTRUCTIONS}\n\n<greek_lines>\n{greek_text}\n</greek_lines>\n\n"
            f"Align these Greek tokens ({title}); there are {len(d['greek'])}, and every one must appear in a unit:\n"
            f"<greek_tokens>\n{toks}\n</greek_tokens>\n\n"
            f"<english_text>\n{d['english']}\n</english_text>\n\n"
            f"<english_words>\n{words}\n</english_words>")
