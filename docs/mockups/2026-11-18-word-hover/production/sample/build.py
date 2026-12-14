"""Judging pages, 2026-12-04 (John: "Make a judging page"). One review page (template.html, review_from)
per translator v6 has run on but John has not checked: a short chapter each, starting from the reading
that would ship today (Opus alone where Codex has not run; the Opus ∩ Codex production reading for Taylor).
Every unit is dotted where there is one reading. RESERVE names a second chapter per translator that
nobody looks at until a v7 needs a test.

  python3 -I production/sample/build.py      # writes production/sample/<key>/{<key>.json, *.json, index.html}
"""
import json, shutil, sys
from pathlib import Path

HERE = Path(__file__).parent; PROD = HERE.parent; ROOT = PROD.parent
sys.path.insert(0, str(ROOT))
import build as B  # noqa: E402

ROMAN = "0 I II III IV V VI VII VIII IX X".split()
# key: (folder, cut stem, where, num, work, short)
PAGES = {
    "ross":    ("ethics", "EN6-06-ross", f"Book {ROMAN[6]} · Chapter 6", "6", "Nicomachean Ethics", "Ross"),
    "peters":  ("ethics", "EN6-06-peters", f"Book {ROMAN[6]} · Chapter 6", "6", "Nicomachean Ethics", "Peters"),
    "pickard": ("topse", "Top1-17-pickard", f"Book {ROMAN[1]} · Chapter 17", "17", "Topics", "Pickard-Cambridge"),
    "owen":    ("topse", "Top1-17-owen", f"Book {ROMAN[1]} · Chapter 17", "17", "Topics", "Owen"),
    "taylor":  ("organon", "Int-24a-taylor", "Column 24a", "24a", "De Interpretatione", "Taylor"),
    "fyfe":    ("poetics", "Poet-02-fyfe", "Chapter 2", "2", "Poetics", "Fyfe"),
    "butcher": ("poetics", "Poet-02-butcher", "Chapter 2", "2", "Poetics", "Butcher"),
}
RESERVE = {"ross": "EN6-10-ross", "peters": "EN6-10-peters", "pickard": "Top7-04-pickard", "owen": "Top7-04-owen",
           "taylor": "Int-24b-taylor", "fyfe": "Poet-08-fyfe", "butcher": "Poet-08-butcher"}


def joined(folder, stem, model, n):
    units = []
    for k in range(1, n + 1):
        units += json.loads((PROD / folder / "out" / f"{stem}-p{k}-{model}.json").read_text())["units"]
    return {"units": units}


for key, (folder, stem, where, num, work, short) in PAGES.items():
    d = json.loads((PROD / folder / "cuts" / f"{stem}.json").read_text())
    out = HERE / key; out.mkdir(exist_ok=True)
    d.setdefault("ticks", [])                     # organon column cuts carry no ticks
    (out / f"{key}.json").write_text(json.dumps(d, ensure_ascii=False))
    files = {}
    if folder == "organon":
        shutil.copy(PROD / folder / "merged" / f"{stem}.json", out / "production.json"); files["Production"] = "production.json"
        for m, lab in (("opus", "Opus 5.5"), ("codex", "GPT-6.1 Sol")):
            (out / f"{m}.json").write_text(json.dumps(joined(folder, stem, m, len(d["parts"])))); files[lab] = f"{m}.json"
    else:
        (out / "opus.json").write_text(json.dumps(joined(folder, stem, "opus", len(d["parts"])))); files["Opus 5.5"] = "opus.json"
    g = [t for t, _ in d["greek"]]
    a, b = g[0].split(".")[0], g[-1].split(".")[0]
    B.REVIEWS[key] = {"where": where, "num": num, "title": short, "bekker": f"{a}–{b}", "cols": (a, b),
                      "page": f"Judging, {work} {num}, {short}", "dir": str(out.relative_to(ROOT)),
                      "translator": d["translator"], "work": work}
    dr, info = B.review_from(key, files, next(iter(files)))
    B.page(dr, out / "index.html", B.REVIEWS[key]["page"])
    print(key, stem, info)
