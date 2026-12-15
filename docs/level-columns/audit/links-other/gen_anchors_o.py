"""Write proposed anchors files (format of sources/*/anchors.yaml) from out/<key>.json.  python3 -I gen_anchors_o.py <key>...
Keeps the longest rising run of proposals within each chapter cut (a tick must rise with the line number); the rest are listed as comments."""
import sys, json, bisect; sys.path.insert(0, '.')
from common_o import *
def lis(seq):
    # indices of a longest strictly increasing subsequence
    tails, idx, prev = [], [], [-1]*len(seq)
    for i, v in enumerate(seq):
        k = bisect.bisect_left(tails, v)
        if k == len(tails): tails.append(v); idx.append(i)
        else: tails[k] = v; idx[k] = i
        prev[i] = idx[k-1] if k else -1
    out, i = [], idx[-1] if idx else -1
    while i >= 0: out.append(i); i = prev[i]
    return out[::-1]
for key in sys.argv[1:]:
    t = TARGETS[key]; rows = json.load(open(f"out/{key}.json")); by = {}
    for r in rows: by.setdefault(r["stem"], []).append(r)
    books = {}; lines = [f"# proposed by links-other/gen_anchors_o.py from Opus-only v6 Literal links ({key}); NOT in sources/. One entry per Bekker line whose tick the links place.",
                         "# Placement rule: densest run of English words linked to the line's Greek, tick at the start of its clause. Entries marked 'col-first' are page line-1 ticks (the chunk cut itself is not moved by an anchors file)."]
    kept = dropped = nolink = 0
    for stem, p in cut_files(t):
        c = json.load(open(p)); b = book_no(stem)
        if (t["work"], b) not in books: books[(t["work"], b)] = json.load(open(DIST/t["work"]/f"book-{b:02d}.json"))
        r_ = rebuild(books[(t["work"], b)], c["chapters"], t["slot"])
        chunk_words = [bisect.bisect_left(r_["wstart"], o) for o in r_["chunks"]] + [len(r_["words"])]
        R = by.get(stem, []); good = [r for r in R if "pos" in r]
        keep = set(lis([r["pos"] for r in good]))
        for i, r in enumerate(R):
            if "pos" not in r: lines.append(f"# {r['bekker']}: {r.get('status')} (left to interpolation)"); nolink += 1; continue
        for i, r in enumerate(good):
            if i not in keep: lines.append(f"# {r['bekker']}: proposal at word {r['pos']} breaks line order (dropped): {r['proposed_at']}"); dropped += 1; continue
            pos = r["pos"]; ck = bisect.bisect_right(chunk_words, pos)-1; end = chunk_words[ck+1]
            n = 8
            while True:
                j = min(pos+n, end)
                ph = " ".join(r_["english_raw"][r_["wstart"][pos]:r_["wend"][j-1]].split())
                if r_["english_raw"].count(ph) == 1 or j >= end or n >= 22: break
                n += 2
            tag = "  # col-first" if r["first_line"] else ""
            if r.get("weak") or r.get("partial_line"): tag += "  # weak links" if r.get("weak") else "  # partial line in chapter"
            if tag: lines.append("#" + tag.replace("  #", " ").rstrip() + f" {r['bekker']}")
            lines.append(f'- bekker: "{r["bekker"]}"')
            lines.append('  at: "' + ph.replace("\\", "\\\\").replace('"', '\\"') + '"'); kept += 1
    fn = f"anchors-{key}.yaml"; open(fn, "w").write("\n".join(lines) + "\n")
    print(key, "kept", kept, "dropped for order", dropped, "no proposal", nolink, "->", fn)
