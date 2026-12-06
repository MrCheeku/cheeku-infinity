"""Bounded timezone-aware incident timeline and Markdown postmortem."""
import re
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone

MAX_EVENTS = 5_000
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")


def _time(value):
    if not isinstance(value, str) or len(value) > 64:
        raise ValueError("Timestamp must be an ISO 8601 string.")
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc:
        raise ValueError("Use ISO 8601 timestamp.") from exc
    if result.tzinfo is None:
        raise ValueError("Timestamp must include timezone.")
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
        if not isinstance(self.id, str) or not _ID.fullmatch(self.id):
            raise ValueError("Incident ID must be a short identifier.")
        if not isinstance(self.title, str) or not self.title.strip() or len(self.title) > 200:
            raise ValueError("Incident title must be a non-empty string of at most 200 characters.")
        if self.severity not in {"SEV1", "SEV2", "SEV3", "SEV4"}:
            raise ValueError("Invalid severity.")
        if self.status not in {"open", "mitigated", "resolved"}:
            raise ValueError("Invalid status.")
        _time(self.started_at)
        if not isinstance(self.events, list) or len(self.events) > MAX_EVENTS:
            raise ValueError("Invalid or oversized event list.")

    def add_event(self, description, timestamp, actor="unknown"):
        if not isinstance(description, str) or not description.strip() or len(description) > 2000:
            raise ValueError("Event description must be a non-empty string of at most 2000 characters.")
        if not isinstance(actor, str) or len(actor) > 120:
            raise ValueError("Actor must be a string of at most 120 characters.")
        if len(self.events) >= MAX_EVENTS:
            raise ValueError(f"Incident is limited to {MAX_EVENTS} events.")
        if _time(timestamp) < _time(self.started_at):
            raise ValueError("Event cannot predate the incident.")
        clean_description = " ".join(description.split())
        clean_actor = " ".join(actor.split()) or "unknown"
        self.events.append(Event(timestamp, clean_description, clean_actor))
        self.events.sort(key=lambda event: _time(event.timestamp))

    def to_dict(self):
        return {
            "id": self.id, "title": self.title, "severity": self.severity,
            "started_at": self.started_at, "status": self.status,
            "events": [asdict(event) for event in self.events],
        }

    def report_markdown(self):
        safe_title = " ".join(self.title.split()).replace("#", r"\#")
        rows = [
            f"# {safe_title}", "", f"- Incident: {self.id}", f"- Severity: {self.severity}",
            f"- Status: {self.status}", f"- Started: {self.started_at}", "", "## Timeline", "",
        ]
        rows += [
            f"- {event.timestamp} — {' '.join(event.description.split())} ({' '.join(event.actor.split())})"
            for event in self.events
        ]
        if not self.events:
            rows.append("No timeline events recorded.")
        return "\n".join(rows) + "\n"
