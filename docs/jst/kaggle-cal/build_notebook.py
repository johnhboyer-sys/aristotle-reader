"""Write the Kaggle notebook that reads Reiser tome 1, pdf pp. 252-882, with the five-fold Calamari ensemble.

Usage: python3 -I docs/jst/kaggle-cal/build_notebook.py OUT_DIR
Then:  kaggle kernels push -p OUT_DIR   (GPU T4; dataset johnhboyer/jst-cal-input holds ckpt/ (5 folds),
       kraken-252/t1.jsonl, smoke/t1.jsonl, smoke-expected.jsonl, read_calamari.py, MANIFEST.json)
Output: one jst-cal.tar.gz holding t1-252.jsonl (rows {"id","text","conf","agree"}) and run.json.
Selftest: python3 -I docs/jst/kaggle-cal/build_notebook.py --selftest

Known limits (Codex review 2026-12-12, docs/jst/audit/code-review-codex-2026-12-12-llmread.md):
- 13: read_calamari.py (not changed here) takes the largest PNG pdfimages extracts by file size
  and crops each lbox without a bounds check.  For t1 pp. 252-882 the audit found one image a
  page and every lbox inside it (WORK/llm-read/t1/audit/a6.txt).
- 12: the MANIFEST pin ties the run to the dataset as uploaded; it cannot tell whether that upload's
  kraken-252 boxes were the right ones.  The audit found them equal to read-ft2's.
"""
import hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE.parent / "kaggle-tesseract/build_notebook.py"
TESS = {"__file__": str(SRC)}
exec(compile(SRC.read_text().split("cells = [")[0], str(SRC), "exec"), TESS)   # PDF_SHA: the same scans as every other JST run
# the dataset as uploaded from WORK/kaggle-cal-input: its MANIFEST.json is pinned here (finding 12)
MANIFEST = HERE.parents[2] / "sources/john-of-st-thomas-vetera-novis/scan/work/kaggle-cal-input/MANIFEST.json"
MANIFEST_SHA = hashlib.sha256(MANIFEST.read_bytes()).hexdigest()

# checks the notebook runs, kept apart so the selftest can run them here
HELPERS = r"""
def pdf_dir(pdfs, want, sha):
    # One copy of each scan, all in one folder, each matching its sha256: that folder is what the
    # reader globs, so the files hashed are the files read (finding 11).
    names = sorted(os.path.basename(p) for p in pdfs)
    assert names == sorted(want), ('want exactly one copy of each scan', names)
    got = {os.path.basename(p): sha(p) for p in pdfs}
    assert got == want, got
    dirs = {os.path.dirname(p) for p in pdfs}
    assert len(dirs) == 1, dirs
    d = dirs.pop()
    assert sorted(glob.glob(os.path.join(d, '*.pdf'))) == sorted(pdfs), 'another pdf sits beside the scans'
    return d
def one_dataset(root, folds=5):
    # The one dataset carrying MANIFEST.json + read_calamari.py, with all five folds (finding 12).
    hits = sorted(q.parent for q in Path(root).rglob('MANIFEST.json') if (q.parent / 'read_calamari.py').exists())
    assert len(hits) == 1, ('want exactly one dataset with MANIFEST.json + read_calamari.py', hits)
    ck = sorted((hits[0] / 'ckpt').glob('*.ckpt.json'))
    assert len(ck) == folds, ('want', folds, 'checkpoints', ck)
    return hits[0]
def fresh(p):
    # read_calamari.py skips pages already in its output: an earlier run's file would pass as new (finding 13).
    assert not Path(p).exists(), f'{p} exists before the read'
def by_id(rows, what):
    # Rows by id, refusing a repeated id (finding 14).
    d = {r['id']: r for r in rows}
    assert len(d) == len(rows), f'{what}: {len(rows) - len(d)} repeated ids'
    return d
"""

