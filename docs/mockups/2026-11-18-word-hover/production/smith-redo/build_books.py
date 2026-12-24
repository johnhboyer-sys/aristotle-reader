"""Build De anima's book files (book-0N.json) from a checkout, without the Morpheus table or the LSJ.

  cd <checkout>/pipeline && uv run python -m aristotle_pipeline stage1 --work DA --public   (then stage2, stage3)
  uv run python <this file> <out dir>            # run from <checkout>/pipeline

Calls stage7_emit.emit_books exactly as stage7_emit.run does. The rest of stage 7 writes the dictionary
and search files, which need two inputs from outside the repository and which the book files do not use.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from aristotle_pipeline.config import BUILD_DIR, Manifest
from aristotle_pipeline.stage7_emit import chapter_ranges, emit_books

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
m = Manifest.for_work("DA", public=True)
assert not (m.data.get("english") or {}).get("third")
load = lambda rel: json.loads((BUILD_DIR / rel).read_text(encoding="utf-8"))
opt = lambda rel: load(rel) if (BUILD_DIR / rel).exists() else {}
spine, eng = load("stage1/greek_spine.json"), load("stage1/english_chunks.json")
print(BUILD_DIR, emit_books(spine, load("stage3/tokens.json"), eng, chapter_ranges(spine, eng.get("chapters", [])), out,
                            opt("stage1/ross_chunks.json"), {}, opt("stage1/overlays.json")))
