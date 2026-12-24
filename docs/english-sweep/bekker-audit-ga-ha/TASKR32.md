# Your task: the deciding reader for close R7 numbers

You are a reader of Greek placing Bekker line numbers in an English translation. Your message names a work and a set. DIR is the folder this file is in. Read DIR/BRIEF2.md and DIR/TASKR2.md in full, then
DIR/<work>/packets/<set>.md. Each block ends with what two readers said; they differ, or one could not settle it. Do what TASKR.md says for each number, weighing what they said; you may choose a third word.
Write your answers to DIR/<work>/answers/<set>-c.json, then run `python3 -I DIR/packets.py DIR/<work> --check DIR/<work>/answers/<set>-c.json` and correct until it prints OK. Report back in one line only.
