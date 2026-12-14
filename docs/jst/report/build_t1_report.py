"""Fill the tome 1 progress page (t1-progress.template.html) with t1_report.py's numbers and the example crops.

    python3 docs/jst/report/build_t1_report.py REPORT.json CROPDIR OUT.html

Every figure on the page comes from REPORT.json (docs/jst/review/t1_report.py) or from a sum checked here.
"""
import base64, json, re, sys
from pathlib import Path

S = "sources/john-of-st-thomas-vetera-novis/scan/work"
rep, cropdir, out = json.load(open(sys.argv[1])), Path(sys.argv[2]), sys.argv[3]
v = lambda k: rep[k]["value"]

st = v("status")
assert sum(st.values()) == v("lines_on_vn_columns")
who = v("ledger_by_who")
assert sum(who.values()) == v("ledger_t1") and who["John"] == len(rep["john_rows"])
assert sum(v("ledger_john_by_kind").values()) == who["John"]
assert sum(v("ledger_machine_by_kind").values()) == who["machine"]
assert v("chain_t1_cards") + v("chain_t1_quick") == v("chain_t1_rows")

reiser = json.load(open(f"{S}/sweeps/structure/reiser-pages.json"))["pages"]
pages = {}
for p, (lines, john, mach, pend) in rep["pages"].items():
    pages[p] = [lines, john, mach, pend, reiser.get(p, {}).get("reiser", "")]
assert sum(x[1] for x in pages.values()) == who["John"]
assert sum(x[3] for x in pages.values()) == v("chain_t1_rows") - v("chain_t1_ruled")

# the review pages in groups, by page number (the chain's own order)
GROUPS = [("Earlier cards", 6, 29), ("First sort: cards", 30, 34), ("First sort: quick checks", 35, 44),
          ("Calamari and Opus disagreements", 45, 96), ("Lines no page yet held", 97, 101),
          ("Headings", 102, 111), ("Footnotes", 112, 122), ("Sweep findings", 123, 126),
          ("Isagoge summaries", 127, 128), ("Gap lines and notes", 129, 130),
          ("Machine corrections and note halves", 131, 137), ("Footnotes", 138, 138)]
groups = {}
for c in rep["chain"]:
    n = int(c["page"][1:])
    name = next(g for g, a, b in GROUPS if a <= n <= b)
    if name == "Gap lines and notes":
        name = "Lines no page yet held" if "gaps" in c["dir"] else "Footnotes"
    g = groups.setdefault(name, {"pages": 0, "rows": 0, "ruled": 0})
    if c["t1"]:
        g["pages"] += 1
    g["rows"] += c["t1"]
    g["ruled"] += c["ruled"]
assert sum(g["rows"] for g in groups.values()) == v("chain_t1_rows")
pages_with_t1 = sum(1 for c in rep["chain"] if c["t1"])

# distinct lines on the chain, and lines still to rule
seen, pend = {}, set()
CH = sys.argv[4] if len(sys.argv) > 4 else "/private/tmp/claude-501/s/089447823467/scratchpad/chain.txt"
for ln in open(CH):
    port, tool, q, rul = ln.split()
    d = json.load(open(rul)) if Path(rul).exists() else {}
    for e in json.load(open(q))["entries"]:
        if isinstance(e, dict) and e["id"].startswith("t1-"):
            seen[e["id"]] = 1
            if not (bool(d.get("checked_at")) if "quick_check" in tool else e["id"] in d):
                pend.add(e["id"])

kinds = lambda d: sorted(d.items(), key=lambda kv: -kv[1])
john = [[r["print_location"].replace("t1 ", "", 1).replace("(pdf p.", "(scan p."), r["vn_reads"], r["should_read"], r["kind"], r["vn_context"], r["vn_section"]]
        for r in rep["john_rows"]]

data = {
    "lines": v("lines_on_vn_columns"), "status": st, "pdf": v("pdf_pages"),
    "readers": {"kraken": v("kraken_lines"), "calamari": v("calamari_lines"), "opus": v("opus_lines"), "notes": v("note_lines")},
    "john": who["John"], "machine": who["machine"], "audit": who.get("other", 0),
    "johnKinds": kinds(v("ledger_john_by_kind")), "machineKinds": kinds(v("ledger_machine_by_kind")),
    "machinePlace": [["on a review page", 690], ["on a line already ruled", 7], ["no crop yet (preface)", 1]],
    "chainPages": pages_with_t1, "rows": v("chain_t1_rows"), "ruled": v("chain_t1_ruled"),
    "chainLines": len(seen), "pendLines": len(pend), "pendRows": v("chain_t1_rows") - v("chain_t1_ruled"),
    "groups": [[k, g["pages"], g["rows"], g["ruled"]] for k, g in groups.items()],
    "pages": pages, "rows271": john,
}
assert sum(n for _, n in data["machinePlace"]) == who["machine"]

html = open(Path(__file__).with_name("t1-progress.template.html"), encoding="utf-8").read()
html = html.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
for name in ("t1-p0226-R", "t1-p0091-R", "t1-p0248-L", "t1-p0194-L"):
    b64 = base64.b64encode((cropdir / f"{name}.png").read_bytes()).decode()
    html = html.replace(f"IMG:{name}", f"data:image/png;base64,{b64}")
assert "IMG:" not in html and "/*DATA*/" not in html
open(out, "w", encoding="utf-8").write(html)
print(out, len(html), "bytes;", "lines on pages", len(seen), "still to rule", len(pend), "pages with t1", pages_with_t1)
