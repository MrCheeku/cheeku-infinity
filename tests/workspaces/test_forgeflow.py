import pytest
from cheeku_infinity.workspaces.forgeflow import Plan, Task, starter_plan

def test_plan_transitions_progress_and_roundtrip(tmp_path):
    plan = starter_plan("demo", ["spec", "test"])
    plan.transition("T002", "done")
    plan.save(tmp_path / "plan.json")
    loaded = Plan.load(tmp_path / "plan.json")
    assert loaded.progress()["done"] == 1
    assert loaded.tasks[1].state == "done"

def test_plan_rejects_invalid_states_duplicate_ids_and_unknown_task():
    with pytest.raises(ValueError):
        Plan("demo", [Task("x","A","bad")]).validate()
    with pytest.raises(ValueError):
        Plan("demo", [Task("x","A"),Task("x","B")]).validate()
    with pytest.raises(KeyError):
        starter_plan("demo", []).transition("absent", "done")
    with pytest.raises(ValueError):
        starter_plan("", [])
