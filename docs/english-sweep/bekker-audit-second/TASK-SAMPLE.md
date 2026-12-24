# Your task: a fresh reading

You were given one or more folders, each with a packet (such as `s1x1`) and a reader letter.

1. Read `BRIEF.md` in the folder, all of it. It is the standard. (Its section on the packet describes a longer kind: here every number has a short block of its own, the Greek and then the English, and
   words are counted afresh in every block from its own first word.)
2. Read `packets/<packet>.md` in full (use `offset` and `limit` if the tool cuts it). Place the starred line of every block by your own reading, applying the rules one after another and making R7's count in
   writing wherever an earlier line's English follows the place. Write `answers/<packet>-<letter>.json`, one object a block in the packet's order, in the form BRIEF.md gives, and run
   `python3 -I check.py answers/<packet>-<letter>.json` in the folder until it prints OK.
3. Reply with one line a packet, "`s1x1` OK 60".

Blind: open nothing but `BRIEF.md`, your packet, the longer packet a block names when it is too short, and your own answer file. Not other readers' answers, not any repository or web page.
No script may choose or suggest a place; code may only write out the JSON you decided and run the check. Name any script after your folder, packet and letter. Do not start other agents.
