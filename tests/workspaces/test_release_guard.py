from cheeku_infinity.workspaces.release_guard import validate_release

def test_release_guard_passes_valid_manifest_and_artifact(tmp_path):
    (tmp_path/"app.apk").write_bytes(b"apk")
    manifest = {"app_name":"Demo","version":"1.0.0","platform":"android",
      "privacy_policy_url":"https://example.com/privacy","support_url":"https://example.com/help",
      "changelog":"Initial","artifact":"app.apk"}
    assert validate_release(manifest,tmp_path)["ready"]

def test_release_guard_rejects_invalid_fields_and_traversal(tmp_path):
    report = validate_release({"app_name":"","version":"v1","platform":[],"privacy_policy_url":"http://bad",
      "support_url":"","changelog":"","artifact":"../app.apk"},tmp_path)
    assert report["ready"] is False and report["passed"] == 0
