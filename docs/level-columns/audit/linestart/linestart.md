# Line-start tick placement (audit, 2026-12-07; read-only, nothing applied)
Code: ls.py (method), gate.py (Taylor gate), run_main.py, ls_other.py. Rows: rows-*.json. Proposed anchors: proposed-anchors-*.yaml. Output of runs: gate-round1.txt, run_main.txt, other.txt.

Rule: tick at the English of L's first Greek words, never the bulk. Reordering is a FLAG only.
Method: Literal+Loose links; a unit's English words are shared out over its Greek tokens in order (token k of n gets the k-th slice). Skip tokens with no link and postpositives (δέ γάρ μέν οὖν τε γε δή ἄρα τοίνυν μέντοι ἄν που δῆτα τοι γοῦν δήπου; accents stripped). Take first 3 content tokens: A1 = earliest word of token 1; words of tokens 2-3 count if within [A1-6, A1+10]; anchor = earliest. Snap back up to 3 words over English function words (articles, prepositions, conjunctions, thus/also/farther...) when no clause mark precedes and the word links to no other line. Tick text = 9 words from there.
Flag (not applied): first-after-bulk (anchor > median English of the line's other tokens); first-far-before-bulk (> 20 words before it); first-before-prev-end (anchor > 5 words before English of the previous line's last content token).
Round 2 (tested, dropped): when leading tokens had no link, interpolate between previous line's last linked word and the anchor. Gate 20: same 19/20; all Taylor 181/263 against 183 in round 1.
