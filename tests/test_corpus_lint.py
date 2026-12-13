from rag_corpus_lint import lint_file
from rag_corpus_lint.cli import main


def test_clean_and_bad(tmp_path):
    good = tmp_path / "good.md"
    good.write_text("---\ntitle: Hi\n---\n# Hello\n")
    assert lint_file(good) == []
    bad = tmp_path / "bad.md"
    bad.write_text("---\ntitle: [unclosed\n---\nBody\n")
    assert {i.kind for i in lint_file(bad)} == {"bad_yaml"}


def test_empty_oversized_binary(tmp_path):
    empty = tmp_path / "empty.txt"
    empty.write_text("")
    assert {i.kind for i in lint_file(empty)} == {"empty"}
    big = tmp_path / "big.txt"
    big.write_text("x" * 100)
    assert {i.kind for i in lint_file(big, max_bytes=10)} == {"oversized"}
    binary = tmp_path / "bin.txt"
    binary.write_bytes(b"a\x00b")
    assert "binary" in {i.kind for i in lint_file(binary)}


def test_cli(tmp_path, capsys):
    (tmp_path / "a.md").write_text("# ok\n")
    assert main([str(tmp_path), "--format", "json", "--fail-on-issues"]) == 0
    assert '"ok": true' in capsys.readouterr().out
