"""Review pages for the hidden slips (adjudicate_vn.py on adj-queue/slip-flags.jsonl,
outputs in scan/work/adj-out-slip/).

    python3 -I docs/jst/review/slip_cards.py john OUT_DIR       # the 136 the readers left open
    python3 -I docs/jst/review/slip_cards.py spot OUT_DIR [N]   # N (30) of the 149 vn-wrong, at random

The spot check is the first machine verdicts' own (spot-vn-wrong-100): John rules a
random sample against the ink; if VN is never right, the 149 join the machine verdicts.
A card where Opus's line equals VN's letter for letter is dropped (VN stands), as on pages
1-10. Each card: row 1 Opus's cold reading of the line, kraken's in the note with the flagged word.
"""
import json, random, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from compare_opus import norm  # noqa: E402

W = Path("sources/john-of-st-thomas-vetera-novis/scan/work")
SEED = 20261209


def main():
    which, out = sys.argv[1], Path(sys.argv[2])
    rows = [json.loads(l) for l in open(W / f"adj-out-slip/{'john' if which == 'john' else 'vn-wrong'}.jsonl")]
    if not rows:
        raise SystemExit("no rows: nothing to card")
    if which == "spot":
        rows = random.Random(SEED).sample(rows, min(int(sys.argv[3]) if len(sys.argv) > 3 else 30, len(rows)))
    by_id = {}
    for x in rows:
        by_id.setdefault(x["id"], []).append(x)
    kr = {l["id"]: " ".join(w for w, _ in l["ocr"]) for l in map(json.loads, open(W / "cmp-kraken/lines.jsonl"))
          if l["id"] in by_id}
    out.mkdir(parents=True, exist_ok=True)
    ids = out / "ids.jsonl"
    ids.write_text("".join(json.dumps({"id": i}) + "\n" for i in sorted(by_id)))
    subprocess.run([sys.executable, "-I", "docs/jst/review/line_review.py", "build", "--lines", str(W / "cmp-kraken/lines.jsonl"),
                    "--pdfs", "sources/john-of-st-thomas-vetera-novis/scan", "--out", str(out), "--ids", str(ids)], check=True)
    q = json.loads((out / "queue.json").read_text())
    if which == "john":   # Opus's line equal to VN's letter for letter: VN stands (as pages 1-10, 12-08)
        same = [e["id"] for e in q["entries"] if norm(by_id[e["id"]][0].get("opus") or "") == norm(e["base"])]
        (out / "opus-equals-vn.json").write_text(json.dumps(same))
        q["entries"] = [e for e in q["entries"] if e["id"] not in same]
        print(len(same), "cards dropped: Opus's line equals VN's ->", out / "opus-equals-vn.json")
    for e in q["entries"]:
        xs = by_id[e["id"]]
        e["ocr"] = [[w, None] for w in (xs[0].get("opus") or "").split()]
        e["alt_name"] = "opus"
        e["agree"] = False
        e["note"] = f"kraken: {kr.get(e['id'], '')}   ·   flagged: " + ", ".join(
            f"{x['vn']} (Tesseract {x['ocr']})" for x in xs)
    q["n_diff"], q["n_agree"] = len(q["entries"]), 0
    q["group"] = ("JST · hidden slips · page 16 · readers split" if which == "john" else
                  f"JST · hidden slips · page 17 · spot check: {len(q['entries'])} of the machine's VN-wrong verdicts")
    (out / "queue.json").write_text(json.dumps(q, ensure_ascii=False, indent=0))
    print(len(q["entries"]), "cards ->", out / "queue.json")


if __name__ == "__main__":
    main()
