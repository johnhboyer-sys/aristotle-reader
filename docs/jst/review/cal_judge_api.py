"""Opus 5.5 judges the Calamari-only lines of t1 pdf pp. 6-251 through the Batch API (John 12-13:
"Opus judges the 653"), in place of the Fable subagents that judged pp. 252-882 (cal_judge.py).

Same items, crops, and question as Fable's (brief-12 onward), one line a request. Opus only sorts:
`cal_judge.py sort` makes cards and quick checks from these verdicts exactly as from Fable's.

    JUDGE_DIR=$S/judge-cal-6 uv run --with anthropic python docs/jst/review/cal_judge_api.py test N
        N lines from the pp. 252-882 set (judge-cal) that Fable judged, sent one at a time at full price;
        prints Opus beside Fable and the measured tokens a line.  Spend goes to JUDGE_DIR/api-spend.jsonl.
    ... submit [--dry]   every item of JUDGE_DIR in one batch, refused past CAP (with llm_read's spend)
    ... fetch            wait for the batch, save results, write verdicts/batch-NN.jsonl for cal_judge sort

Outcome (12-13): tested only ($0.22, judge-cal-6/api-test.jsonl). Opus sided with Fable on 15 of 20 and
missed both turned letters in the sample at medium and at high effort (p. 462 L 19 "uitur", p. 853 R 14
"demonstrət"; Fable right on the ink). John chose Fable for the 653; nothing was sent by batch.

Run with `env -u ANTHROPIC_API_KEY` (the stale key in ~/.zshenv shadows John's sign-in).
"""
import base64, json, os, random, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cal_judge as C  # noqa: E402
import llm_read as L   # noqa: E402

MODEL = "claude-opus-5-5"
CAP = 46.0      # dollars, all Opus API work on t1 together (John 12-13: $41 for the reads, about $5 for this)
EFFORT = os.environ.get("JUDGE_EFFORT", "medium")
FULL = (4.0, 20.0)                     # $ per million tokens in / out, one-off requests
OUT = Path(C.OUT)
GROUPS = 100                           # verdict files hold 100 items, as cal_judge expects

SYSTEM = """You judge readings of a printed Latin book (Reiser's 1930 edition of John of St. Thomas) against the scan.

The image shows a few printed lines; the line to judge is the one with the red bar in the left margin. Gutter line numbers (5, 10, ... 35) printed between the columns, and words of the other column at the image's right edge, are not part of the line. Two readings of that line follow, A and B.

Look at the marked line closely, letter by letter where A and B differ, and decide which reading matches the ink:
- "A" or "B": that reading's letters match the ink and the other's do not.
- "both": they differ only in things that do not matter here: æ vs ae, œ vs oe, u vs v, i vs j, accents, capital vs lower case, spaces around punctuation, or which number a superscript note mark carries. But æ vs œ DOES matter, and so does whether a note mark is printed at all.
- "neither": neither matches; give what the ink reads. This includes type set upside down or a turned letter: say so in the reason and describe what is printed.
- "unclear": the ink is truly unclear; say why.
Judge only from the ink. Do not prefer a reading because it is better Latin: the print has misprints, and a misprint in the ink is the right answer.

Always write "ink" exactly as the marked line is printed, with its case, quote marks, and note numbers, even when they do not decide the verdict. "reason" names the letters in dispute and what the ink shows, in one or two sentences."""

SCHEMA = {"type": "object", "additionalProperties": False, "required": ["verdict", "ink", "reason"],
          "properties": {"verdict": {"type": "string", "enum": ["A", "B", "both", "neither", "unclear"]},
                         "ink": {"type": "string"}, "reason": {"type": "string"}}}


