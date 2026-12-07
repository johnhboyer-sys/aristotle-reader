"""Write the Kaggle notebook and kernel-metadata.json that run ocr_reiser.py over the Reiser scans.

Usage: python build_notebook.py OUT_DIR
Then: kaggle kernels push -p OUT_DIR
"""
import json, sys
from pathlib import Path

HERE = Path(__file__).parent
LAT_SHA = "60054dd32ac03ebd9b4f87d0665bd491a7ffe0d3ee99ceb91aefaf348b65e94f"
PDF_SHA = {
    "Poinsot[1631-32]-1-ArtisLogicae.pdf": "fd04d3f4b05890cab1aeb7fe33bc579c90a6a00833e9262af8a7e9a5e60059ab",
    "Poinsot[1632-34]-2-PhilosophiaeNaturalis_PrimaTertia.pdf": "72c9fcd8d5cf77f1e349fc902967c953c5b4d1f05aeb1d436e29e25ecc478f3f",
    "Poinsot[1634-35]-3-PhilosophiaeNaturalis_Quarta.pdf": "093f73b71b88943aff759d8f10f494537e3d97ea4f3477b300991603eb486a81",
}

cells = [
    "!apt-get -qq update && apt-get -qq install -y tesseract-ocr poppler-utils > /dev/null && tesseract --version | head -1",
    f"""import hashlib, json, os, subprocess, glob
os.makedirs('/tmp/tessdata', exist_ok=True)
subprocess.run(['wget', '-q', '-O', '/tmp/tessdata/lat.traineddata',
                'https://github.com/tesseract-ocr/tessdata_best/raw/main/lat.traineddata'], check=True)
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
assert sha('/tmp/tessdata/lat.traineddata') == {LAT_SHA!r}, 'lat model differs from the probe run'
ZIP = 'https://lyceum.institute/wp-content/uploads/2025/08/Poinsot1631-35-CursusPhilosophicus_Reiser.zip'
subprocess.run(['wget', '-q', '-O', '/tmp/reiser.zip', ZIP], check=True)
subprocess.run(['unzip', '-q', '-o', '/tmp/reiser.zip', '-d', '/tmp/pdf'], check=True)
os.remove('/tmp/reiser.zip')
pdfs = glob.glob('/tmp/pdf/**/*.pdf', recursive=True)
want = {json.dumps(PDF_SHA)}
got = {{os.path.basename(p): sha(p) for p in pdfs}}
assert got == want, got
PDF_DIR = os.path.dirname(pdfs[0])
print(PDF_DIR, len(pdfs), os.cpu_count())""",
    "%%writefile /tmp/ocr_reiser.py\n" + (HERE / "ocr_reiser.py").read_text(),
    "subprocess.run(['python', '/tmp/ocr_reiser.py', PDF_DIR, '/tmp/out', '--tessdata', '/tmp/tessdata'], check=True)",
    """import platform
v = subprocess.run(['tesseract', '--version'], capture_output=True, text=True).stdout.splitlines()[0]
json.dump({'tesseract': v, 'lat_sha256': sha('/tmp/tessdata/lat.traineddata'), 'pdf_sha256': got,
           'psm': 4, 'split': 'least-inked band, 35-65% width'}, open('/tmp/out/MANIFEST.json', 'w'), indent=1)
!cd /tmp && tar -czf /kaggle/working/jst-tesseract.tar.gz out && ls -l /kaggle/working""",
]


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    nb = {"cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
                     "source": c} for c in cells],
          "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
          "nbformat": 4, "nbformat_minor": 4}
    (out / "jst-tesseract.ipynb").write_text(json.dumps(nb, indent=1))
    (out / "kernel-metadata.json").write_text(json.dumps({
        "id": "johnhboyer/jst-tesseract", "title": "jst-tesseract", "code_file": "jst-tesseract.ipynb",
        "language": "python", "kernel_type": "notebook", "is_private": True,
        "enable_gpu": False, "enable_internet": True,
        "dataset_sources": [], "competition_sources": [], "kernel_sources": []},
        indent=1))


if __name__ == "__main__":
    main()
