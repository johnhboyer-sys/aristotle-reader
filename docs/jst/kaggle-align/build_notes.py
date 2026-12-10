"""The jst-align notebook, run on the footnote lines, VN's notes placed on them.

Usage: python3 -I docs/jst/kaggle-align/build_notes.py OUT_DIR [--cpu]
Then:  kaggle kernels push -p OUT_DIR   (datasets johnhboyer/jst-align-input, for the model
       and the smoke test's lines, and johnhboyer/jst-notes-input, holding
       notes-align-lines.jsonl, a copy of scan/work/notes-ink/align-lines.jsonl from
       docs/jst/sweeps/notes_lines.py)
Output: jst-notes.tar.gz (notes/<tome>.jsonl with each line's fresh reading, "read",
and VN's words scored against the ink; planted.jsonl; log).
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_notebook as B

cells = list(B.cells)
cells[1] = cells[1].replace(
    "print(PDF_DIR, MODEL, LINES)",
    "BAD = glob.glob('/kaggle/input/**/notes-align-lines.jsonl', recursive=True)[0]\n"
    "assert sum(1 for _ in open(BAD)) == 4288, BAD\nprint(PDF_DIR, MODEL, LINES, BAD)")
cells[4] = """os.makedirs('/kaggle/working/notes', exist_ok=True)
r = sh(f'python /tmp/align_check.py {MODEL} --lines {BAD} --pdf-dir "{PDF_DIR}" --out /kaggle/working/notes '
       f'--device cuda:0 --quiet --plant 5 --plant-every 20 > /kaggle/working/notes/log 2>&1; tail -3 /kaggle/working/notes/log')
assert 'done:' in r, r"""
cells[5] = "sh('cd /kaggle/working && tar -czf jst-notes.tar.gz notes && rm -rf notes && ls -l')"
assert "align-lines.jsonl" in cells[1] and "smoke" in cells[3]
CPU = "--cpu" in sys.argv   # Kaggle's GPU queue held the first push for 50 min (12-09): the same run on CPU
if CPU:
    g = 'g = sh("nvidia-smi --query-gpu=name --format=csv,noheader")\nassert g.count("T4") >= 2, "Accelerator must be GPU T4 x2"\n'
    assert g in cells[0]
    cells[0] = cells[0].replace(g, "").replace("torch.cuda.is_available()", "torch.__version__").replace(
        'assert "7.1" in v and "True" in v, v', 'assert "7.1" in v, v')
    cells[3] = cells[3].replace("--device cuda:0", "--device cpu")
    cells[4] = cells[4].replace("--device cuda:0", "--device cpu")


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    nb = {"cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": c} for c in cells],
          "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
          "nbformat": 4, "nbformat_minor": 4}
    (out / "jst-notes.ipynb").write_text(json.dumps(nb, indent=1))
    (out / "kernel-metadata.json").write_text(json.dumps({
        "id": "johnhboyer/jst-notes", "title": "jst-notes", "code_file": "jst-notes.ipynb",
        "language": "python", "kernel_type": "notebook", "is_private": True,
        "enable_gpu": not CPU, "enable_internet": True, **({} if CPU else {"machine_shape": "NvidiaTeslaT4"}),
        "dataset_sources": ["johnhboyer/jst-align-input", "johnhboyer/jst-notes-input"],
        "competition_sources": [], "kernel_sources": []}, indent=1))


if __name__ == "__main__":
    main()
