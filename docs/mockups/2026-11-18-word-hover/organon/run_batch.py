"""Send the alignments not yet in out/ to the Message Batches API (50% price).

Same prompt files as the subagent workers (cuts/prompts/, prompt v4 + the
column-edge note), same JSON schema. Effort is each model's own default
(Opus medium, Sonnet high); --effort overrides it.
Results go through validate.py exactly like a worker's file.

Setup (the cuts are gitignored, so make them first):
  cd organon
  for w in Cat Int; do curl -s https://aristotle-data.johnhboyer.com/$w/book-01.json -o ../cuts-src/$w-book-01.json; done
  for w in APr APo; do for b in 01 02; do curl -s https://aristotle-data.johnhboyer.com/$w/book-$b.json -o ../cuts-src/$w-book-$b.json; done; done
  python3 -I prep.py ../cuts-src && python3 -I gen_prompts.py     # prep.py stops if a saved cut moved

Then, with ANTHROPIC_API_KEY set:
  uv run --with anthropic python run_batch.py plan                  # what would be sent, and a cost estimate
  uv run --with anthropic python run_batch.py submit [--models opus,sonnet] [--works APr,APo]
  uv run --with anthropic python run_batch.py status
  uv run --with anthropic python run_batch.py fetch                 # writes pending/, validates into out/

batches.json (tracked) keeps the batch ids; batch-log.json keeps per-request
usage and every failure, so a failed request can be resubmitted with `submit`.
"""
import argparse, json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "test-i3"))
from prompt_v2 import SCHEMA  # noqa: E402

MODELS = {"opus": "claude-opus-5-5", "sonnet": "claude-sonnet-5-5"}
PRICE = {"opus": (4.0, 20.0), "sonnet": (2.0, 10.0)}   # $/MTok in, out; Batch is half
# Each model's own default. On 2026-11-30 Sonnet ran at "medium", a step below
# its default, and came out weaker (HANDOFF-WORDHOVER.md); don't lower it again.
EFFORT = {"opus": "medium", "sonnet": "high"}
BATCHES = HERE / "batches.json"
LOG = HERE / "batch-log.json"


def todo(models, works):
    idx = json.loads((HERE / "cuts" / "index.json").read_text())
    sent = {cid for b in load(BATCHES, []) if not b.get("fetched") for cid in b["ids"]}
    out = []
    for c in idx["chunks"]:
        if c["work"] not in works:
            continue
        for t in c["words"]:
            for m in models:
                cid = f"{c['id']}--{t}--{m}"
                if (HERE / "out" / f"{c['id']}-{t}-{m}.json").exists() or cid in sent:
                    continue
                out.append((cid, c, t, m))
    return out


def load(p, default):
    return json.loads(p.read_text()) if p.exists() else default


def prompt_text(chunk, t):
    return (HERE / "cuts" / "prompts" / f"{chunk['id']}-{t}.txt").read_text()


def plan(args):
    items = todo(args.models, args.works)
    cost = 0.0
    by = {}
    for cid, c, t, m in items:
        tin = len(prompt_text(c, t)) / 2.6          # Greek-heavy prompts run ~2.6 chars a token
        tout = c["greek_tokens"] * 45               # JSON + thinking, from the Organon runs
        pin, pout = PRICE[m]
        cost += (tin * pin + tout * pout) / 1e6 / 2
        by[m] = by.get(m, 0) + 1
    print(f"{len(items)} requests {by}; rough Batch cost ${cost:.0f} (estimate only; fetch reports the real usage)")
    return items


def submit(args):
    import anthropic
    from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
    from anthropic.types.messages.batch_create_params import Request
    items = plan(args)
    if args.limit:
        items = items[: args.limit]
    if not items:
        return
    client = anthropic.Anthropic()
    reqs = [Request(custom_id=cid, params=MessageCreateParamsNonStreaming(
        model=MODELS[m], max_tokens=32000,
        output_config={"effort": args.effort or EFFORT[m], "format": {"type": "json_schema", "schema": SCHEMA}},
        messages=[{"role": "user", "content": prompt_text(c, t)}])) for cid, c, t, m in items]
    b = client.messages.batches.create(requests=reqs)
    rec = load(BATCHES, [])
    rec.append({"id": b.id, "ids": [r["custom_id"] for r in reqs], "effort": args.effort or EFFORT, "fetched": False})
    BATCHES.write_text(json.dumps(rec, indent=1))
    print("submitted", b.id, len(reqs), "requests;", b.processing_status)


def status(args):
    import anthropic
    client = anthropic.Anthropic()
    for rec in load(BATCHES, []):
        b = client.messages.batches.retrieve(rec["id"])
        print(rec["id"], b.processing_status, b.request_counts, "fetched" if rec["fetched"] else "")


def fetch(args):
    import anthropic
    client = anthropic.Anthropic()
    recs = load(BATCHES, [])
    log = load(LOG, {"usage": {}, "failed": {}})
    for rec in recs:
        if rec["fetched"]:
            continue
        b = client.messages.batches.retrieve(rec["id"])
        if b.processing_status != "ended":
            print(rec["id"], b.processing_status, b.request_counts)
            continue
        ok = bad = 0
        for r in client.messages.batches.results(rec["id"]):
            chunk, t, m = r.custom_id.split("--")
            name = f"{chunk}-{t}-{m}.json"
            if (HERE / "out" / name).exists():
                continue                                  # a worker already did it
            res = r.result
            if res.type != "succeeded":
                log["failed"][r.custom_id] = res.type; bad += 1; continue
            msg = res.message
            log["usage"][r.custom_id] = {"in": msg.usage.input_tokens, "out": msg.usage.output_tokens,
                                         "stop": msg.stop_reason}
            text = "".join(c.text for c in msg.content if c.type == "text")
            try:
                units = json.loads(text)["units"]
            except Exception as e:
                log["failed"][r.custom_id] = f"unparsed ({msg.stop_reason}): {e}"; bad += 1; continue
            (HERE / "pending").mkdir(exist_ok=True)
            (HERE / "pending" / name).write_text(json.dumps({"units": units, "via": f"batch {rec['id']}"}))
            v = subprocess.run([sys.executable, "-I", str(HERE / "validate.py"), chunk, t, m],
                               capture_output=True, text=True)
            if v.stdout.startswith("OK"):
                ok += 1; log["failed"].pop(r.custom_id, None)
            else:
                log["failed"][r.custom_id] = v.stdout.strip()[:500]; bad += 1
        rec["fetched"] = True
        print(rec["id"], "ok", ok, "failed", bad)
    BATCHES.write_text(json.dumps(recs, indent=1))
    LOG.write_text(json.dumps(log, indent=1))
    spent = sum((u["in"] * PRICE[k.split("--")[2]][0] + u["out"] * PRICE[k.split("--")[2]][1]) / 1e6 / 2
                for k, u in log["usage"].items())
    print(f"logged usage so far: ${spent:.2f} at Batch prices; {len(log['failed'])} failed (resubmit with `submit`)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["plan", "submit", "status", "fetch"])
    ap.add_argument("--models", default="opus,sonnet", type=lambda s: s.split(","))
    ap.add_argument("--works", default="APr,APo", type=lambda s: s.split(","))
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--effort", default=None, help="override every model's default effort")
    a = ap.parse_args()
    {"plan": plan, "submit": submit, "status": status, "fetch": fetch}[a.cmd](a)
