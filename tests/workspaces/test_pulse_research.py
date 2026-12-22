import pytest
from cheeku_infinity.workspaces.pulse_research import EvidenceLedger, validate_evidence

def test_ledger_adds_persists_and_rejects_duplicates(tmp_path):
    ledger = EvidenceLedger(tmp_path/"evidence.json")
    row = ledger.add("Claim","https://example.com/source","2026-01-01","2026-01-02","Source")
    assert row["id"] == "E0001" and ledger.list()[0]["claim"] == "Claim"
    with pytest.raises(ValueError):
        ledger.add("claim","https://example.com/source")

def test_evidence_validation_rejects_missing_claim_bad_url_and_date_order():
    with pytest.raises(ValueError):
        validate_evidence("","https://example.com")
    with pytest.raises(ValueError):
        validate_evidence("Claim","javascript:bad")
    with pytest.raises(ValueError):
        validate_evidence("Claim","https://example.com","2026-02-01","2026-01-01")
