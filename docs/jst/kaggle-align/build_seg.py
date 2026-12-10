"""The jst-seg notebook: kraken's line finder (blla) over every page of the Reiser scans.

Usage: python3 -I docs/jst/kaggle-align/build_seg.py OUT_DIR
Then:  kaggle kernels push -p OUT_DIR   (GPU T4 x2, internet on; no dataset: the notebook
       fetches the Lyceum zip itself and checks the PDFs' sha256, as jst-align does)
Output: jst-seg.tar.gz, seg/<tome>-<page>.json for every page with an image, each a list of
[x0, y0, x1, y1] line boxes in the pdfimages image's pixels (the coordinates of
cmp-kraken/lines.jsonl), plus seg/<a|b>.log.
Tested on 30 pages first (docs/jst/sweeps/kraken_seg_test.py): it finds the lines
Tesseract missed; it joins the two columns' lines at the same height (cut at the gutter
when comparing).
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_notebook as B

SEG = r'''
import json, re, subprocess, sys, tempfile, time
from pathlib import Path
from PIL import Image
from kraken import blla
pdf_dir, out, device, tomes = sys.argv[1], Path(sys.argv[2]), sys.argv[3], sys.argv[4].split()
pages = sys.argv[5] if len(sys.argv) > 5 else None
out.mkdir(parents=True, exist_ok=True)
n = 0; t0 = time.time()
for tome in tomes:
    pdf = next(p for p in Path(pdf_dir).glob("*.pdf") if re.search(rf"\]-{tome[1]}-", p.name))
    info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
    last = int(re.search(r"Pages:\s+(\d+)", info).group(1))
    for page in (map(int, pages.split(",")) if pages else range(1, last + 1)):
        dest = out / f"{tome}-{page:04d}.json"
        if dest.exists():
            continue
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(["pdfimages", "-f", str(page), "-l", str(page), "-png", str(pdf), f"{td}/i"], check=True)
            pngs = sorted(Path(td).glob("i-*.png"), key=lambda p: p.stat().st_size)
            if not pngs:
                dest.write_text("[]"); continue
            seg = blla.segment(Image.open(pngs[-1]), device=device)
        rows = []
        for l in seg.lines:
            xs = [p[0] for p in l.boundary]; ys = [p[1] for p in l.boundary]
            rows.append([min(xs), min(ys), max(xs), max(ys)])
        dest.write_text(json.dumps(rows))
        n += 1
        if n % 50 == 0:
            print(f"{tome} p{page} pages {n} secs {time.time() - t0:.0f}", flush=True)
print(f"done: {n} pages in {time.time() - t0:.0f} s", flush=True)
'''

cells = [
    B.cells[0],
    B.cells[1].replace("MODEL = glob.glob('/kaggle/input/**/jst-kraken-ft2.safetensors', recursive=True)[0]\n", "")
              .replace("LINES = glob.glob('/kaggle/input/**/align-lines.jsonl*', recursive=True)[0]\n", "")
              .replace("print(PDF_DIR, MODEL, LINES)", "print(PDF_DIR)"),
    "%%writefile /tmp/seg.py\n" + SEG,
    # smoke test: t3 p. 390, whose left column's last line Tesseract missed ("Dico ergo
    # primo: Respectu unius ..."): blla must find a left-column line at y 925-945
    """r = sh(f'python /tmp/seg.py "{PDF_DIR}" /tmp/smoke cuda:0 t3 390')
rows = json.load(open('/tmp/smoke/t3-0390.json'))
assert any(b[0] < 200 and 925 <= b[1] <= 945 for b in rows), rows
print('smoke ok', len(rows))""",
    """os.makedirs('/kaggle/working/seg', exist_ok=True)
runs = {'a': ('cuda:0', 't1'), 'b': ('cuda:1', 't2 t3')}
procs = {k: subprocess.Popen(f'python /tmp/seg.py "{PDF_DIR}" /kaggle/working/seg {d} "{t}" > /kaggle/working/seg/{k}.log 2>&1',
                             shell=True) for k, (d, t) in runs.items()}
while any(p.poll() is None for p in procs.values()):
    time.sleep(300)
    for k in runs:
        print(k, open(f'/kaggle/working/seg/{k}.log').read().splitlines()[-1:], flush=True)
codes = {k: p.returncode for k, p in procs.items()}
for k in runs:
    print(k, codes[k], [l for l in open(f'/kaggle/working/seg/{k}.log').read().splitlines() if 'done:' in l or 'Error' in l][-3:])
assert all(c == 0 for c in codes.values()), codes
n = len(glob.glob('/kaggle/working/seg/*.json'))
assert n == 882 + 914 + 637, n""",
    "sh('cd /kaggle/working && tar -czf jst-seg.tar.gz seg && rm -rf seg && ls -l')",
]
assert "sha256" in cells[1] and "PDF_DIR" in cells[1] and "MODEL" not in cells[1]


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    nb = {"cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": c} for c in cells],
          "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
          "nbformat": 4, "nbformat_minor": 4}
    (out / "jst-seg.ipynb").write_text(json.dumps(nb, indent=1))
    (out / "kernel-metadata.json").write_text(json.dumps({
        "id": "johnhboyer/jst-seg", "title": "jst-seg", "code_file": "jst-seg.ipynb",
        "language": "python", "kernel_type": "notebook", "is_private": True,
        "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4",
        "dataset_sources": [], "competition_sources": [], "kernel_sources": []}, indent=1))


if __name__ == "__main__":
    main()
