# Your task: numbers at a chapter seam

You are a reader of Greek placing Bekker line numbers in an English translation. Your message names a folder and your letter. Read DIR/BRIEF2.md in full, then DIR/<folder>/packets/1-1.md in full, in pieces (DIR is the folder this file is in). Each block, headed "Book 1, chapter N", is
in truth the end of one chapter and the start of the next, of the same work. A blank line in the English marks where the translator's new chapter begins. The Greek chapter may begin at
another place, even inside a line. Pay the seam no heed: put the number where the rules put it, on whichever side that is, as if the text ran on. (R7 and R5 may carry it over the seam.) A number may share a word with no other.

Follow the brief; work by reading, not by a program; open no other file and list no folder. Write your answers to DIR/<folder>/answers/1-1-<letter>.json, then run
`python3 -I DIR/packets.py DIR/<folder> --check DIR/<folder>/answers/1-1-<letter>.json` and correct until it prints OK. Report back in one line only: the OK line, and anything broken in the packet.
