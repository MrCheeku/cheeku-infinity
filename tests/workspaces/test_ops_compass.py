import pytest
from cheeku_infinity.workspaces.ops_compass import Incident

def test_incident_orders_events_and_exports_report():
    incident = Incident("INC-1","API outage","SEV2","2026-01-01T10:00:00Z")
    incident.add_event("Resolved","2026-01-01T10:20:00Z","ops")
    incident.add_event("Detected","2026-01-01T10:05:00Z")
    assert incident.report_markdown().index("Detected") < incident.report_markdown().index("Resolved")
    assert len(incident.to_dict()["events"]) == 2

def test_incident_rejects_bad_severity_and_naive_or_early_timestamps():
    with pytest.raises(ValueError):
        Incident("INC","Outage","SEV0","2026-01-01T10:00:00Z")
    incident = Incident("INC-2","Outage","SEV1","2026-01-01T10:00:00Z")
    with pytest.raises(ValueError):
        incident.add_event("Early","2025-12-31T23:00:00Z")
    with pytest.raises(ValueError):
        incident.add_event("Naive","2026-01-01T10:10:00")
