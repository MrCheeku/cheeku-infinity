"""Bounded structured Mermaid flowchart generator."""
import json
import re
from dataclasses import dataclass

ID = re.compile(r"^[A-Za-z][A-Za-z0-9_]{0,39}$")
MAX_NODES = 500
MAX_EDGES = 2_000
MAX_LABEL = 1_000


@dataclass(frozen=True)
class Node:
    id: str
    label: str


@dataclass(frozen=True)
class Edge:
    source: str
    target: str
    label: str = ""


def render_flowchart(nodes, edges, direction="TB"):
    if direction not in {"TB", "TD", "BT", "RL", "LR"}:
        raise ValueError("Invalid direction.")
    if not isinstance(nodes, (list, tuple)) or len(nodes) > MAX_NODES:
        raise ValueError(f"nodes must contain at most {MAX_NODES} entries.")
    if not isinstance(edges, (list, tuple)) or len(edges) > MAX_EDGES:
        raise ValueError(f"edges must contain at most {MAX_EDGES} entries.")
    identifiers, lines = set(), [f"flowchart {direction}"]
    for node in nodes:
        if not isinstance(node, Node) or not isinstance(node.id, str) or not isinstance(node.label, str):
            raise ValueError("Every node must have string id and label fields.")
        if not ID.fullmatch(node.id) or node.id in identifiers or not node.label.strip():
            raise ValueError(f"Invalid node: {node.id}")
        if len(node.label) > MAX_LABEL:
            raise ValueError(f"Node labels cannot exceed {MAX_LABEL} characters.")
        identifiers.add(node.id)
        lines.append(f"    {node.id}[{json.dumps(node.label, ensure_ascii=True)}]")
    for edge in edges:
        if (not isinstance(edge, Edge) or not isinstance(edge.source, str)
                or not isinstance(edge.target, str)
                or edge.source not in identifiers or edge.target not in identifiers):
            raise ValueError("Every edge must reference declared nodes.")
        if not isinstance(edge.label, str) or len(edge.label) > MAX_LABEL:
            raise ValueError("Edge labels must be strings of at most 1000 characters.")
        label = edge.label.replace("|", "/").replace("\n", " ").replace("\r", " ")
        label = "".join(char for char in label if ord(char) >= 32)
        lines.append(
            f"    {edge.source} -->|{label}| {edge.target}"
            if label else f"    {edge.source} --> {edge.target}"
        )
    return "\n".join(lines) + "\n"
