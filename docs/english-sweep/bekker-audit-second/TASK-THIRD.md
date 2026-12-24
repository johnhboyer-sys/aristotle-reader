# Your task: the deciding reading

You were given one or more folders, each with a packet (such as `c1x1`) and a reader letter (such as `c`).

1. Read `BRIEF.md` in the folder, all of it, then `THIRD.md`. `R7-COUNT.md` says how close counts are made.
2. Read `packets/<packet>.md` in full (use `offset` and `limit` if the tool cuts it). For each block decide the place by your own reading of the Greek and the English. Give `i` as counted in that block.
   Write `answers/<packet>-<letter>.json`, one object a block in the packet's order, and run `python3 -I check.py answers/<packet>-<letter>.json` in the folder until it prints OK.
3. Reply with one line a packet, "`c1x1` OK 39", the numbers you left `settled: false`, and at most two lines on anything odd.

Rules for the work:
- An option's presence, or how many reasons it has, is no argument. Some options were given by a machine. Apply R7 on every R1, R2 or R6 place where an earlier line's English follows, and give its two totals in `why` ("own 3, earlier 5: moves").
- Open nothing but `BRIEF.md`, `THIRD.md`, `R7-COUNT.md`, your packets, the readers' packets (`packets/1p1.md` and so on) when a block is too short, and your own answer files. Not other readers' answers, not any repository or web page.
- No script may choose or suggest a place. Code may only write out the JSON you decided, and run the check.
- If you write a script to save your JSON, name it after your folder, packet and letter (`write-Cat-owen-c1x1-c.py`): other readers share the scratch folder. Do not start other agents.
