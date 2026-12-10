"""The jst-align notebook, run on the full-width preface lines (L and R halves joined).

Usage: python3 -I docs/jst/kaggle-align/build_fullwidth.py OUT_DIR
Then:  kaggle kernels push -p OUT_DIR   (datasets johnhboyer/jst-align-input, for the model
       and the smoke test's lines, and johnhboyer/jst-fullwidth-input, holding
       fullwidth-align-lines.jsonl, a copy of scan/work/fullwidth/align-lines.jsonl from
       docs/jst/sweeps/fullwidth_lines.py)
Output: jst-fullwidth.tar.gz (fullwidth/<tome>.jsonl with each line's fresh reading, "read",
and VN's words scored against the ink; planted.jsonl; log).
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_notebook as B

cells = list(B.cells)
cells[1] = cells[1].replace(
    "print(PDF_DIR, MODEL, LINES)",
    "BAD = glob.glob('/kaggle/input/**/fullwidth-align-lines.jsonl', recursive=True)[0]\n"
    "assert sum(1 for _ in open(BAD)) == 183, BAD\nprint(PDF_DIR, MODEL, LINES, BAD)")
cells[4] = """os.makedirs('/kaggle/working/fullwidth', exist_ok=True)
r = sh(f'python /tmp/align_check.py {MODEL} --lines {BAD} --pdf-dir "{PDF_DIR}" --out /kaggle/working/fullwidth '
       f'--device cuda:0 --quiet --plant 5 --plant-every 1 > /kaggle/working/fullwidth/log 2>&1; tail -3 /kaggle/working/fullwidth/log')
assert 'done:' in r, r"""
cells[5] = "sh('cd /kaggle/working && tar -czf jst-fullwidth.tar.gz fullwidth && rm -rf fullwidth && ls -l')"
assert "align-lines.jsonl" in cells[1] and "smoke" in cells[3]


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    nb = {"cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": c} for c in cells],
          "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
          "nbformat": 4, "nbformat_minor": 4}
    (out / "jst-fullwidth.ipynb").write_text(json.dumps(nb, indent=1))
    (out / "kernel-metadata.json").write_text(json.dumps({
        "id": "johnhboyer/jst-fullwidth", "title": "jst-fullwidth", "code_file": "jst-fullwidth.ipynb",
        "language": "python", "kernel_type": "notebook", "is_private": True,
        "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4",
        "dataset_sources": ["johnhboyer/jst-align-input", "johnhboyer/jst-fullwidth-input"],
        "competition_sources": [], "kernel_sources": []}, indent=1))


if __name__ == "__main__":
    main()
