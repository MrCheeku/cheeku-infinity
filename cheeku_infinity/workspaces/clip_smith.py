"""Timestamped media highlight candidates and edit-decision-list export."""
import csv
import io
import json
from dataclasses import asdict, dataclass

@dataclass(frozen=True)
class Clip:
    title: str
    start_seconds: float
    end_seconds: float
    score: float = 0.0
    def validate(self):
        if not self.title.strip() or self.start_seconds < 0 or self.end_seconds <= self.start_seconds:
            raise ValueError("Clip title or time range is invalid.")
        if not 0 <= self.score <= 1: raise ValueError("Score must be between 0 and 1.")
    @property
    def duration_seconds(self): return self.end_seconds - self.start_seconds

@dataclass
class EditDecisionList:
    source: str
    clips: list[Clip]
    def validate(self):
        if not self.source.strip(): raise ValueError("Source media is required.")
        for clip in self.clips: clip.validate()
        self.clips.sort(key=lambda c:c.start_seconds)
    def to_json(self):
        self.validate()
        return json.dumps({"source":self.source,"clips":[{**asdict(c),"duration_seconds":c.duration_seconds} for c in self.clips]},indent=2)
    def to_csv(self):
        self.validate(); stream=io.StringIO(); writer=csv.writer(stream)
        writer.writerow(["title","start_seconds","end_seconds","duration_seconds","score"])
        for c in self.clips: writer.writerow([c.title,c.start_seconds,c.end_seconds,c.duration_seconds,c.score])
        return stream.getvalue()
