import pytest
from cheeku_infinity.workspaces.websift import extract_html, normalize_link

def test_offline_extractor_cleans_text_and_deduplicates_links():
    html = '<title>Demo</title><p>Hello</p><a href="/guide#top">Guide</a><a href="/guide">Again</a><script>hidden</script>'
    result = extract_html(html, "https://example.com")
    assert result["title"] == "Demo" and "hidden" not in result["text"]
    assert len(result["links"]) == 1 and result["links"][0]["text"] == "Guide"

def test_normalizer_rejects_invalid_base_and_non_http_links():
    with pytest.raises(ValueError):
        normalize_link("file:///tmp/a", "b")
    assert normalize_link("https://example.com", "javascript:alert(1)") is None
