"""The jst-align notebook, run on the bad-box lines with column-width boxes instead.

Usage: python3 -I docs/jst/kaggle-align/build_badbox.py OUT_DIR
Then:  kaggle kernels push -p OUT_DIR   (datasets johnhboyer/jst-align-input, for the model
       and the smoke test's lines, and johnhboyer/jst-badbox-input, holding
       badbox-align-lines.jsonl from docs/jst/review/badbox_lines.py)
Output: jst-badbox.tar.gz (badbox/<tome>.jsonl with each line's fresh reading, "read",
and VN's words scored against the ink; planted.jsonl; log).
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_notebook as B

cells = list(B.cells)
cells[1] = cells[1].replace(
    "print(PDF_DIR, MODEL, LINES)",
    "BAD = glob.glob('/kaggle/input/**/badbox-align-lines.jsonl', recursive=True)[0]\n"
    "assert sum(1 for _ in open(BAD)) == 930, BAD\nprint(PDF_DIR, MODEL, LINES, BAD)")
cells[4] = """os.makedirs('/kaggle/working/badbox', exist_ok=True)
r = sh(f'python /tmp/align_check.py {MODEL} --lines {BAD} --pdf-dir "{PDF_DIR}" --out /kaggle/working/badbox '
       f'--device cuda:0 --quiet --plant 5 --plant-every 10 > /kaggle/working/badbox/log 2>&1; tail -3 /kaggle/working/badbox/log')
assert 'done:' in r, r"""
cells[5] = "sh('cd /kaggle/working && tar -czf jst-badbox.tar.gz badbox && rm -rf badbox && ls -l')"
assert "align-lines.jsonl" in cells[1] and "smoke" in cells[3]


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    nb = {"cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": c} for c in cells],
          "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
          "nbformat": 4, "nbformat_minor": 4}
    (out / "jst-badbox.ipynb").write_text(json.dumps(nb, indent=1))
    (out / "kernel-metadata.json").write_text(json.dumps({
        "id": "johnhboyer/jst-badbox", "title": "jst-badbox", "code_file": "jst-badbox.ipynb",
        "language": "python", "kernel_type": "notebook", "is_private": True,
        "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4",
        "dataset_sources": ["johnhboyer/jst-align-input", "johnhboyer/jst-badbox-input"],
        "competition_sources": [], "kernel_sources": []}, indent=1))


if __name__ == "__main__":
    main()
