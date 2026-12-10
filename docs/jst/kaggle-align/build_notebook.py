"""Write the Kaggle notebook that runs align_check.py over every body line of the Reiser scans.

Usage: python3 -I docs/jst/kaggle-align/build_notebook.py OUT_DIR
Then:  kaggle kernels push -p OUT_DIR   (needs GPU T4 x2; dataset johnhboyer/jst-align-input
       holds jst-kraken-ft2.safetensors and align-lines.jsonl.gz from align_lines.py)
Output: one jst-align.tar.gz (align/a: t1, align/b: t2 and t3; each <tome>.jsonl, planted.jsonl, log).
"""
import json, sys
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE.parent / "kaggle-tesseract/build_notebook.py"
TESS = {"__file__": str(SRC)}
exec(compile(SRC.read_text().split("cells = [")[0], str(SRC), "exec"), TESS)   # PDF_SHA: same scans as Tesseract

cells = [
    """import subprocess, glob, os, json, hashlib, time
def sh(cmd, ok=(0,)):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    out = p.stdout + p.stderr
    print("\\n".join(out.splitlines()[-20:]))
    assert p.returncode in ok, f"exit {p.returncode}: {cmd[:120]}"
    return out
g = sh("nvidia-smi --query-gpu=name --format=csv,noheader")
assert g.count("T4") >= 2, "Accelerator must be GPU T4 x2"
sh("apt-get -qq update && apt-get -qq install -y poppler-utils > /dev/null")
sh('pip install -q kraken==7.1 "safetensors~=0.7.0" "transformers<5"')
v = sh("python -c \\"import importlib.metadata as m, torch; print(m.version('kraken'), torch.cuda.is_available())\\"")
assert "7.1" in v and "True" in v, v""",
    f"""sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
ZIP = 'https://lyceum.institute/wp-content/uploads/2025/08/Poinsot1631-35-CursusPhilosophicus_Reiser.zip'
sh(f'wget -q -O /tmp/reiser.zip {{ZIP}} && unzip -q -o /tmp/reiser.zip -d /tmp/pdf && rm /tmp/reiser.zip')
pdfs = glob.glob('/tmp/pdf/**/*.pdf', recursive=True)
got = {{os.path.basename(p): sha(p) for p in pdfs}}
assert got == {json.dumps(TESS["PDF_SHA"])}, got
PDF_DIR = os.path.dirname(pdfs[0])
MODEL = glob.glob('/kaggle/input/**/jst-kraken-ft2.safetensors', recursive=True)[0]
LINES = glob.glob('/kaggle/input/**/align-lines.jsonl*', recursive=True)[0]
print(PDF_DIR, MODEL, LINES)""",
    "%%writefile /tmp/align_check.py\n" + (HERE.parent / "review/align_check.py").read_text(),
    # smoke test on the GPU before the long run: t2 p. 200 has John's three VN errors and
    # one broken-type word; planted errors must all be caught
    """r = sh(f'python /tmp/align_check.py {MODEL} --lines {LINES} --pdf-dir "{PDF_DIR}" --out /tmp/smoke '
       f'--tomes t2 --pages 200 --device cuda:0 --quiet --plant 10')
assert 'done: 1 pages, 479 words, 4 below 0.5; planted one-letter errors caught 10/10' in r, r[-2000:]""",
    """os.makedirs('/kaggle/working/align', exist_ok=True)
runs = {'a': ('cuda:0', 't1'), 'b': ('cuda:1', 't2 t3')}
procs = {k: subprocess.Popen(f'python /tmp/align_check.py {MODEL} --lines {LINES} --pdf-dir "{PDF_DIR}" '
                             f'--out /kaggle/working/align/{k} --tomes {t} --device {d} --quiet --plant 5 --plant-every 25 '
                             f'> /kaggle/working/align/{k}.log 2>&1', shell=True) for k, (d, t) in runs.items()}
while any(p.poll() is None for p in procs.values()):
    time.sleep(600)
    for k in runs:
        print(k, open(f'/kaggle/working/align/{k}.log').read().splitlines()[-1:], flush=True)
codes = {k: p.returncode for k, p in procs.items()}
for k in runs:
    print(k, codes[k], [l for l in open(f'/kaggle/working/align/{k}.log').read().splitlines() if 'done:' in l or 'Error' in l][-3:])
assert all(c == 0 for c in codes.values()), codes""",
    "sh('cd /kaggle/working && tar -czf jst-align.tar.gz align && rm -rf align && ls -l')",
]


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    nb = {"cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
                     "source": c} for c in cells],
          "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
          "nbformat": 4, "nbformat_minor": 4}
    (out / "jst-align.ipynb").write_text(json.dumps(nb, indent=1))
    (out / "kernel-metadata.json").write_text(json.dumps({
        "id": "johnhboyer/jst-align", "title": "jst-align", "code_file": "jst-align.ipynb",
        "language": "python", "kernel_type": "notebook", "is_private": True,
        "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4",
        "dataset_sources": ["johnhboyer/jst-align-input"], "competition_sources": [], "kernel_sources": []},
        indent=1))


if __name__ == "__main__":
    main()
