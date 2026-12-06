"""Structured Mermaid flowchart generator."""
import json
import re
from dataclasses import dataclass

ID = re.compile(r"^[A-Za-z][A-Za-z0-9_]{0,39}$")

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
    if direction not in {"TB", "TD", "BT", "RL", "LR"}: raise ValueError("Invalid direction.")
    identifiers, lines = set(), [f"flowchart {direction}"]
    for node in nodes:
        if not ID.fullmatch(node.id) or node.id in identifiers or not node.label.strip():
            raise ValueError(f"Invalid node: {node.id}")
        identifiers.add(node.id); lines.append(f"    {node.id}[{json.dumps(node.label)}]")
    for edge in edges:
        if edge.source not in identifiers or edge.target not in identifiers:
            raise ValueError("Edge references an unknown node.")
        label = edge.label.replace("|", "/").replace("\n", " ").replace("\r", " ")
        lines.append(f"    {edge.source} -->|{label}| {edge.target}" if label else f"    {edge.source} --> {edge.target}")
    return "\n".join(lines) + "\n"
