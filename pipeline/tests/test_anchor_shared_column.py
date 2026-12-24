"""A column that two books share (the Problemata have many) is two chunks. An
anchor of the later book must not settle for its first four words in the earlier
one: "Why is it that" opens most problems."""
from aristotle_pipeline import stage1_archive


def _resolve(tmp_path, monkeypatch, at):
    (tmp_path / "a.yaml").write_text(f'- bekker: "880b15"\n  at: "{at}"\n', encoding="utf-8")
    monkeypatch.setattr(stage1_archive, "SOURCES_DIR", tmp_path)
    chunks = [{"id": "4:880b", "book": 4, "column": "880b", "text": "Why is it that some men sleep? They are full."},
              {"id": "5:880b", "book": 5, "column": "880b", "text": "Why is it that long walks are more tiring?"}]
    return stage1_archive._resolve_anchors("a.yaml", chunks)


def test_the_whole_phrase_wins_over_its_first_words_in_the_book_before(tmp_path, monkeypatch):
    assert _resolve(tmp_path, monkeypatch, "Why is it that long walks are more") == {"5:880b": [(15, 0)]}


def test_a_phrase_cut_short_by_a_column_break_is_still_found_by_its_first_words(tmp_path, monkeypatch):
    assert _resolve(tmp_path, monkeypatch, "They are full. And the next column begins") == {}
    assert _resolve(tmp_path, monkeypatch, "Why is it that long walks and other words") == {"4:880b": [(15, 0)]}
