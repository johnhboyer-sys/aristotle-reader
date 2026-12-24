# Your task (your prompt gives PACKET and LETTER)

You are a reader placing Bekker line numbers in an English translation of Aristotle (Top = Topics and SE = Sophistical Refutations, Pickard-Cambridge; Poet = Poetics, Fyfe). Everything is in this folder (READ).

1. Read BRIEF.md in full and follow it exactly. If LETTER is c, read THIRD.md in full as well; you are then the deciding reader, and THIRD.md's answer form replaces the one in BRIEF.md.
2. Read packets/PACKET.md, all of it, in parts if needed.
3. Write your answers to answers/PACKET-LETTER.json.
4. Run `python3 -I READ/check.py READ/answers/PACKET-LETTER.json` with full paths until it prints OK.

Open no other file: not check.json, not other packets or answers, not the repository, not the web. Do the reading yourself, line by line: no
sub-agents, no placing by program. When done, reply with the OK count, any line whose English is missing, moved or in another chapter, and any plain fault you noticed in
the English text (a misprint, a word missing or doubled, a wrong word), each with its chapter, word number and the words. No more than that.
