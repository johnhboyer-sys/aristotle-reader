"""Second half of the VI.2 proposal: Rackham's level-column words for VI.1-2, counted from the new chapter start. Run once, from the repo root, after proposal.patch.
His text is cut at the Greek chapter starts, so 220 of his words move from VI.2 to VI.1; the other translations keep their own chapters and need nothing."""
import json
from pathlib import Path
P = Path('pipeline/data/level/EN/book-06.json'); OLD, NEW = 259, 479      # his words in VI.1, headings included, before and after
D = json.loads(P.read_text(encoding='utf-8')); A = D['t']['english']['a']
two = [x for x in A if x[3] == '2']
assert max(x[4] for x in A if x[3] == '1') < OLD and two[0][:3] == ['1139a', '1', 0], 'already shifted, or not the file this was written for'
for x in two:
    at = OLD + x[4]
    x[3], x[4] = ('1', at) if at < NEW else ('2', at - NEW)
P.write_text(json.dumps(D, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
print(len(two), 'words:', sum(x[3] == '1' for x in two), 'now in VI.1,', sum(x[3] == '2' for x in two), 'renumbered in VI.2')
