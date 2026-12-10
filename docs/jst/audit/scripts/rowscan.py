import sys, csv, json, re, pickle, collections
from pathlib import Path
SCR = Path("/private/tmp/claude-501/-Users-johnboyer-Developer-aristotle-reader/7651045c-d82a-4913-b41f-600727ddb95d/scratchpad/audit")
ROOT = Path("/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn")
csv.field_size_limit(10**8)
rows = list(csv.DictReader(open(ROOT/"docs/jst/corrections/vn-corrections.tsv"), delimiter="\t"))
def nw(s): return len(re.findall(r"[^\W_]+", s))
print("rows", len(rows))
c = collections.Counter()
for r in rows:
    a, b = nw(r["vn_reads"]), nw(r["should_read"])
    if r["kind"] in ("word",) and a != b:
        c["word kind, uneven"] += 1
        print("UNEVEN", r["n"], r["kind"], r["print_location"], "|", r["vn_reads"][:90], "->", r["should_read"][:90], "|", r["source_file"], "|", r["status"][:60])
for r in rows:
    if r["kind"] == "extra word" or (r["kind"]=="word" and nw(r["vn_reads"]) >= 4):
        print("EXTRA/LONG", r["n"], r["kind"], r["print_location"], "|", r["vn_reads"][:120], "->", r["should_read"][:60], "|", r["source_file"], "|", r["status"][:60])
