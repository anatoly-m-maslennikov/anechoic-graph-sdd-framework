"""Render a verified Model tree with its declared Relation counterparts."""

import argparse
from collections import defaultdict
import json
from pathlib import Path


NOTATION = {
    "IS_CONTAINED_BY": "/",
    "IS_NARROWER_THAN": "//",
    "IS_PROPERTY_OF": ".",
    "IS_INSTANCE_OF": "$",
}


def render_model_tree(tree):
    nodes = {node["id"]: node for node in tree["nodes"]}
    if len(nodes) != len(tree["nodes"]):
        raise ValueError("Duplicate Model node identity")
    children = defaultdict(list)
    for key, node in nodes.items():
        parent = node.get("parent")
        if parent is None:
            continue
        children[parent].append((key, NOTATION[node["parent_relation"]]))

    lines = [
        "# Anechoic Model and Structure",
        "",
        "`/` contains. `//` has a narrower kind. `.` has a Property. "
        "`$` has an instance. `<-->` gives the reverse name of the same Relation.",
        "",
    ]
    seen = set()

    def append(key, marker, depth):
        if key in seen:
            raise ValueError(f"Repeated node in Model tree: {key}")
        seen.add(key)
        prefix = f"`{marker}` " if marker else ""
        node = nodes[key]
        lines.append(f"{'  ' * depth}- {prefix}{node['label']}")
        if reverse_name := node.get("reverse_name"):
            lines.append(f"{'  ' * (depth + 1)}- `<-->` {reverse_name}")
        for child, relation in children[key]:
            append(child, relation, depth + 1)

    for key in tree["roots"]:
        append(key, "", 0)
    if seen != nodes.keys():
        raise ValueError("The Model tree has unresolved nodes or cycles")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tree", type=Path)
    args = parser.parse_args()
    print(render_model_tree(json.loads(args.tree.read_text())), end="")


if __name__ == "__main__":
    main()
