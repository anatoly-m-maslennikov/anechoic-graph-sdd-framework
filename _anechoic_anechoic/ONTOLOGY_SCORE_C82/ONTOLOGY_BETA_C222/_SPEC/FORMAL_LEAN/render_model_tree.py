"""Render a verified Model tree with its declared Relation counterparts."""

import argparse
from collections import defaultdict
import json
from pathlib import Path


def _axis_suffix(values):
    if not values:
        return ""
    badges = [
        f"`{axis}: {value}`"
        for axis, value in sorted(values.items(), key=lambda entry: (entry[0].casefold(), entry[0]))
    ]
    return " · " + " ".join(badges)


def _cardinality(bounds):
    minimum = bounds["minimum"]
    maximum = bounds["maximum"]
    if minimum == maximum:
        return str(minimum)
    return f"{minimum}..{'*' if maximum is None else maximum}"


def _constraint_suffix(node):
    if (constraints := node.get("value_constraints")) is not None:
        occurrences = _cardinality(constraints["cardinality"])
        values = _cardinality(constraints["value_cardinality"])
        return (
            f" · `Cardinality: {occurrences}`"
            f" `Value format: {constraints['value_format']}`"
            f" `Value cardinality: {values}`"
        )
    if node.get("parent_relation") == "IS_PROPERTY_OF":
        return " · `Constraints undeclared`"
    return ""


def _structure_node(identity, label, parent, row):
    return {
        "id": f"component:{identity}",
        "label": label,
        "kind": "component_manifest",
        "parent": parent,
        "parent_relation": "IS_CONTAINED_BY",
        "source_ref": row["ref"],
        "source_path": row["source_path"],
        "source_sha256": row["sha256"],
    }


def _add_structure(tree, structure):
    [root] = [node["id"] for node in tree["nodes"] if node.get("kind") == "project_structure"]
    nodes = [
        _structure_node(identity, row["fields"]["name"],
                        root if row["parent"] == "C00" else f"component:{row['parent']}", row)
        for identity, row in structure["components"].items()
    ]
    parent_by_id = {node["id"]: node["parent"] for node in nodes}
    for node in nodes:
        parent = node["parent"]
        lineage = {node["id"]}
        while parent != root:
            if parent in lineage or parent not in parent_by_id:
                raise ValueError(f"Invalid Structure ancestry for {node['id']} at {parent}")
            lineage.add(parent)
            parent = parent_by_id[parent]
        node["tier"] = len(lineage)
    return {**tree, "nodes": tree["nodes"] + nodes}


def render_model_tree(tree, *, with_constraints=False):
    nodes = {node["id"]: node for node in tree["nodes"]}
    if len(nodes) != len(tree["nodes"]):
        raise ValueError("Duplicate Model node identity")
    children = defaultdict(list)
    notations = tree["parent_notations"]
    for key, node in nodes.items():
        parent = node.get("parent")
        if parent is None:
            continue
        children[parent].append((key, notations[node["parent_relation"]]))

    lines = [
        "# Anechoic Model and Structure",
        "",
        "The tree uses the Model's Relation notation. `<-->` gives the reverse name of the same Relation.",
        "",
        "Axes appear in alphabetical order by name.",
        "",
    ]
    if with_constraints:
        lines[0] += " with value constraints"
        lines.extend([
            "Property and Axis cardinality counts occurrences. Value cardinality counts values per occurrence.",
            "`*` marks an unbounded maximum. `Empty` is the Lean type for a field that holds no values.",
            "",
        ])
    seen = set()

    def append(key, marker, depth):
        if key in seen:
            raise ValueError(f"Repeated node in Model tree: {key}")
        seen.add(key)
        prefix = f"`{marker}` " if marker else ""
        node = nodes[key]
        kind_label = node.get("kind_label")
        kind = f" ({kind_label})" if kind_label else ""
        axes = _axis_suffix(node.get("axes"))
        constraints = _constraint_suffix(node) if with_constraints else ""
        lines.append(f"{'  ' * depth}- {prefix}{node['label']}{kind}{axes}{constraints}")
        if reverse_name := node.get("reverse_name"):
            reverse_axes = _axis_suffix(node.get("reverse_axes"))
            lines.append(f"{'  ' * (depth + 1)}- `<-->` {reverse_name}{reverse_axes}")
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
    parser.add_argument("--structure", type=Path, help="compiled Project Structure JSON")
    parser.add_argument("--json-output", type=Path, help="also write the complete tree as JSON")
    parser.add_argument("--constraints-output", type=Path, help="write a second Markdown tree with value constraints")
    args = parser.parse_args()
    tree = json.loads(args.tree.read_text(encoding="utf-8"))
    if args.structure is not None:
        tree = _add_structure(tree, json.loads(args.structure.read_text(encoding="utf-8")))
    markdown = render_model_tree(tree)
    if args.json_output is not None:
        args.json_output.write_text(json.dumps(tree, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.constraints_output is not None:
        args.constraints_output.write_text(render_model_tree(tree, with_constraints=True), encoding="utf-8")
    print(markdown, end="")


if __name__ == "__main__":
    main()
