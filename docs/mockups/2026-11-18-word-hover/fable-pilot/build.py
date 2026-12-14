"""Build the Fable-vs-Opus judging page for NE I.4 and I.5 (Ostwald).

  python3 -I build.py        # writes out/index.html (gitignored)

Needs test-i4/i4.json and test-i5/i5.json (see the pilot item in SITE-PLAN.md).
Units and John's reading come from the scorers (score_i4.py --db=john-snap-3,
score_i5.py --db=john-snap-2), so the page shows exactly what was scored.
"""
import importlib.util, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent; ROOT = HERE.parent
RUNS = [("opus", "Opus 5.5"), ("opus2", "Opus 5.5 r2"), ("fable", "Fable 5.2"), ("fable2", "Fable 5.2 r2")]


def scorer(ch, db):
    sys.argv = ["x", f"--db={db}"]
    spec = importlib.util.spec_from_file_location(f"score_{ch}", ROOT / f"test-{ch}" / f"score_{ch}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def chapter(ch, db, title, note):
    m = scorer(ch, db); out = []
    for u in m.UNITS:
        row = {"g": list(u), "john": [sorted(s) for s in m.G[u]], "runs": {}}
        for key, label in RUNS:
            ml, mo, ms, _ = m.runs[label]
            row["runs"][key] = [sorted(m.U(ml, u)), sorted(m.U(mo, u) - m.U(ml, u) - m.U(ms, u)), sorted(m.U(ms, u) - m.U(ml, u))]
        out.append(row)
    scores = json.loads((ROOT / f"test-{ch}" / f"scores-{ch}-{db}.json").read_text())["rows"]
    keep = {l for _, l in RUNS}
    return {"ch": ch, "title": title, "note": note, "form": dict(m.d["greek"]), "words": m.W, "units": out,
            "scores": [r for r in scores if r["aligner"] in keep]}


data = [chapter("i5", "john-snap-2", "NE I.5", "John corrected Sonnet's reading here, so Opus and Fable start equal."),
        chapter("i4", "john-snap-3", "NE I.4", "John corrected Opus's reading here, so Opus is favoured by construction. Judge Fable on its own terms.")]
html = (HERE / "page.html").read_text().replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("<", "\\u003c"))
(HERE / "out").mkdir(exist_ok=True); (HERE / "out" / "index.html").write_text(html)
print("out/index.html", len(html), "bytes;", ", ".join(f"{c['title']} {len(c['units'])} units" for c in data))
