import sys, pickle, json
from pathlib import Path
SCR = Path("/private/tmp/claude-501/-Users-johnboyer-Developer-aristotle-reader/7651045c-d82a-4913-b41f-600727ddb95d/scratchpad/audit")
sys.path.insert(0, "/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn/docs/jst/corrections")
ST = pickle.load(open(SCR/"state.pkl","rb"))
lid = sys.argv[1]; before = int(sys.argv[2]) if len(sys.argv)>2 else 4; after = int(sys.argv[3]) if len(sys.argv)>3 else 4
tome = lid.split("-")[0]
lines = ST["lines"][tome]; vn = ST["vn"][tome]
i = next(k for k, l in enumerate(lines) if l["id"] == lid)
for l in lines[max(i-before,0): i+after+1]:
    m = "*" if l["id"] in ST["ruled"] else " "
    print(f"{m}{l['id']:22s} OCR: {' '.join(l['ocr'])}")
    print(f"  {'':21s} VN : {' '.join(l['vn'])}")
    if l["id"] in ST["ruled"]: print(f"  {'':21s} JOHN: {ST['ruled'][l['id']]['detail']}")
