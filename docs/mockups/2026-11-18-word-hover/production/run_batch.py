"""Run prompt files through Opus 5.5 by the Message Batches API (2026-11-25, John: "API is fine").

  env -u ANTHROPIC_API_KEY uv run --with anthropic python production/run_batch.py test <prompt stem>
  env -u ANTHROPIC_API_KEY uv run --with anthropic python production/run_batch.py submit <glob> <name>
  env -u ANTHROPIC_API_KEY uv run --with anthropic python production/run_batch.py fetch <name>

Prompts are production/prompts/<stem>.txt (built by prompt.py, v6 INSTRUCTIONS); outputs go to
production/out/<stem>-claude-opus-5-5.json as {"units": [...], "usage": ..., "stop_reason": ...},
the shape merge.py reads. Effort high, v6 SCHEMA as structured output. Batch ids are kept in
production/batches/<name>.json.
"""
import glob, json, sys
from pathlib import Path

import anthropic
from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
from anthropic.types.messages.batch_create_params import Request

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "test-i3"))
from prompt_v6 import SCHEMA

import os
# Overrides for other runs (2026-12-05, the Haiku corpus run for level columns): BATCH_MODEL, BATCH_EFFORT,
# BATCH_MAXTOK, and BATCH_DIR, a folder with its own prompts/, out/ and batches/ (default: this one).
MODEL = os.environ.get("BATCH_MODEL", "claude-opus-5-5"); EFFORT = os.environ.get("BATCH_EFFORT", "high")
MAXTOK = int(os.environ.get("BATCH_MAXTOK", 64000))
RATES = {"claude-opus-5-5": (4, 20), "claude-haiku-5-5": (0.10, 0.50)}   # $ per million tokens, input / output
DIR = Path(os.environ.get("BATCH_DIR", HERE)); PROMPTS = DIR / "prompts"
OUT, BATCHES = DIR / "out", DIR / "batches"


def params(stem):
    return dict(model=MODEL, max_tokens=MAXTOK,
                output_config={"effort": EFFORT, "format": {"type": "json_schema", "schema": SCHEMA}},
                messages=[{"role": "user", "content": (PROMPTS / f"{stem}.txt").read_text()}])


def save(stem, msg):
    out = {"stop_reason": msg.stop_reason, "usage": msg.usage.model_dump()}
    text = "".join(c.text for c in msg.content if c.type == "text")
    try:
        out["units"] = json.loads(text)["units"]
    except Exception as e:
        out["error"] = f"unparsed: {e}"; out["raw"] = text[:2000]
    (OUT / f"{stem}-{MODEL}.json").write_text(json.dumps(out, ensure_ascii=False))
    return out


def test(c, stem):
    with c.messages.stream(**params(stem)) as s:
        msg = s.get_final_message()
    out = save(stem, msg)
    print(stem, out["stop_reason"], len(out.get("units") or []), "units", out["usage"])


def submit(c, pattern, name):
    stems = sorted({Path(p).stem for pat in pattern.split(",") for p in glob.glob(str(PROMPTS / f"{pat}.txt"))})   # several patterns: comma-separated
    stems = [s for s in stems if not (OUT / f"{s}-{MODEL}.json").exists()]
    assert stems, "nothing to submit"
    OUT.mkdir(exist_ok=True)
    b = c.messages.batches.create(requests=[Request(custom_id=s, params=MessageCreateParamsNonStreaming(**params(s))) for s in stems])
    BATCHES.mkdir(exist_ok=True)
    (BATCHES / f"{name}.json").write_text(json.dumps({"id": b.id, "requests": stems, "model": MODEL, "effort": EFFORT}))
    print(b.id, b.processing_status, len(stems), "requests")


def fetch(c, name):
    bid = json.loads((BATCHES / f"{name}.json").read_text())["id"]
    b = c.messages.batches.retrieve(bid)
    print(bid, b.processing_status, b.request_counts)
    if b.processing_status != "ended":
        return
    tin = tout = bad = 0
    for r in c.messages.batches.results(bid):
        if r.result.type != "succeeded":
            bad += 1; print("FAILED", r.custom_id, r.result.type, str(r.result)[:300]); continue
        out = save(r.custom_id, r.result.message)
        tin += out["usage"]["input_tokens"]; tout += out["usage"]["output_tokens"]
        if out["stop_reason"] != "end_turn" or "error" in out:
            bad += 1; print("BAD", r.custom_id, out["stop_reason"], out.get("error"))
    ri, ro = RATES[MODEL]
    print(f"input {tin:,} output {tout:,} tokens; ~${(tin * ri + tout * ro) / 2e6:.2f} at batch rates; {bad} bad")


if __name__ == "__main__":
    c = anthropic.Anthropic()
    {"test": test, "submit": submit, "fetch": fetch}[sys.argv[1]](c, *sys.argv[2:])
