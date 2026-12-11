# Source and cut issues found by Fable workers

- Phys-03-05-english (p4): token ids 205a25.0–3 and 205b1.0–1 occur twice in the cut, and 205a25.4–5 have no place in the Greek line; the worker aligned each id once. Some Greek (ἐναντίοις, καθάπερ εἴρηται πρότερον, ἔσται τι at 205b1) is missing from the tokens. Check the Physics book file's 205a25 and 205b1 lines and cut.py's handling of repeated line numbers.
