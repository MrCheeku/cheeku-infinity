import hashlib
import pytest
from cheeku_infinity.workspaces.fetch_nest import DownloadQueue

def test_fetch_queue_verifies_digest_and_imports_local_file(tmp_path):
    source = tmp_path/"payload"
    source.write_bytes(b"safe file")
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    queue = DownloadQueue(tmp_path/"queue")
    item = queue.enqueue("https://example.com/payload","payload.bin",digest)
    result = queue.verify_local_file(item["id"],source)
    assert result["status"] == "verified"
    assert (queue.downloads/"payload.bin").read_bytes() == b"safe file"

def test_fetch_queue_rejects_http_traversal_mismatch_and_missing_job(tmp_path):
    queue = DownloadQueue(tmp_path/"queue")
    with pytest.raises(ValueError):
        queue.enqueue("http://example.com/a","a")
    with pytest.raises(ValueError):
        queue.enqueue("https://example.com/a","../a")
    item = queue.enqueue("https://example.com/a","a","0"*64)
    source = tmp_path/"src"
    source.write_text("bad")
    with pytest.raises(ValueError):
        queue.verify_local_file(item["id"],source)
    with pytest.raises(KeyError):
        queue.verify_local_file("missing",source)
