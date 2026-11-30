"""Judge prompts (2026-11-25): for each Opus unit whose Literal English differs from Codex's,
show both readings and ask a third pass to settle the Literal words. Step 1 of the merge-rule
test, built for the gold chapters only.

  python3 -I production/judge/build.py     # writes production/judge/<name>.txt and <name>-units.json
"""
import json, sys
from pathlib import Path
J = Path(__file__).resolve().parent; ROOT = J.parent.parent
sys.path.insert(0, str(ROOT / "test-i3")); from prompt_v6 import INSTRUCTIONS

SETS = {"i4": (ROOT / "test-i4/i4.json", [ROOT / "test-i4/out6-i4-claude-opus-5-5.json"], [ROOT / "test-i4/out6-i4-codex.json"], "Nicomachean Ethics I.4"),
        "i5": (ROOT / "test-i5/i5.json", [ROOT / "test-i5/out6-i5-claude-opus-5-5.json"], [ROOT / "test-i5/out6-i5-codex.json"], "Nicomachean Ethics I.5"),
        "cat": (ROOT / "production/review/cat-1-4.json", [ROOT / "production/review/cat-1-4-claude-opus-5-5.json"], [ROOT / "production/review/cat-1-4-codex.json"], "Categories 1-4")}

for name, (cut, of, cf, title) in SETS.items():
    d = json.loads(cut.read_text()); W = d["words"]; form = dict(d["greek"])
    opus = [u for f in of for u in json.loads(f.read_text())["units"]]
    clit = {k: set(u["lit"]) for f in cf for u in json.loads(f.read_text())["units"] for k in u["g"]}
    items = []
    for u in opus:
        o = set(u["lit"]); c = set().union(*(clit.get(k, set()) for k in u["g"]))
        if o != c:
            items.append({"g": u["g"], "a": sorted(o), "b": sorted(c)})
    show = lambda ws: ", ".join(f"{w}:{W[w]}" for w in ws) or "(none)"
    lines = [f"- unit {' '.join(u['g'])} ({' '.join(form[k] for k in u['g'])}): reading A Literal [{show(u['a'])}]; reading B Literal [{show(u['b'])}]" for u in items]
    greek = "\n".join(f"{k}: {v}" for k, v in d["lines"].items())
    words = " ".join(f"{i}:{w}" for i, w in enumerate(W))
    p = (INSTRUCTIONS.split("Return JSON:")[0] +
         f"\nTHIS TASK IS A CHECK, NOT A FULL ALIGNMENT. Two aligners worked through {title} under the rules above and disagree on the "
         "Literal English of the units listed below. For each listed unit, decide which English words are Literal for it under the rules: "
         "words that themselves mean what the Greek means (rules on Literal above). Pick from the union of the two readings; a word in "
         "neither reading may not be added. Readings A and B are unlabelled aligners; neither is known to be better. Judge each unit on "
         "the Greek and English, not by which reading it came from.\n\n"
         f"<greek>\n{greek}\n</greek>\n\n<english_words>\n{words}\n</english_words>\n\n"
         f"<disputed_units count=\"{len(items)}\">\n" + "\n".join(lines) + "\n</disputed_units>\n\n"
         'Return JSON: {"units": [{"g": ["<greek id>", ...], "lit": [<english word numbers>]}]}, one entry per listed unit, in the order listed, '
         "with g exactly as listed.")
    (J / f"{name}.txt").write_text(p)
    (J / f"{name}-units.json").write_text(json.dumps(items, ensure_ascii=False))
    print(name, len(opus), "Opus units,", len(items), "disputed;", len(p), "chars")
