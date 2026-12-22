from cheeku_infinity.workspaces.sentinel_audit import scan_directory


def test_scanner_detects_redacts_and_skips_ignored_paths(tmp_path):
    (tmp_path / "app.py").write_text(
        'api_key = "1234567890abcdef"\\nAKIA1234567890ABCDEF\\n',
        encoding="utf-8",
    )
    ignored = tmp_path / ".git"
    ignored.mkdir()
    (ignored / "hidden.txt").write_text("AKIA1234567890ABCDEF", encoding="utf-8")

    results = scan_directory(tmp_path)

    assert {finding.rule for finding in results} == {
        "credential-assignment",
        "aws-key",
    }
    assert all("1234567890abcdef" not in finding.excerpt for finding in results)


def test_scanner_detects_database_json_and_aws_secret_assignments(tmp_path):
    (tmp_path / "settings.env").write_text(
        'DB_PASSWORD=db_password_secret_value\\n'
        '"password": "json_password_secret_value"\\n'
        'AWS_SECRET_ACCESS_KEY=aws_secret_access_key_value\\n',
        encoding="utf-8",
    )

    results = scan_directory(tmp_path)

    assert len(results) == 3
    assert {finding.rule for finding in results} == {"credential-assignment"}
    rendered = "\\n".join(finding.excerpt for finding in results)
    for secret in (
        "db_password_secret_value",
        "json_password_secret_value",
        "aws_secret_access_key_value",
    ):
        assert secret not in rendered
    assert rendered.count("[REDACTED]") >= 3


def test_scanner_redacts_every_match_on_a_line(tmp_path):
    secrets = (
        "AKIA1234567890ABCDEF",
        "db_password_secret_value",
        "json_password_secret_value",
        "aws_secret_access_key_value",
    )
    line = (
        f"AWS_KEY={secrets[0]} DB_PASSWORD={secrets[1]} "
        f'"password": "{secrets[2]}" AWS_SECRET_ACCESS_KEY={secrets[3]}'
    )
    (tmp_path / "settings.env").write_text(line, encoding="utf-8")

    results = scan_directory(tmp_path)

    assert len(results) >= 4
    assert all("[REDACTED]" in finding.excerpt for finding in results)
    for secret in secrets:
        assert all(secret not in finding.excerpt for finding in results)


def test_scanner_requires_directory(tmp_path):
    import pytest

    with pytest.raises(NotADirectoryError):
        scan_directory(tmp_path / "missing")
