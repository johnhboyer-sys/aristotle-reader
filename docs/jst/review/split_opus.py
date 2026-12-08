"""Split a ground-truth queue by the Opus cold read: lines where Opus and VN agree exactly
go to a machine-agreed file; the rest go to a queue for John with Opus as the second reader.

Usage: python split_opus.py QDIR READ_DIR OUT_QDIR AGREED.json [JOHN_RULINGS.json]

With John's rulings: a line he ruled differently from where Opus and VN agree goes
back to his queue, since a ruling that took a wrong base as is has happened (12-07).

Run compare_opus.py QDIR READ_DIR first (it writes READ_DIR/differ.jsonl). AGREED.json has
the rulings format, so export_gt.py takes it, but its verdict says it is machine
agreement (VN letter for letter with Tesseract, every character with Opus), not John's.
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from compare_opus import norm  # noqa: E402


def main():
    qdir, rdir, out, agreed = (Path(x) for x in sys.argv[1:5])
    john = json.loads(Path(sys.argv[5]).read_text()) if len(sys.argv) > 5 and Path(sys.argv[5]).exists() else {}
    q = json.loads((qdir / "queue.json").read_text())
    differ = {json.loads(l)["id"]: json.loads(l) for l in open(rdir / "differ.jsonl", encoding="utf-8")}
    read = set()
    for f in rdir.glob("chunk-*.jsonl"):
        read |= {json.loads(l)["id"] for l in open(f, encoding="utf-8") if l.strip()}
    flagged, ok = [], {}
    for e in q["entries"]:
        if e["id"] not in read:
            sys.exit(f"{e['id']}: no Opus read")
        clash = e["id"] in john and norm(john[e["id"]]["detail"]) != norm(e["base"])
        if e["id"] in differ or clash:
            opus = differ[e["id"]]["opus"] if e["id"] in differ else e["base"]
            e = dict(e, ocr=[[w, None] for w in opus.split()], alt_name="opus")
            flagged.append(e)
        else:
            ok[e["id"]] = {"verdict": "machine: opus+vn+tesseract", "detail": e["base"], "as_is": True, "base": e["base"]}
    out.mkdir(parents=True, exist_ok=True)
    if not (out / "crops").exists():
        (out / "crops").symlink_to((qdir / "crops").resolve())
    (out / "queue.json").write_text(json.dumps(dict(q, group=q["group"] + " · Opus and VN differ", entries=flagged), ensure_ascii=False, indent=0))
    agreed.parent.mkdir(parents=True, exist_ok=True)
    agreed.write_text(json.dumps(ok, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(ok)} agreed -> {agreed}; {len(flagged)} for John -> {out / 'queue.json'}")


if __name__ == "__main__":
    main()
