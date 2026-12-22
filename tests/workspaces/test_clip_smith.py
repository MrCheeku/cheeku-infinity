import json
import pytest
from cheeku_infinity.workspaces.clip_smith import Clip, EditDecisionList

def test_edl_exports_sorted_json_and_csv():
    edl = EditDecisionList("video.mp4",[Clip("Second",10,15,.8),Clip("First",1,4,.9)])
    assert json.loads(edl.to_json())["clips"][0]["title"] == "First"
    assert "duration_seconds" in edl.to_csv()

def test_edl_rejects_bad_clip_and_missing_source():
    with pytest.raises(ValueError):
        Clip("Bad",3,2).validate()
    with pytest.raises(ValueError):
        Clip("Bad",0,2,2).validate()
    with pytest.raises(ValueError):
        EditDecisionList("",[]).to_json()
