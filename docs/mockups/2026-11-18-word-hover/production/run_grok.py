"""Run v6 prompt files through Grok (CLI default model, effort high), two at a time (2026-11-25).
Step 1 of the merge-rule test: a third model family on the gold chapters.

  python3 -I production/run_grok.py                  # the gold chapters (I.4, I.5, Categories)
  python3 -I production/run_grok.py '<glob>' [jobs]   # production prompts -> production/out/<stem>-grok.json
"""
import glob, sys
import subprocess, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent; ROOT = HERE.parent
COMP = sorted(Path.home().glob(".claude/plugins/cache/*/grok-cc/*/scripts/grok-companion.mjs"))[-1]
JOBS = [(ROOT / "test-i4/codex-prompt6-i4.txt", ROOT / "test-i4/out6-i4-grok.json"),
        (ROOT / "test-i5/codex-prompt6-i5.txt", ROOT / "test-i5/out6-i5-grok.json"),
        (HERE / "prompts/cat-1-4-p1.txt", HERE / "out/cat-1-4-p1-grok.json"),
        (HERE / "prompts/cat-1-4-p2.txt", HERE / "out/cat-1-4-p2-grok.json")]


def brief(p, o):
    return (f"Grok alignment task. You are an aligner, not a programmer. Read the prompt file {p}: it asks you to align Greek tokens "
            f"with English word numbers. Do exactly what it asks and write the JSON it asks for to {o}. Do each alignment yourself, by "
            "reading the Greek and English. Do not write or run code that guesses alignments; you may use a short script only to write or "
            "check the JSON (every listed Greek token id in exactly one unit; every unit has g, lit, loose, sup; English numbers in range). "
            "Do not read or modify any other file. Write only that output file. Do not search the web.")


def run(job):
    p, o = job
    if o.exists(): return
    t = time.time()
    r = subprocess.run(["node", str(COMP), "task", "--effort", "high", "--cwd", str(HERE.parents[3]), brief(p, o)], capture_output=True, text=True)
    (HERE / "codex-logs" / f"grok-{o.stem}.log").write_text(r.stdout + "\n--- stderr ---\n" + r.stderr)
    print(f"[{time.strftime('%H:%M')}] {o.name}: {'written' if o.exists() else 'MISSING'}, rc {r.returncode}, {time.time() - t:.0f}s", flush=True)


if sys.argv[1:2] == ["--no-codex"]:   # parts Codex has not done yet, so they get a second aligner first
    JOBS = [(Path(f), HERE / "out" / f"{Path(f).stem}-grok.json") for f in sorted(glob.glob(str(HERE / "prompts" / "en-*.txt")))
            if not (HERE / "out" / f"{Path(f).stem}-codex.json").exists()]
elif len(sys.argv) > 1:
    JOBS = [(Path(f), HERE / "out" / f"{Path(f).stem}-grok.json") for f in sorted(glob.glob(str(HERE / "prompts" / f"{sys.argv[1]}.txt")))]
if "--reverse" in sys.argv:   # a second driver works from the other end, so two drivers rarely meet
    JOBS = JOBS[::-1]; sys.argv.remove("--reverse")
with ThreadPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 2) as ex:
    list(ex.map(run, JOBS))
