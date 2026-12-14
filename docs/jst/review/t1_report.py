"""Every number in the tome 1 progress report (12-14), from the data files, with its source.

    python3 docs/jst/review/t1_report.py CHAIN.txt OUT.json

CHAIN.txt: the review chain as served, one page a line "PORT TOOL QUEUE RULINGS" in chain order (walked
from :8806 by its next-page links). Writes OUT.json: {key: {"value": ..., "source": "..."}} plus the
tables the page draws (status counts, ledger rows John ruled, the chain's pages).
"""
import collections, csv, glob, json, os, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from t1_gaps import covered  # noqa: E402

S = "sources/john-of-st-thomas-vetera-novis/scan/work"
out = {}


def put(key, value, source):
    out[key] = {"value": value, "source": source}


def jl(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


# 1. lines and their status
st = jl(f"{S}/line-status-t1.jsonl")
stat = {r["id"]: r["status"] for r in st}
put("lines_on_vn_columns", len(st), "line-status-t1.jsonl: printed lines on columns that hold VN text")
put("status", dict(collections.Counter(r["status"] for r in st)), "line-status-t1.jsonl `status`")
put("lines_edited", sum(bool(r.get("edited")) for r in st), "line-status-t1.jsonl `edited`: lines our text has changed")
pages = sorted({int(r["id"][4:8]) for r in st})
put("pdf_pages", [pages[0], pages[-1], len(pages)], "line-status-t1.jsonl ids: first, last, count of pdf pages")
cols = jl(f"{S}/line-status-t1-cols.jsonl")
put("columns_without_vn", len(cols), "line-status-t1-cols.jsonl: printed columns with none of VN's words")

# 2. readers
kr = [r for r in jl(f"{S}/cmp-kraken/lines.jsonl") if r["id"].startswith("t1-")]
put("kraken_lines", len(kr), "cmp-kraken/lines.jsonl, t1 ids")
op = set()
for r in jl(f"{S}/llm-read/t1/read.jsonl"):
    op |= set(r.get("ids") or [r["id"]])
put("opus_lines", len(op), "llm-read/t1/read.jsonl, distinct ids")
cal = {r["id"] for f in ("t1.jsonl", "t1-252.jsonl") for r in jl(f"{S}/read-cal/{f}")}
put("calamari_lines", len(cal), "read-cal/t1.jsonl + t1-252.jsonl, distinct ids")
notes = [r for r in jl(f"{S}/notes-ink/lines.jsonl") if r["tome"] == "t1"]
put("note_lines", len(notes), "notes-ink/lines.jsonl, tome t1")

# 3. the corrections file (ledger build of 12-13)
rows = [r for r in csv.DictReader(open("docs/jst/corrections/vn-corrections.tsv", encoding="utf-8"), delimiter="\t")
        if r["print_location"].startswith("t1 ")]
who = lambda b: "John" if b.startswith("John") else "machine" if b.startswith("machine") else "other"
put("ledger_t1", len(rows), "docs/jst/corrections/vn-corrections.tsv, print_location t1")
put("ledger_by_who", dict(collections.Counter(who(r["basis"]) for r in rows)), "vn-corrections.tsv `basis`")
put("ledger_other_basis", sorted({r["basis"] for r in rows if who(r["basis"]) == "other"}), "vn-corrections.tsv `basis`")
put("ledger_john_by_kind", dict(collections.Counter(r["kind"] for r in rows if who(r["basis"]) == "John")), "vn-corrections.tsv `kind`")
put("ledger_machine_by_kind", dict(collections.Counter(r["kind"] for r in rows if who(r["basis"]) == "machine")), "vn-corrections.tsv `kind`")
out["john_rows"] = [{k: r[k] for k in ("vn_section", "vn_context", "vn_reads", "should_read", "kind", "print_location")}
                    for r in rows if who(r["basis"]) == "John"]

# 4. the review chain
chain = []
for ln in open(sys.argv[1]):
    port, tool, q, rul = ln.split()
    entries = [e for e in json.load(open(q))["entries"] if isinstance(e, dict)]
    t1 = [e for e in entries if e["id"].startswith("t1-")]
    ruled = 0
    if os.path.exists(rul):
        d = json.load(open(rul))
        if "quick_check" in tool:
            ruled = len(t1) if d.get("checked_at") else 0
        else:
            ruled = sum(e["id"] in d for e in t1)
    chain.append({"port": int(port), "page": re.search(r"john-q/(p\d+)", q).group(1), "dir": q.split("/")[-2],
                  "kind": "quick check" if "quick_check" in tool else "card", "t1": len(t1), "ruled": ruled})
out["chain"] = chain
put("chain_pages", len(chain), "the chain as served, walked from :8806")
put("chain_t1_rows", sum(c["t1"] for c in chain), "queue.json entries with t1 ids, chain pages")
put("chain_t1_ruled", sum(c["ruled"] for c in chain), "rulings files: card ids present; quick-check pages with checked_at")
put("chain_t1_cards", sum(c["t1"] for c in chain if c["kind"] == "card"), "card pages")
put("chain_t1_quick", sum(c["t1"] for c in chain if c["kind"] == "quick check"), "quick-check pages")

# 5. what is left outside the pages
left = jl(f"{S}/judge-cal/t1-gaps-2/left.jsonl")
put("left_off", dict(collections.Counter(r["why"] for r in left)), "judge-cal/t1-gaps-2/left.jsonl (after the Isagoge pages)")
put("left_index_pages", sorted({int(r["id"][4:8]) for r in left if r["why"].startswith("VN has no text")}), "same")
held = [r for r in csv.DictReader(open("docs/jst/corrections/held-review.tsv", encoding="utf-8"), delimiter="\t")
        if r["print_location"].startswith("t1 ")]
put("held_rows", len(held), "docs/jst/corrections/held-review.tsv, t1")
gate = [r for r in csv.DictReader(open("docs/jst/corrections/row-gate.tsv", encoding="utf-8"), delimiter="\t")
        if r["print_location"].startswith("t1 ")]
put("row_gate", dict(collections.Counter(r["why"].split(":")[0] for r in gate)), "docs/jst/corrections/row-gate.tsv, t1")
runs = [r for r in jl(f"{S}/column-runs.jsonl") if r["col"].startswith("t1-") and not r.get("noise")]
on = covered()
cr = collections.Counter()
for r in runs:
    if r["kind"] == "length":
        cr["whole column"] += 1
        continue
    i = f"{r['col']}-{int(r['line']):02d}"
    cr["on a page" if i in on else "excluded page" if int(i[4:8]) in (93, 265) else
       "now reads the same" if stat.get(i) == "same" else "OPEN"] += 1
put("column_runs", dict(cr), "scan/work/column-runs.jsonl (12-10), tome 1 runs not marked noise, against today's pages and line-status")
lost_cols = sorted({r["col"] for r in runs if r["kind"] == "length"})
put("whole_columns", {c: ("open" if any(x["id"].startswith(c) and x["status"] != "same" and x["id"] not in on for x in st) else "settled")
                      for c in lost_cols}, "line-status-t1.jsonl lines of each column: open = a differing line on no page")
# 6. per pdf page, for the page map: lines, corrections John ruled, machine corrections, rows on pages not ruled
def pdfp(loc):
    m = re.search(r"pdf p\. (\d+)", loc)
    return int(m.group(1)) if m else None
per = collections.defaultdict(lambda: [0, 0, 0, 0])
for r in st:
    per[int(r["id"][4:8])][0] += 1
for r in rows:
    p = pdfp(r["print_location"])
    if p:
        per[p][1 if who(r["basis"]) == "John" else 2] += 1
for c in chain:
    pass
for ln in open(sys.argv[1]):
    port, tool, q, rul = ln.split()
    d = json.load(open(rul)) if os.path.exists(rul) else {}
    for e in json.load(open(q))["entries"]:
        if isinstance(e, dict) and e["id"].startswith("t1-"):
            ruled = bool(d.get("checked_at")) if "quick_check" in tool else e["id"] in d
            if not ruled:
                per[int(e["id"][4:8])][3] += 1
out["pages"] = {str(k): v for k, v in sorted(per.items())}
put("pages_with_pending", sum(1 for v in per.values() if v[3]), "per pdf page: rows on review pages not yet ruled")

json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
for k, v in out.items():
    if isinstance(v, dict) and "value" in v:
        print(k, "=", v["value"])