def params(it):
    data = base64.standard_b64encode(Path(it["crop"]).read_bytes()).decode()
    return {"model": MODEL, "max_tokens": 8000, "system": SYSTEM,
            "output_config": {"effort": EFFORT, "format": {"type": "json_schema", "schema": SCHEMA}},
            "messages": [{"role": "user", "content": [
                {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": data}},
                {"type": "text", "text": f"A: {it['A']}\nB: {it['B']}"}]}]}


def items(d=OUT):
    return [json.loads(l) for l in open(d / "items.jsonl")]


def tokens_in(u):
    return u["input_tokens"] + (u.get("cache_read_input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0)


def spent():
    """Dollars this judge has spent: one-off tests at full price, fetched batches at batch price;
    and the batches not yet fetched."""
    cost, open_ = 0.0, []
    f = OUT / "api-spend.jsonl"
    if f.exists():
        cost += sum(json.loads(l)["usd"] for l in open(f))
    b = OUT / "api-batch.json"
    if b.exists():
        r = OUT / "api-results.jsonl"
        if not r.exists():
            open_.append(json.loads(b.read_text())["id"])
        else:
            for l in open(r):
                x = json.loads(l)["result"]
                if x["type"] == "succeeded":
                    u = x["message"]["usage"]
                    cost += (tokens_in(u) * L.PRICE["opus"][0] + u["output_tokens"] * L.PRICE["opus"][1]) / 1e6
    return cost, open_


def parse(msg):
    if msg["stop_reason"] != "end_turn":
        return None
    v = json.loads(next(b["text"] for b in msg["content"] if b["type"] == "text"))
    if v.get("verdict") not in ("A", "B", "both", "neither", "unclear") or not all(isinstance(v.get(k), str) for k in ("ink", "reason")):
        return None
    return v


def test(n, only=None):
    import anthropic
    src = Path(C.S) / "judge-cal"
    fable = {}
    for f in sorted((src / "verdicts").glob("batch-*.jsonl")):
        for l in open(f):
            v = json.loads(l)
            fable[v["n"]] = v
    pool = items(src)
    rng = random.Random(1313)
    # half from lines Fable did not give to kraken (the hard ones), half at random
    hard = [it for it in pool if C.sided(it, fable[it["n"]]["verdict"]) != "maj"]
    pick = rng.sample(hard, n // 2) + rng.sample([it for it in pool if it not in hard], n - n // 2)
    if only:                           # rerun named lines of the sample (another effort)
        pick = [it for it in pick if it["id"] in only]; n = len(pick)
    have, open_ = spent()
    have += L.spent()[0]
    if open_ or have + n * 0.04 > CAP:
        sys.exit(f"refusing: ${have:.2f} spent; {n} test lines could pass the ${CAP} cap")
    client = anthropic.Anthropic()
    OUT.mkdir(parents=True, exist_ok=True)
    agree, tin, tout = 0, 0, 0
    for it in pick:
        msg = client.messages.create(**params(it)).to_dict()
        u = msg["usage"]
        usd = (tokens_in(u) * FULL[0] + u["output_tokens"] * FULL[1]) / 1e6
        with open(OUT / "api-spend.jsonl", "a") as f:
            f.write(json.dumps({"test": it["id"], "effort": EFFORT, "usd": usd, "usage": u}) + "\n")
        tin += tokens_in(u); tout += u["output_tokens"]
        v, fv = parse(msg), fable[it["n"]]
        same = v and C.sided(it, v["verdict"]) == C.sided(it, fv["verdict"])
        agree += bool(same)
        with open(OUT / "api-test.jsonl", "a") as f:
            f.write(json.dumps({"id": it["id"], "n": it["n"], "effort": EFFORT, "opus": v, "fable": fv}, ensure_ascii=False) + "\n")
        print(("=" if same else "≠"), it["id"], "| opus", v and C.sided(it, v["verdict"]), "| fable", C.sided(it, fv["verdict"]),
              "|", (v or {}).get("ink", "")[:60], flush=True)
    print(f"{agree}/{n} side with Fable; tokens a line: in {tin / n:.0f}, out {tout / n:.0f}; "
          f"batch cost a line ${(tin / n * L.PRICE['opus'][0] + tout / n * L.PRICE['opus'][1]) / 1e6:.4f}")


def submit(dry):
    import anthropic
    if (OUT / "api-batch.json").exists():
        sys.exit("refusing: a batch was already sent (api-batch.json)")
    todo = items()
    t = [r["usage"] for l in open(OUT / "api-spend.jsonl") if (r := json.loads(l)).get("effort", "medium") == EFFORT] if (OUT / "api-spend.jsonl").exists() else []
    if not t:
        sys.exit("refusing: run `test` first, so the estimate rests on measured tokens")
    tin = sum(map(tokens_in, t)) / len(t)
    tout = sum(u["output_tokens"] for u in t) / len(t)
    est = len(todo) * (tin * L.PRICE["opus"][0] + tout * L.PRICE["opus"][1]) / 1e6 * 1.3
    mine, open_ = spent()
    reads, open_reads = L.spent()
    print(f"{len(todo)} lines; estimate ${est:.2f} (measured tokens +30%); spent: reads ${reads:.2f}, this judge ${mine:.2f}")
    if open_ or open_reads or reads + mine + est > CAP:
        sys.exit(f"refusing: unfetched batches, or ${reads + mine + est:.2f} would pass the ${CAP} cap")
    reqs = [{"custom_id": f"j{it['n']:04d}", "params": params(it)} for it in todo]
    print(len(reqs), "requests,", f"{sum(len(json.dumps(r)) for r in reqs) / 1e6:.0f} MB")
    if dry:
        return
    (OUT / "api-batch.json").write_text(json.dumps({"pending": time.strftime("%Y-%m-%d %H:%M:%S")}))
    b = anthropic.Anthropic(max_retries=0, timeout=3600).messages.batches.create(requests=reqs)
    (OUT / "api-batch.json").write_text(json.dumps({"id": b.id, "created": time.strftime("%Y-%m-%d %H:%M:%S")}))
    print("batch", b.id, b.processing_status)


def fetch():
    import anthropic
    client = anthropic.Anthropic()
    bid = json.loads((OUT / "api-batch.json").read_text())["id"]
    res = OUT / "api-results.jsonl"
    if not res.exists():
        while True:
            st = client.messages.batches.retrieve(bid)
            print(time.strftime("%H:%M:%S"), bid, st.processing_status, st.request_counts.to_dict(), flush=True)
            if st.processing_status == "ended":
                break
            time.sleep(60)
        tmp = res.with_suffix(".part")
        with open(tmp, "w") as f:
            for r in client.messages.batches.results(bid):
                f.write(json.dumps(r.to_dict(), ensure_ascii=False) + "\n")
        tmp.rename(res)
    its = {it["n"]: it for it in items()}
    got, bad = {}, []
    for l in open(res):
        r = json.loads(l)
        n = int(r["custom_id"][1:])
        v = parse(r["result"]["message"]) if r["result"]["type"] == "succeeded" else None
        if v is None:
            bad.append(r["custom_id"]); continue
        got[n] = {"n": n, **v}
    if bad or set(got) != set(its):
        sys.exit(f"{len(bad)} failed or malformed ({bad[:5]}), {len(set(its) - set(got))} missing: resend those before sorting")
    os.makedirs(OUT / "verdicts", exist_ok=True)
    for b in sorted({it["batch"] for it in its.values()}):
        with open(OUT / "verdicts" / f"batch-{b:02d}.jsonl", "w") as f:
            for n in sorted(n for n in got if its[n]["batch"] == b):
                f.write(json.dumps(got[n], ensure_ascii=False) + "\n")
    print(len(got), "verdicts;", f"this judge's spend ${spent()[0]:.2f}")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "test":
        test(int(sys.argv[2]), set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None)
    elif cmd == "submit":
        submit("--dry" in sys.argv)
    elif cmd == "fetch":
        fetch()
    else:
        sys.exit(__doc__)
