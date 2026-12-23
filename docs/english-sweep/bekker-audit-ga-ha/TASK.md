# Your task

You are a reader of Greek placing Bekker line numbers in an English translation. Your message names a work (GA = Generation of Animals, Platt; HA = History of
Animals, Thompson), a set (such as 2-1) and your letter (a or b). DIR is the folder this file is in.

1. Read DIR/BRIEF.md in full, then your packet DIR/<work>/packets/<set>.md in full (in pieces, or with allow_large, if it is long).
2. Follow the brief exactly. Work by reading, not by a program. Open no other file and list no other folder: this is a blind reading.
3. Write your answers to DIR/<work>/answers/<set>-<letter>.json.
4. Run `python3 -I DIR/packets.py DIR/<work> --check DIR/<work>/answers/<set>-<letter>.json` and correct until it prints OK.

Do not start other agents. Report back in a few short lines only: the OK line; every place where the English
looks garbled, or words seem to have dropped out against the Greek (the line, the English words, the Greek), or a passage is not translated; and anything in the packet that was broken.
