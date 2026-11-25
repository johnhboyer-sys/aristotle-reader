"""Read a snapshot of a review page's store (2026-11-24).

A snapshot is either a folder (<name>/<collection>/<doc id>.json, as ArtifactData `list` with
`out_dir` writes it) or the same thing packed into one file, <name>.json =
{"<collection>": {"<doc id>": doc}, ...}. Snapshots in git are packed (pack below); a fresh
download is a folder until packed.

  python3 -I snapshot.py pack <folder> [...]   # write <folder>.json, then delete the folder
"""
import json, shutil, sys
from pathlib import Path


def coll(base, name):
    """{doc id: doc} for one collection of the snapshot at `base` (folder or packed file)."""
    base = Path(base)
    if base.is_dir():
        return {p.stem: json.loads(p.read_text()) for p in (base / name).glob("*.json")}
    packed = base.with_name(base.name + ".json")
    return json.loads(packed.read_text()).get(name, {}) if packed.exists() else {}


def exists(base):
    base = Path(base)
    return base.is_dir() or base.with_name(base.name + ".json").exists()


def pack(folder):
    folder = Path(folder).resolve()
    data = {}
    for sub in sorted(p for p in folder.iterdir() if p.is_dir()):
        data[sub.name] = {p.stem: json.loads(p.read_text()) for p in sorted(sub.glob("*.json"))}
    for p in sorted(folder.glob("*.json")):          # loose files at the top (e.g. versions.json)
        data[p.stem] = json.loads(p.read_text())
    out = folder.with_name(folder.name + ".json")
    out.write_text(json.dumps(data, ensure_ascii=False, indent=0, sort_keys=True) + "\n")
    for name, docs in data.items():                  # check before deleting
        if (folder / name).is_dir(): assert coll(out.with_suffix(""), name) == docs
    shutil.rmtree(folder)
    return out, {k: len(v) for k, v in data.items() if isinstance(v, dict)}


if __name__ == "__main__" and sys.argv[1:2] == ["pack"]:
    for f in sys.argv[2:]:
        out, n = pack(f); print(out.name, n)