cells = [
    """import subprocess, glob, os, json, hashlib, time, shutil
from pathlib import Path
def sh(cmd, ok=(0,)):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    out = p.stdout + p.stderr
    print("\\n".join(out.splitlines()[-25:]))
    assert p.returncode in ok, f"exit {p.returncode}: {cmd[:120]}"
    return out
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
sh("nvidia-smi --query-gpu=name --format=csv,noheader")
sh("apt-get -qq update && apt-get -qq install -y poppler-utils > /dev/null")
sh("pdfimages -v")
VENV = "/kaggle/working/cal311"
PY = VENV + "/bin/python"
sh("pip install -q uv")
sh(f"uv venv --python 3.11 {VENV}")
sh(f'uv pip install -q --python {PY} "calamari-ocr==2.3.1" "ocrd-fork-tfaip==1.2.7" "tensorflow[and-cuda]==2.15.1" numpy pillow')""" + HELPERS,
    """# a CPU run looks like a GPU run, only many hours later: ask TensorFlow in the venv that will read
r = subprocess.run([PY, "-c", '''
import tensorflow as tf, calamari_ocr
gpus = tf.config.list_physical_devices("GPU")
print("tensorflow", tf.__version__, "| calamari", calamari_ocr.__version__)
print("GPUs", gpus)
assert gpus, "NO GPU VISIBLE TO TENSORFLOW"
'''], capture_output=True, text=True)
print(r.stdout, r.stderr[-1500:])
assert r.returncode == 0, 'INSTALL IS BROKEN: do not read'""",
    f"""ZIP = 'https://lyceum.institute/wp-content/uploads/2025/08/Poinsot1631-35-CursusPhilosophicus_Reiser.zip'
sh(f'wget -q -O /tmp/reiser.zip {{ZIP}} && unzip -q -o /tmp/reiser.zip -d /tmp/pdf && rm /tmp/reiser.zip')
PDF_DIR = pdf_dir(glob.glob('/tmp/pdf/**/*.pdf', recursive=True), {json.dumps(TESS["PDF_SHA"])}, sha)
# the dataset is found by its marker, never by a fixed mount path
DATA = one_dataset('/kaggle/input')
assert sha(DATA / 'MANIFEST.json') == '{MANIFEST_SHA}', 'not the dataset this notebook was built for'
man = json.loads((DATA / 'MANIFEST.json').read_text())
files = sorted(str(q.relative_to(DATA)) for q in DATA.rglob('*') if q.is_file() and q.name not in ('MANIFEST.json', 'dataset-metadata.json'))
assert sorted(man) == files, (sorted(set(man) ^ set(files)))
bad = [k for k, v in man.items() if sha(DATA / k) != v]
assert not bad, bad
assert all((DATA / k).stat().st_size > 0 for k in man)
print(PDF_DIR, DATA, len(man), 'files match MANIFEST')""",
    # smoke: the old read of pp. 246-251 must come back, text for text
    """OUT = Path('/kaggle/working/out'); SM = Path('/tmp/smoke-out')
def read(boxes_dir, out_dir):
    p = subprocess.Popen([PY, str(DATA / 'read_calamari.py'), str(DATA / 'ckpt'), PDF_DIR, str(boxes_dir), str(out_dir), '--tomes', 't1'],
                         stdout=open('/tmp/read.log', 'a'), stderr=subprocess.STDOUT, cwd='/tmp')
    t = time.time()
    while p.poll() is None:
        time.sleep(300)
        print(round((time.time() - t) / 60), 'min |', open('/tmp/read.log').read().splitlines()[-1:], flush=True)
    log = open('/tmp/read.log').read().splitlines()
    assert p.returncode == 0, (p.returncode, log[-30:])
    return log
def rows(p): return [json.loads(l) for l in open(p, encoding='utf-8')]
fresh(SM)
read(DATA / 'smoke', SM)
new = by_id(rows(SM / 't1.jsonl'), 'smoke output')
old = by_id(rows(DATA / 'smoke-expected.jsonl'), 'smoke-expected')
want = set(by_id(rows(DATA / 'smoke/t1.jsonl'), 'smoke input'))
assert set(new) == set(old) == want, (len(new), len(old), len(want))
same = sum(new[i]['text'] == old[i]['text'] for i in want)
mc = lambda d: sum(r['conf'] for r in d.values()) / len(d)
print(f"SMOKE {len(want)} lines: identical text {same}/{len(want)} = {same/len(want):.4%}; mean conf old {mc(old):.4f} new {mc(new):.4f}")
for i in sorted(want):
    if new[i]['text'] != old[i]['text']:
        print(' ', i, repr(old[i]['text']), '->', repr(new[i]['text']))
        break
assert same / len(want) >= 0.99, 'SMOKE FAILED: fewer than 99% identical. Stop; do not loosen.'""",
    """t0 = time.time()
open('/tmp/read.log', 'w').close()
fresh(OUT)
read(DATA / 'kraken-252', OUT)
want = [json.loads(l)['id'] for l in open(DATA / 'kraken-252/t1.jsonl', encoding='utf-8')]
got = rows(OUT / 't1.jsonl')
assert len(want) == 61920, len(want)
assert sorted(r['id'] for r in got) == sorted(want), (len(got), len(want))
assert len({r['id'] for r in got}) == 61920
m = sum(r['conf'] for r in got) / len(got)
print(f"FULL {len(got)} rows, mean conf {m:.4f}, {(time.time()-t0)/60:.0f} min")
json.dump({'rows': len(got), 'mean_conf': m, 'smoke_identical': same / len(new), 'minutes': (time.time()-t0)/60,
           'manifest': man}, open(OUT / 'run.json', 'w'), indent=1)""",
    "shutil.rmtree(VENV)\nassert not os.path.exists(VENV), VENV\n"
    "sh('cd /kaggle/working && tar -czf jst-cal.tar.gz -C out t1.jsonl run.json && rm -rf out && ls -l /kaggle/working')",
]


