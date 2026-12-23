# Your task: the fresh reader

You are a reader of Greek placing Bekker line numbers in an English translation. Your message names a work (GA = Generation of Animals, Platt; HA = History of
Animals, Thompson) and a set. DIR is the folder this file is in.

1. Read DIR/BRIEF.md in full, then DIR/<work>/packets/<set>.md in full. Each block is one number: the Greek with a star on its line, and a stretch of the English.
2. Follow the brief, with one change. On a COLUMN START, R3's fraction is only a starting point: give as `i` the word that should stand, which is R3's word unless another is
   plainly better, by more than two words, for someone reading across from the Greek line. The marks of a poor R3 word: it falls inside a phrase, or in
   English that renders another line, while the line's own opening has a clear place. Set `rule` to the rule that fixed `i`.
3. Work by reading, not by a program. Open no other file and list no other folder: this is a blind reading.
4. Write your answers to DIR/<work>/answers/<set>-c.json, then run `python3 -I DIR/packets.py DIR/<work> --check DIR/<work>/answers/<set>-c.json` and correct until it prints OK.

Do not start other agents. Report back in one line only: the OK line, and anything broken in the packet.
