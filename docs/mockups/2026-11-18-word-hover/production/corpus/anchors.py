"""anchors.py: out/align-haiku.json for the mock, NE Book I with every chapter's units from the Haiku batch."""
import json, glob, re
from pathlib import Path
PROD = Path("/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/word-hover-i3/docs/mockups/2026-11-18-word-hover/production")
d = json.loads((PROD / "site-design/out/align.json").read_text())
bad = []
for c in d["chapters"]:
    cut = json.loads((PROD / "cuts" / f"en-1-{c}.json").read_text()); pos = {g: i for i, (g, _) in enumerate(cut["greek"])}
    files = sorted(glob.glob(str(PROD / f"corpus/out/en-1-{c}-p*-claude-haiku-5-5.json")), key=lambda f: int(re.search(r"-p(\d+)-", f).group(1)))
    units = [u for f in files for u in (json.load(open(f)).get("units") or [])]
    seen = sorted(pos[k] for u in units for k in u["g"] if k in pos)
    if seen != list(range(len(pos))): bad.append(f"I.{c}: {len(set(seen))}/{len(pos)} tokens covered, {len(seen) - len(set(seen))} repeated, {len(files)} parts")
    d["align"][c] = [{"t": sorted(pos[k] for k in u["g"] if k in pos), "lit": sorted(u["lit"]), "loose": sorted(u["loose"]), "sup": sorted(u.get("sup", []))} for u in units if any(k in pos for k in u["g"])]
(PROD / "site-design/out/align-haiku.json").write_text(json.dumps(d, separators=(",", ":")))
print("written;", "; ".join(bad) or "every chapter covered")
