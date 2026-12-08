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

AXIS_ABBREVIATIONS = {
    "Authority": "A",
    "Control Flow": "CF",
    "Functional": "F",
    "Graph Scope": "GS",
    "Ontology Level": "OL",
    "Perspective": "P",
    "Requirement": "R",
    "Temporality": "T",
    "Transitive": "Tr",
    "Value Authority": "VA",
    "Viewpoint": "V",
}

VALUE_ABBREVIATIONS = {
    "Derived": "D",
    "Mandatory": "M",
    "Model": "M",
    "Optional": "O",
    "Project": "P",
    "SSOT": "S",
    "no": "N",
    "yes": "Y",
}


def _axis_suffix(values):
    if not values:
        return ""
    badges = [
        f"`{AXIS_ABBREVIATIONS.get(axis, axis)}:{VALUE_ABBREVIATIONS.get(value, value)}`"
        for axis, value in sorted(values.items(), key=lambda entry: (entry[0].casefold(), entry[0]))
    ]
    return " · " + " ".join(badges)


def _structure_node(identity, label, kind, parent, row):
    return {
        "id": f"component:{identity}",
        "label": label,
        "kind": kind,
        "parent": parent,
        "parent_relation": "IS_CONTAINED_BY",
        "source_ref": row["ref"],
        "source_path": row["source_path"],
        "source_sha256": row["sha256"],
    }


def _add_structure(tree, structure):
    [root] = [node["id"] for node in tree["nodes"] if node.get("kind") == "project_structure"]
    nodes = [
        _structure_node(identity, row["fields"]["name"], "component_manifest",
                        root if row["parent"] == "C00" else f"component:{row['parent']}", row)
        for identity, row in structure["components"].items()
    ]
    for identity, row in structure["packages"].items():
        slug = Path(row["source_path"]).stem.split("--", 1)[-1]
        label = slug.replace("-", " ").title()
        nodes.append(_structure_node(identity, label, "component_seed_manifest",
                                     f"component:{row['component']}", row))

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
        "Axes appear in alphabetical order by name. `A:D` means Authority Derived and `A:S` means Authority SSOT.",
        "`F` is Functional, `OL` is Ontology Level, `R` is Requirement, `Tr` is Transitive, "
        "and `VA` is Value Authority.",
        "`M` means Model for Ontology Level and Mandatory for Requirement. "
        "`O` is Optional, `P` is Project, and `Y` and `N` are Yes and No.",
        "",
    ]
    seen = set()

    def append(key, marker, depth):
        if key in seen:
            raise ValueError(f"Repeated node in Model tree: {key}")
        seen.add(key)
        prefix = f"`{marker}` " if marker else ""
        node = nodes[key]
        kind = " (Spec Atom Template)" if node.get("kind") == "spec_atom_template" else ""
        axes = _axis_suffix(node.get("axes"))
        lines.append(f"{'  ' * depth}- {prefix}{node['label']}{kind}{axes}")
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
    args = parser.parse_args()
    tree = json.loads(args.tree.read_text(encoding="utf-8"))
    if args.structure is not None:
        tree = _add_structure(tree, json.loads(args.structure.read_text(encoding="utf-8")))
    markdown = render_model_tree(tree)
    if args.json_output is not None:
        args.json_output.write_text(json.dumps(tree, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(markdown, end="")


if __name__ == "__main__":
    main()
