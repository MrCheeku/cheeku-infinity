from cheeku_infinity.workspaces.sentinel_audit import scan_directory

def test_scanner_detects_redacts_and_skips_ignored_paths(tmp_path):
    (tmp_path / "app.py").write_text('api_key = "1234567890abcdef"\nAKIA1234567890ABCDEF\n', encoding="utf-8")
    ignored = tmp_path / ".git"; ignored.mkdir()
    (ignored / "hidden.txt").write_text("AKIA1234567890ABCDEF", encoding="utf-8")
    results = scan_directory(tmp_path)
    assert {x.rule for x in results} == {"credential", "aws-key"}
    assert all("1234567890abcdef" not in x.excerpt for x in results)

def test_scanner_requires_directory(tmp_path):
    import pytest
    with pytest.raises(NotADirectoryError): scan_directory(tmp_path / "missing")
