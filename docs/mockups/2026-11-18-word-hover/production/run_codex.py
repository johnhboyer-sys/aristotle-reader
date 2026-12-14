"""Run prompt files through Codex (GPT-6.1 Sol, effort medium, as for Book I), a few at a time
(2026-11-25). Same brief as production/codex-briefs.txt; output production/out/<stem>-codex.json.

  python3 -I production/run_codex.py '<glob>' [--per 8] [--jobs 4] [--dir production/organon]

--dir points it at another folder with the same prompts/ out/ codex-logs/ layout (the Organon rerun).

Skips prompts whose output exists, so a rerun picks up only what is missing. Logs go to
production/codex-logs/.
"""
import glob, json, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
_d = next((sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == "--dir"), None)
if _d: HERE = Path(_d).resolve()
COMP = sorted(Path.home().glob(".claude/plugins/cache/openai-codex/codex/*/scripts/codex-companion.mjs"))[-1]
arg = lambda k, d: int(next((sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == k), d))
PER, JOBS = arg("--per", 8), arg("--jobs", 4)
stems = sorted(Path(p).stem for p in glob.glob(str(HERE / "prompts" / f"{sys.argv[1]}.txt")))
stems = [s for s in stems if not (HERE / "out" / f"{s}-codex.json").exists()]
chunks = [stems[i:i + PER] for i in range(0, len(stems), PER)]
HEAD = ("You are an aligner, not a programmer. Do these alignment tasks one after another. Each prompt file asks you to align "
        "Greek tokens with English word numbers; do exactly what it asks and write the JSON it asks for.\n")
TAIL = ("\nRules: do each alignment yourself, by reading the Greek and English. Do not write or run code that guesses alignments; "
        "you may use a short script only to write or check the JSON (every listed Greek token id in exactly one unit; every unit has "
        "g, lit, loose, sup; English numbers in range). Do not read or modify any other file. Write only the listed output files.")


def brief(chunk):
    return HEAD + "".join(f"- read {HERE}/prompts/{s}.txt and write its JSON to {HERE}/out/{s}-codex.json\n" for s in chunk) + TAIL


def run(i_chunk):
    i, chunk = i_chunk
    log = HERE / "codex-logs" / f"{chunk[0]}--{chunk[-1]}.log"
    t = time.time()
    r = subprocess.run(["node", str(COMP), "task", "--write", "--fresh", "--model", "gpt-6.1-sol", "--effort", "medium", brief(chunk)],
                       capture_output=True, text=True, cwd=Path(__file__).resolve().parents[4])
    log.write_text(r.stdout + "\n--- stderr ---\n" + r.stderr)
    done = sum((HERE / "out" / f"{s}-codex.json").exists() for s in chunk)
    print(f"[{time.strftime('%H:%M')}] chunk {i + 1}/{len(chunks)} {chunk[0]}..{chunk[-1]}: {done}/{len(chunk)} written, rc {r.returncode}, {time.time() - t:.0f}s", flush=True)


print(f"{len(stems)} prompts in {len(chunks)} chunks, {JOBS} at a time", flush=True)
with ThreadPoolExecutor(JOBS) as ex:
    list(ex.map(run, enumerate(chunks)))
