"""Haiku 5.5 word alignment (prompt v5) on every NE Book I chunk, one Batch.

  cd <this dir> && env -u ANTHROPIC_API_KEY uv run --with anthropic python run_haiku.py estimate
  cd <this dir> && env -u ANTHROPIC_API_KEY uv run --with anthropic python run_haiku.py submit   # needs John's yes
  cd <this dir> && env -u ANTHROPIC_API_KEY uv run --with anthropic python run_haiku.py fetch    # writes out/<chunk>.json

One request per chunk (cuts/index.json): model claude-haiku-5-5, effort low,
max_tokens 32000, prompt_v5's prompt and SCHEMA as a json_schema output format.
"""
import json, sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "test-i3"))
from prompt_v5 import SCHEMA, prompt

MODEL = "claude-haiku-5-5"
EFFORT = "low"
MAX_TOKENS = 32000
PRICE_IN, PRICE_OUT = 0.05, 0.25      # $/MTok, Batch rates (already halved)
OUT_PER_TOKEN = 40                    # assumed output tokens per Greek token


def chunks():
    for c in json.loads((HERE / "cuts" / "index.json").read_text()):
        d = json.loads((HERE / "cuts" / f"{c['chunk']}.json").read_text())
        yield c["chunk"], d, prompt(d, f"Nicomachean Ethics I.{d['chapter']}")


def params(text):
    return dict(model=MODEL, max_tokens=MAX_TOKENS,
                output_config={"effort": EFFORT, "format": {"type": "json_schema", "schema": SCHEMA}},
                messages=[{"role": "user", "content": text}])


def estimate(client):
    rows, how = [], None
    for name, d, text in chunks():
        n = None
        if how != "chars/3.5":
            try:
                p = params(text)
                n = client.messages.count_tokens(model=p["model"], messages=p["messages"],
                                                 output_config=p["output_config"]).input_tokens
                how = "messages.count_tokens (with output_config)"
            except Exception as e:
                try:
                    n = client.messages.count_tokens(model=MODEL, messages=params(text)["messages"]).input_tokens
                    how = "messages.count_tokens (prompt only; output_config refused: %s)" % type(e).__name__
                except Exception as e2:
                    print(f"count_tokens failed ({type(e2).__name__}: {e2}); falling back to chars/3.5")
                    how = "chars/3.5"
        if n is None:
            n = round(len(text) / 3.5)
        rows.append((name, len(d["greek"]), n))
    tin = sum(r[2] for r in rows)
    ntok = sum(r[1] for r in rows)
    tout = OUT_PER_TOKEN * ntok
    ceil = MAX_TOKENS * len(rows)
    print(f"{len(rows)} requests, {ntok} Greek tokens; input counted by {how}")
    print(f"input  {tin:>9,} tokens  ${tin * PRICE_IN / 1e6:.3f}")
    print(f"output {tout:>9,} tokens  ${tout * PRICE_OUT / 1e6:.3f}   ({OUT_PER_TOKEN}/Greek token, thinking included)")
    print(f"total  ${(tin * PRICE_IN + tout * PRICE_OUT) / 1e6:.3f}   "
          f"ceiling if every request runs to max_tokens: ${(tin * PRICE_IN + ceil * PRICE_OUT) / 1e6:.3f}")


def submit(client):
    from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
    from anthropic.types.messages.batch_create_params import Request
    reqs = [Request(custom_id=name, params=MessageCreateParamsNonStreaming(**params(text)))
            for name, _, text in chunks()]
    b = client.messages.batches.create(requests=reqs)
    (HERE / "batch.json").write_text(json.dumps({"id": b.id, "requests": [r["custom_id"] for r in reqs],
                                                 "model": MODEL, "effort": EFFORT}))
    print(b.id, b.processing_status, len(reqs), "requests")


def fetch(client):
    bid = json.loads((HERE / "batch.json").read_text())["id"]
    b = client.messages.batches.retrieve(bid)
    print(bid, b.processing_status, b.request_counts)
    if b.processing_status != "ended":
        return
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    tin = tout = 0
    for r in client.messages.batches.results(bid):
        rec = {"type": r.result.type}
        if r.result.type == "succeeded":
            msg = r.result.message
            rec["stop_reason"] = msg.stop_reason
            rec["usage"] = msg.usage.model_dump()
            tin += msg.usage.input_tokens; tout += msg.usage.output_tokens
            text = "".join(c.text for c in msg.content if c.type == "text")
            try:
                rec["units"] = json.loads(text)["units"]
            except Exception as e:
                rec["error"] = f"unparsed: {e}"
        else:
            rec["error"] = str(r.result)
        (out / f"{r.custom_id}.json").write_text(json.dumps(rec, ensure_ascii=False))
        print(r.custom_id, rec.get("stop_reason"), len(rec.get("units") or []), "units",
              (rec.get("usage") or {}).get("output_tokens"), rec.get("error", ""))
    print(f"billed: {tin:,} in, {tout:,} out = ${(tin * PRICE_IN + tout * PRICE_OUT) / 1e6:.3f}")


if __name__ == "__main__":
    import anthropic
    {"estimate": estimate, "submit": submit, "fetch": fetch}[sys.argv[1]](anthropic.Anthropic())
