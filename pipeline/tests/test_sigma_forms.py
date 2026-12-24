"""No ς inside a word (sigma.py).

A printed line that cuts a word after a sigma ends "ὥς-", and the join made
ὥςπερ; an editor's bracket did the same ("θ[ες]μοθέται"). The last test reads
the Greek every work's build starts from, through the real loader.
"""

from __future__ import annotations

import json
import shutil

import pytest

from aristotle_pipeline import stage1_greek, stage1_relineate
from aristotle_pipeline.config import REPO_ROOT, Manifest
from aristotle_pipeline.preflight import validate
from aristotle_pipeline.sigma import count_words, final_inside, sigma_forms
from aristotle_pipeline.stage3_tokenize import tokenize

WORKS = sorted(p.stem for p in (REPO_ROOT / "manifests").glob("*.yaml") if not p.stem.endswith("-public"))
VALID = REPO_ROOT / "pipeline" / "tests" / "fixtures" / "preflight" / "valid"


@pytest.mark.parametrize("joined, right", [
    ("ὥςπερ", "ὥσπερ"),                      # DA 421b3
    ("ὡςαύτως·", "ὡσαύτως·"),                # its last sigma stays final
    ("(ὥςπερ", "(ὥσπερ"),
    ("εἰς]έλθῃ,", "εἰσ]έλθῃ,"),              # "ς]-" joined, or a bracket mid-line
    ("ἀπο[ς]τασίου", "ἀπο[σ]τασίου"),
    ("[ς]ταθμὸν", "[σ]ταθμὸν"),
    ("<ὥς>περ", "<ὥσ>περ"),
    ("γνώς<εως>", "γνώσ<εως>"),
    ("δικα̣ς̣[τή]ριον", "δικα̣σ̣[τή]ριον"),       # a dotted letter: the dot is no letter
    ("ἀπολαμβάνους[ι", "ἀπολαμβάνουσ[ι"),
    ("δείξα]σ̣ π̣ά̣λ̣ι̣ν̣", "δείξα]ς̣ π̣ά̣λ̣ι̣ν̣"),      # Ath. Pol. 65.1: the other way about
    ("κόσμοσ. τόποσ, λόγοσ", "κόσμος. τόπος, λόγος"),
])
def test_the_sigma_takes_the_form_its_place_asks_for(joined, right):
    assert sigma_forms(joined) == right
    assert len(sigma_forms(joined)) == len(joined)
    assert sigma_forms(right) == right


@pytest.mark.parametrize("text", [
    "ἐκ τοῦ σ καὶ δ καὶ α",                  # Meta. 993a5: the letter's name
    "τὸ σ.", "[σ]", "ὅσ' ἂν", "σ’ ἐγώ", "πόσ᾽",
    "ἵππος—ἄνθρωπος—λίθος",                  # the dash parts words
    "[εἰς] πάντα", "τοῖς πολλοῖς)—ἐν", "ῥίς])—ἐν",
    "δικας[....", "ΣΩΚΡΑΤΗΣ ΣΟΦΟΣ",
])
def test_what_is_right_already_is_left_alone(text):
    assert sigma_forms(text) == text


def test_final_inside_names_the_word_and_counts_what_it_read():
    assert final_inside("καὶ ὥςπερ οἱ θ[ες]μοθέται τῆς—οὐ") == ["ὥςπερ", "θ[ες]μοθέται"]
    assert count_words("καὶ ὥσπερ — [...] τῆς—οὐ") == 4
    assert count_words("[...] — 12") == 0


BEKKER = """<TEI><text><body>
<div type="Bekker-page" n="16a">
<l n="1">λόγος ὥς-</l>
<l n="2">περ καὶ [εἰς]-</l>
<l n="3">ελθεῖν προς-</l>
</div>
<div type="Bekker-page" n="16b">
<l n="1">ήκει</l>
</div>
</body></text></TEI>"""


def test_the_loader_mends_the_join_and_keeps_the_word_on_its_first_line(tmp_path):
    path = tmp_path / "greek.xml"
    path.write_text(BEKKER, encoding="utf-8")
    m = Manifest(path=tmp_path / "T.yaml", data={
        "work": {"id": "T", "greek_edition": "t"},
        "books": [{"n": 1, "start": "16a1", "end": "16b1"}]})
    lines = [line for seg in stage1_greek.parse_spine(path, m)["segments"] for line in seg["lines"]]
    assert [line["text"] for line in lines] == ["λόγος ὥσπερ", "καὶ [εἰσ]ελθεῖν", "προσήκει", ""]


def test_preflight_names_a_final_sigma_inside_a_word(tmp_path):
    case = tmp_path / "case"
    shutil.copytree(VALID, case)
    assert validate(case / "data", case / "manifests") == []
    path = case / "data" / "VAL" / "book-01.json"
    good = path.read_text(encoding="utf-8")

    doc = json.loads(good)
    line = doc["segments"][0]["greek"][0]
    line["text"] = "ἀγαθός ὥςπερ"
    path.write_text(json.dumps(doc), encoding="utf-8")
    assert ("VAL", "book-01.json", "1094a1: ς inside a word: ὥςπερ") in validate(case / "data", case / "manifests")

    # a token the line's own text does not betray
    doc = json.loads(good)
    doc["segments"][0]["greek"][0]["tokens"][0]["t"] = "ὥςπερ"
    path.write_text(json.dumps(doc), encoding="utf-8")
    assert any("ς inside a word" in p[2] for p in validate(case / "data", case / "manifests"))

    # nothing examined is not a pass
    doc = json.loads(good)
    for line in doc["segments"][0]["greek"]:
        line["text"] = "..."
    path.write_text(json.dumps(doc), encoding="utf-8")
    assert any("examined nothing" in p[2] for p in validate(case / "data", case / "manifests"))


@pytest.mark.parametrize("work", WORKS)
def test_no_work_has_a_final_sigma_inside_a_word(work, tmp_path, monkeypatch):
    monkeypatch.setattr(stage1_greek, "BUILD_DIR", tmp_path)
    spine = json.loads(stage1_greek.run(Manifest.for_work(work)).read_text(encoding="utf-8"))
    lines = [(seg["column"], line["n"], line["text"]) for seg in spine["segments"] for line in seg["lines"]]
    assert sum(count_words(text) for *_, text in lines) > 400, "examined next to nothing"
    assert [(c, n, w) for c, n, text in lines for w in final_inside(text)] == []
    assert [w for h in spine["headings"] for w in final_inside(h["text"])] == []
    tokens = [t["t"] for seg in tokenize(spine)[0]["segments"] for line in seg["lines"] for t in line["tokens"]]
    assert [t for t in tokens if final_inside(t)] == []


def test_the_magna_moralia_words_are_mended_before_its_line_map_reads_them():
    path = REPO_ROOT / "corpus" / "greek" / "MM.tsv"
    words = [t["text"] for t in stage1_relineate.tlg_tokens(path)]
    assert "προσφερομένους," in words and [w for w in words if final_inside(w)] == []
