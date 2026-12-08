"""Split Opus's cold reads of footnote lines (draw_notes.py) into ground truth and the rest.

Usage: python split_notes.py NOTES_DIR READ_DIR AGREED.json

A line is agreed when Opus was sure and its letters and digits equal Tesseract's
(lowercase, accents dropped, æ→ae, j→i, v→u); draw_notes.py already required those
letters to stand in VN's note. The text of record is Opus's: punctuation rests on it alone.
Writes AGREED.json in rulings format, NOTES_DIR/queue.json (all drawn ids, for export_gt.py),
and READ_DIR/differ.jsonl.
"""
import json, re, sys, unicodedata
from pathlib import Path


def key(s):
    s = unicodedata.normalize("NFD", s.lower().replace("æ", "ae").replace("œ", "oe"))
    s = "".join(c for c in s if not unicodedata.combining(c)).replace("j", "i").replace("v", "u")
    return re.sub(r"[^a-z0-9]", "", s)


def main():
    notes, rdir, agreed = (Path(x) for x in sys.argv[1:4])
    lines = [json.loads(l) for l in open(notes / "notes.jsonl", encoding="utf-8")]
    opus = {}
    for f in rdir.glob("chunk-*.jsonl"):
        for l in open(f, encoding="utf-8"):
            if l.strip():
                r = json.loads(l); opus[r["id"]] = r
    missing = [l["id"] for l in lines if l["id"] not in opus]
    if missing:
        sys.exit(f"{len(missing)} lines not read, e.g. {missing[0]}")
    ok, differ = {}, []
    for l in lines:
        r = opus[l["id"]]
        text = " ".join(unicodedata.normalize("NFC", r["text"]).split())
        if not r.get("unsure") and key(text) == key(l["ocr"]):
            ok[l["id"]] = {"verdict": "machine: opus+tesseract (footnote)", "detail": text, "as_is": True, "base": text}
        else:
            differ.append({"id": l["id"], "opus": text, "ocr": l["ocr"], "unsure": r.get("unsure", [])})
    (notes / "queue.json").write_text(json.dumps({"group": "footnote lines", "entries": [{"id": l["id"]} for l in lines]}, ensure_ascii=False))
    (rdir / "differ.jsonl").write_text("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in differ), encoding="utf-8")
    agreed.write_text(json.dumps(ok, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(lines)} read; {len(ok)} agreed -> {agreed}; {len(differ)} differ -> {rdir / 'differ.jsonl'}")


if __name__ == "__main__":
    main()
