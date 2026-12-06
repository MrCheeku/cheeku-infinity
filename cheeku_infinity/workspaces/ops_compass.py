"""Timezone-aware incident timeline and Markdown postmortem."""
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone

def _time(value):
    try: result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc: raise ValueError("Use ISO 8601 timestamp.") from exc
    if result.tzinfo is None: raise ValueError("Timestamp must include timezone.")
    return result.astimezone(timezone.utc)

@dataclass(frozen=True)
class Event:
    timestamp: str
    description: str
    actor: str = "unknown"

@dataclass
class Incident:
    id: str
    title: str
    severity: str
    started_at: str
    status: str = "open"
    events: list[Event] = field(default_factory=list)
    def __post_init__(self):
        if not self.id.strip() or not self.title.strip(): raise ValueError("Incident ID and title required.")
        if self.severity not in {"SEV1","SEV2","SEV3","SEV4"}: raise ValueError("Invalid severity.")
        if self.status not in {"open","mitigated","resolved"}: raise ValueError("Invalid status.")
        _time(self.started_at)
    def add_event(self, description, timestamp, actor="unknown"):
        if not description.strip() or _time(timestamp) < _time(self.started_at):
            raise ValueError("Event must have description and cannot predate incident.")
        self.events.append(Event(timestamp, description.strip(), actor.strip() or "unknown"))
        self.events.sort(key=lambda e: _time(e.timestamp))
    def to_dict(self):
        return {"id": self.id, "title": self.title, "severity": self.severity, "started_at": self.started_at,
                "status": self.status, "events": [asdict(e) for e in self.events]}
    def report_markdown(self):
        rows = [f"# {self.title}", "", f"- Incident: {self.id}", f"- Severity: {self.severity}",
                f"- Status: {self.status}", f"- Started: {self.started_at}", "", "## Timeline", ""]
        rows += [f"- {e.timestamp} — {e.description} ({e.actor})" for e in self.events]
        if not self.events: rows.append("No timeline events recorded.")
        return "\n".join(rows) + "\n"
