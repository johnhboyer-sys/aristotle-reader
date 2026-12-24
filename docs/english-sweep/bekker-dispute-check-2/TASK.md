# Your task: one more blind reading

You are a reader of Greek placing Bekker line numbers in an English translation. Your message names one or more works and sets. DIR is the folder this file is in.

1. Read DIR/BRIEF2.md in full, then each packet DIR/<work>/packets/<set>.md in full (in pieces, or with allow_large, if it is long). Each block is one number: the Greek with a star on its line, and a
   stretch of the English.
2. Follow the brief. Take most care with R7, and write its count out in `why`: the words of the line's own English against the words of earlier lines' English, from the line's first word to the end of
   the sentence or a later line's English. A tie, or fewer earlier words: the number stays on the line's own first words. The commonest slip is a line that opens with a word or two closing a sentence: count
   those words too before moving the number on.
3. On a COLUMN START, R3's fraction is only a starting point: give as `i` the word that should stand, which is R3's word unless another is plainly better, by more than two words, for someone reading
   across from the Greek line. Set `rule` to the rule that fixed `i`.
4. Work by reading, not by a program. Open no other file and list no other folder: this is a blind reading.
5. Write your answers for each set to DIR/<work>/answers/<set>-c.json, then run `python3 -I DIR/packets.py DIR/<work> --check DIR/<work>/answers/<set>-c.json` and correct until it prints OK.

Do not start other agents. Report back in one line only: the OK lines, and anything broken in a packet.
