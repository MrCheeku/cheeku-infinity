"""Bounded, persistent engineering task plans."""
import json
import os
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

STATES = frozenset({"todo", "in_progress", "blocked", "done"})
MAX_PLAN_BYTES = 2_000_000
MAX_TASKS = 10_000


@dataclass
class Task:
    id: str
    title: str
    state: str = "todo"


@dataclass
class Plan:
    project: str
    tasks: list[Task]

    def validate(self):
        if not isinstance(self.project, str) or not self.project.strip():
            raise ValueError("Project name is required.")
        if not isinstance(self.tasks, list) or len(self.tasks) > MAX_TASKS:
            raise ValueError(f"Plan must contain no more than {MAX_TASKS} tasks.")
        identifiers = set()
        for task in self.tasks:
            if not isinstance(task, Task):
                raise ValueError("Every plan entry must be a Task.")
            if not isinstance(task.id, str) or not task.id.strip() or task.id in identifiers:
                raise ValueError("Task IDs must be non-empty and unique.")
            if not isinstance(task.title, str) or not task.title.strip():
                raise ValueError("Task titles cannot be empty.")
            if not isinstance(task.state, str) or task.state not in STATES:
                raise ValueError(f"Unsupported task state: {task.state!r}.")
            identifiers.add(task.id)

    def transition(self, task_id, state):
        if not isinstance(state, str) or state not in STATES:
            raise ValueError(f"Unsupported state: {state!r}.")
        for task in self.tasks:
            if task.id == task_id:
                task.state = state
                return
        raise KeyError(task_id)

    def progress(self):
        return {state: sum(task.state == state for task in self.tasks) for state in STATES}

    def save(self, path):
        self.validate()
        target = Path(path).expanduser()
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=target.parent, delete=False) as stream:
                temporary = stream.name
                json.dump({"schema_version": 1, "project": self.project,
                           "tasks": [asdict(task) for task in self.tasks]}, stream, indent=2)
                stream.write("\n")
            os.replace(temporary, target)
        finally:
            if temporary and os.path.exists(temporary):
                os.unlink(temporary)

    @classmethod
    def load(cls, path):
        source = Path(path).expanduser()
        if source.is_symlink() or not source.is_file():
            raise ValueError("Plan path must be a regular file.")
        if source.stat().st_size > MAX_PLAN_BYTES:
            raise ValueError(f"Plan exceeds the {MAX_PLAN_BYTES}-byte limit.")
        try:
            data = json.loads(source.read_text(encoding="utf-8"))
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"Cannot parse plan JSON: {exc}") from exc
        if not isinstance(data, dict) or set(data) != {"schema_version", "project", "tasks"}:
            raise ValueError("Plan must contain exactly schema_version, project, and tasks.")
        if type(data["schema_version"]) is not int or data["schema_version"] != 1:
            raise ValueError("Unsupported plan schema.")
        if not isinstance(data["tasks"], list) or len(data["tasks"]) > MAX_TASKS:
            raise ValueError("Plan task list is invalid or too large.")
        try:
            plan = cls(data["project"], [Task(**item) for item in data["tasks"]])
        except (TypeError, KeyError) as exc:
            raise ValueError("Plan contains an invalid task record.") from exc
        plan.validate()
        return plan


def starter_plan(project, titles):
    if not isinstance(titles, list) or len(titles) > MAX_TASKS:
        raise ValueError(f"Titles must be a list of at most {MAX_TASKS} items.")
    plan = Plan(project, [Task(f"T{i:03d}", title) for i, title in enumerate(titles, 1)])
    plan.validate()
    return plan
