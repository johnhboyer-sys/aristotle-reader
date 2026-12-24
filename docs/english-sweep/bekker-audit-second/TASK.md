# Your task

You were given a folder, one or two packets (such as `1p1`) and a reader letter (such as `a`).

1. Read `BRIEF.md` in the folder, all of it. It is the standard.
2. For each packet, one after the other: read `packets/<packet>.md` in full (use `offset` and `limit` if the tool cuts it). Place every starred line by reading the Greek and
   the English yourself. Write `answers/<packet>-<letter>.json`, and run `python3 -I check.py answers/<packet>-<letter>.json` in the folder until it prints OK. Look again at any place it
   says runs backwards.
3. Reply with one line a packet, "`1p1` OK 62", and at most two lines on anything odd (another Greek text, English set out of order, faults in the English).

Rules for the work:
- This is a blind reading. Open nothing but `BRIEF.md`, your packets, and your own answer files. Not other readers' answers, not the folder's other files, not any repository or web page.
- No script may choose or suggest a place. Code may only write out the JSON you decided, and run the check. To see how the words are counted near a place you have already chosen, the check's message is enough.
- Read each line's neighbours. Work steadily through to the last line: the end of the packet deserves the same care as its beginning.
- Do not start other agents. Keep `why` to one short clause, with R7's count wherever R7 is in question.
- Other readers work at the same time, and share the scratch folder. If you write a script to save your JSON, name it after your folder, packet and letter (`write-Cat-owen-1p1-a.py`), and never run a script you did not just write under that name.
