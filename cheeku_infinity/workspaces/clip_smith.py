"""Bounded timestamped media highlight candidates and EDL exports."""
import csv
import io
import json
import math
from dataclasses import asdict, dataclass

MAX_CLIPS = 10_000
MAX_TITLE = 200


@dataclass(frozen=True)
class Clip:
    title: str
    start_seconds: float
    end_seconds: float
    score: float = 0.0

    def validate(self):
        if not isinstance(self.title, str) or not self.title.strip() or len(self.title) > MAX_TITLE:
            raise ValueError("Clip title must be a non-empty string of at most 200 characters.")
        values = (self.start_seconds, self.end_seconds, self.score)
        if any(not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value)
               for value in values):
            raise ValueError("Clip times and score must be finite numbers.")
        if self.start_seconds < 0 or self.end_seconds <= self.start_seconds:
            raise ValueError("Clip time range is invalid.")
        if not 0 <= self.score <= 1:
            raise ValueError("Score must be between 0 and 1.")

    @property
    def duration_seconds(self):
        return self.end_seconds - self.start_seconds


@dataclass
class EditDecisionList:
    source: str
    clips: list[Clip]

    def validate(self):
        if not isinstance(self.source, str) or not self.source.strip() or len(self.source) > 4096:
            raise ValueError("Source media reference is required and must be at most 4096 characters.")
        if not isinstance(self.clips, list) or len(self.clips) > MAX_CLIPS:
            raise ValueError(f"Clip list must contain at most {MAX_CLIPS} entries.")
        for clip in self.clips:
            if not isinstance(clip, Clip):
                raise ValueError("Every edit entry must be a Clip.")
            clip.validate()
        self.clips.sort(key=lambda clip: clip.start_seconds)

    def to_json(self):
        self.validate()
        return json.dumps({
            "source": self.source,
            "clips": [{**asdict(clip), "duration_seconds": clip.duration_seconds} for clip in self.clips],
        }, indent=2, allow_nan=False)

    def to_csv(self):
        self.validate()
        stream = io.StringIO()
        writer = csv.writer(stream)
        writer.writerow(["title", "start_seconds", "end_seconds", "duration_seconds", "score"])
        for clip in self.clips:
            writer.writerow([clip.title, clip.start_seconds, clip.end_seconds,
                             clip.duration_seconds, clip.score])
        return stream.getvalue()
