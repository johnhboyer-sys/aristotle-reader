import json, re, html, difflib, yaml_lite
from pathlib import Path
REPO = Path("/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space")
CUTS = Path.home()/"Developer/word-hover-cuts/organon"
MERGED = Path("/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/word-hover-i3/docs/mockups/2026-11-18-word-hover/production/organon/merged")
WRE = re.compile(r"[A-Za-z’'-]+")
def words(t): return [m.group() for m in WRE.finditer(t)]
def source_text(srcdir, book=1):
    raw = (REPO/"sources"/srcdir/f"book-0{book}.html").read_text(encoding="utf-8")
    raw = re.sub(r"<[^>]+>", "", raw)
    return html.unescape(raw)
def index():
    return json.load(open(CUTS/"cut-index.json"))
def cut(cid):
    return json.load(open(CUTS/"cuts"/f"{cid}.json"))
def merged(cid, trans):
    return json.load(open(MERGED/f"{cid}-{trans}.json"))
