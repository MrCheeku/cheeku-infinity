"""Persistent engineering task plans."""
import json
import os
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

STATES = {"todo", "in_progress", "blocked", "done"}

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
        ids = [t.id for t in self.tasks]
        if not self.project.strip() or any(not x for x in ids) or len(ids) != len(set(ids)):
            raise ValueError("Project name and unique task IDs are required.")
        if any(not t.title.strip() or t.state not in STATES for t in self.tasks):
            raise ValueError("Task title or state is invalid.")

    def transition(self, task_id, state):
        if state not in STATES:
            raise ValueError(state)
        for task in self.tasks:
            if task.id == task_id:
                task.state = state
                return
        raise KeyError(task_id)

    def progress(self):
        return {state: sum(t.state == state for t in self.tasks) for state in STATES}

    def save(self, path):
        self.validate()
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        temp = None
        try:
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=target.parent, delete=False) as out:
                temp = out.name
                json.dump({"schema_version": 1, "project": self.project,
                           "tasks": [asdict(t) for t in self.tasks]}, out, indent=2)
            os.replace(temp, target)
        finally:
            if temp and os.path.exists(temp):
                os.unlink(temp)

    @classmethod
    def load(cls, path):
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if data.get("schema_version") != 1:
            raise ValueError("Unsupported plan schema.")
        plan = cls(data["project"], [Task(**x) for x in data["tasks"]])
        plan.validate()
        return plan

def starter_plan(project, titles):
    plan = Plan(project, [Task(f"T{i:03d}", title) for i, title in enumerate(titles, 1)])
    plan.validate()
    return plan
