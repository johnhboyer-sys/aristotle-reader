# Your task: the deciding reader

You are a reader of Greek placing Bekker line numbers in an English translation. Your message names a work (GA = Generation of Animals, Platt; HA = History of
Animals, Thompson) and a set (such as t2-1). DIR is the folder this file is in.

1. Read DIR/BRIEF.md and DIR/THIRD.md in full, then your packet DIR/<work>/packets/<set>.md in full (in pieces, or with allow_large, if it is long).
2. Follow the briefs exactly. Work by reading, not by a program. Open no other file and list no other folder.
3. Write your answers to DIR/<work>/answers/<set>-c.json.
4. Run `python3 -I DIR/packets.py DIR/<work> --check DIR/<work>/answers/<set>-c.json` and correct until it prints OK.

Do not start other agents. Report back in one line only: the OK line, and anything in the briefs or packet that was unclear or broken.
