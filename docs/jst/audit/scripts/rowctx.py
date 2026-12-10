import sys, csv, pickle, re
from pathlib import Path
SCR = Path("/private/tmp/claude-501/-Users-johnboyer-Developer-aristotle-reader/7651045c-d82a-4913-b41f-600727ddb95d/scratchpad/audit")
ROOT = Path("/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn")
csv.field_size_limit(10**8)
rows = {r["n"]: r for r in csv.DictReader(open(ROOT/"docs/jst/corrections/vn-corrections.tsv"), delimiter="\t")}
ST = pickle.load(open(SCR/"state.pkl","rb"))
rl = {}
for r in ST["rows"]: rl[str(r["n"])] = r["lines"]
for n in sys.argv[1:]:
    r = rows[n]
    print(f"##### row {n} [{r['kind']}] {r['print_location']} | {r['source_file']} | {r['status'][:100]}")
    print(f"   VN ctx : {r['vn_context']}")
    print(f"   vn_reads: {r['vn_reads']!r}  ->  should: {r['should_read']!r}")
    print(f"   find: {r['find']!r}\n   repl: {r['replace']!r}")
    lids = rl[n]
    tome = lids[0].split("-")[0]; lines = ST["lines"][tome]
    idx = [k for k, l in enumerate(lines) if l["id"] in lids]
    for l in lines[max(min(idx)-2,0): max(idx)+3]:
        m = "*" if l["id"] in ST["ruled"] else " "
        print(f"  {m}{l['id']:20s} O: {' '.join(l['ocr'])}")
        print(f"   {'':20s} V: {' '.join(l['vn'])}")
        if l["id"] in ST["ruled"]: print(f"   {'':20s} J: {ST['ruled'][l['id']]['detail']}")
