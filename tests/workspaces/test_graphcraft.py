import pytest
from cheeku_infinity.workspaces.graphcraft import Edge, Node, render_flowchart

def test_graphcraft_renders_edges_and_quoted_labels():
    out = render_flowchart([Node("A",'Say "hello"'),Node("B","End")],[Edge("A","B","next")])
    assert "flowchart TB" in out and "next" in out and "hello" in out

def test_graphcraft_rejects_bad_direction_ids_and_edges():
    with pytest.raises(ValueError):
        render_flowchart([],[],direction="SIDE")
    with pytest.raises(ValueError):
        render_flowchart([Node("bad-id","Bad")],[])
    with pytest.raises(ValueError):
        render_flowchart([Node("A","")],[])
    with pytest.raises(ValueError):
        render_flowchart([Node("A","A")],[Edge("A","Z")])
