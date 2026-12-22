import pytest
from cheeku_infinity.workspaces.atlas_desk import Vault

def test_vault_create_search_and_delete(tmp_path):
    vault = Vault(tmp_path/"notes")
    vault.create("first-note","First","Database content",("Study","db"))
    assert vault.list_ids() == ["first-note"] and vault.search("database") == ["first-note"]
    assert "First" in vault.get("first-note")
    vault.delete("first-note")
    assert vault.list_ids() == []

def test_vault_rejects_bad_ids_duplicate_title_and_empty_search(tmp_path):
    vault = Vault(tmp_path)
    with pytest.raises(ValueError):
        vault.create("../bad","Bad","")
    vault.create("one","One","Content")
    with pytest.raises(FileExistsError):
        vault.create("one","One","Again")
    with pytest.raises(ValueError):
        vault.search("")
