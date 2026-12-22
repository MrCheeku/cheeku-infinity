import json
from pathlib import Path

from cheeku_infinity.catalog import PROJECTS


def test_python_and_android_catalogues_match_canonical_registry():
    root = Path(__file__).resolve().parents[1]
    canonical = json.loads((root / "catalog.json").read_text(encoding="utf-8"))
    android = json.loads(
        (root / "android" / "app" / "src" / "main" / "assets" / "catalog.json").read_text(
            encoding="utf-8"
        )
    )

    assert canonical["projects"] == PROJECTS
    assert android == canonical
    assert len(PROJECTS) == 16
