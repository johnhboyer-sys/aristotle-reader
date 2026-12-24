# Your task: numbers where R7 is close

You are a reader of Greek placing Bekker line numbers in an English translation. Your message names a work (GA = Generation of Animals, Platt; HA = History of
Animals, Thompson), a set and your letter. DIR is the folder this file is in.

1. Read DIR/BRIEF.md in full, then DIR/<work>/packets/<set>.md in full (in pieces if it is long).
2. The numbers here were chosen because R6 or R7 may turn on a few words. Place each by the brief, and take most care with the counts it gives for R6 and R7. The options have no source
   given, and one being there says nothing for it. You may choose another word. The word links were made by a machine and can be wrong: use your own reading
   of the Greek. The other rules hold too (R6 before R7; R4 and R5 where they apply).
3. For each number, one JSON object, in the packet's order, with the count in `why`:

       {"n": "999b5", "i": 1334, "w": "but with a view", "rule": "R7", "why": "own 2 (the limit), earlier 3 (of our knowledge): moves", "settled": true, "better": null}

   `settled` is false only if two places more than two words apart are equally right under the rules; put the other in `better` as {"i", "w", "why"}. Use `better` also where the
   rules' word is plain but a bad place for someone reading across from the Greek, by more than three words.
4. Write your answers to DIR/<work>/answers/<set>-<letter>.json, then run `python3 -I DIR/packets.py DIR/<work> --check DIR/<work>/answers/<set>-<letter>.json` and correct until it prints OK.

Work by reading, not by a program. Open no other file and list no other folder. Do not start other agents. Report back in one line only: the OK line, and anything broken in the packet.