def selftest():
    """Codex review 2026-12-12, findings 11, 12, 13, 14, 15; each case written to fail first."""
    import glob, hashlib, os, tempfile
    fails = []

    def ok(name, cond):
        print(("ok   " if cond else "FAIL ") + name)
        if not cond:
            fails.append(name)

    def raises(fn):
        try:
            fn()
        except AssertionError:
            return True
        return False

    def case(name, fn):
        try:
            ok(name, bool(fn()))
        except BaseException as e:
            ok(f"{name} ({type(e).__name__}: {e})", False)

    ns = {"os": os, "glob": glob, "Path": Path, "json": json}
    sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
    case("helpers load", lambda: exec(HELPERS, ns) or True)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "a").mkdir(); (td / "b").mkdir()
        (td / "a/t1.pdf").write_bytes(b"right"); (td / "b/t1.pdf").write_bytes(b"wrong")
        want = {"t1.pdf": sha(td / "a/t1.pdf")}
        case("11 two copies of a scan's name are refused",
             lambda: raises(lambda: ns["pdf_dir"]([str(td / "b/t1.pdf"), str(td / "a/t1.pdf")], want, sha)))
        case("11 one copy: the folder hashed is the folder returned",
             lambda: ns["pdf_dir"]([str(td / "a/t1.pdf")], want, sha) == str(td / "a"))
        for d in ("d1", "d2"):
            (td / d / "ckpt").mkdir(parents=True)
            (td / d / "MANIFEST.json").write_text("{}"); (td / d / "read_calamari.py").write_text("")
        for i in range(5):
            (td / "d1/ckpt" / f"{i}.ckpt.json").write_text("{}")
        case("12 two datasets carrying the marker are refused", lambda: raises(lambda: ns["one_dataset"](td)))
        import shutil
        shutil.rmtree(td / "d2")
        case("12 one dataset with five folds is taken", lambda: ns["one_dataset"](td) == td / "d1")
        (td / "d1/ckpt/4.ckpt.json").unlink()
        case("12 four folds are refused", lambda: raises(lambda: ns["one_dataset"](td)))
        case("13 an output left by an earlier run is refused", lambda: raises(lambda: ns["fresh"](td / "a")))
    case("14 repeated ids are refused", lambda: raises(lambda: ns["by_id"]([{"id": "x"}, {"id": "x"}], "smoke")))
    src = "\n".join(cells)
    smoke = next(c for c in cells if "SMOKE" in c)
    case("14 the smoke gate reads every file through by_id", lambda: smoke.count("by_id(") >= 3)
    case("11 12 13 the notebook calls pdf_dir, one_dataset, fresh",
         lambda: all(f + "(" in src for f in ("pdf_dir", "one_dataset", "fresh")))
    case("12 the notebook pins the dataset's MANIFEST.json", lambda: f"== '{MANIFEST_SHA}'" in src)
    case("15 no pipe hides an exit code", lambda: "| head" not in src)
    case("15 the venv cleanup can fail the cell", lambda: "ignore_errors" not in src)
    case("every cell compiles", lambda: all(compile(c, "cell", "exec") for c in cells))
    print(f"{len(fails)} failed" if fails else "all passed")
    sys.exit(1 if fails else 0)


def main():
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    nb = {"cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
                     "source": c} for c in cells],
          "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
          "nbformat": 4, "nbformat_minor": 4}
    (out / "jst-cal.ipynb").write_text(json.dumps(nb, indent=1))
    (out / "kernel-metadata.json").write_text(json.dumps({
        "id": "johnhboyer/jst-cal", "title": "jst-cal", "code_file": "jst-cal.ipynb",
        "language": "python", "kernel_type": "notebook", "is_private": True,
        "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4",
        "dataset_sources": ["johnhboyer/jst-cal-input"], "competition_sources": [], "kernel_sources": []},
        indent=1))


if __name__ == "__main__":
    main()
