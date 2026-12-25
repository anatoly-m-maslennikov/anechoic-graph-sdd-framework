"""Render a verified Model tree with its declared Relation counterparts."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import re


def _axis_suffix(values):
    if not values:
        return ""
    badges = [
        f"`{axis}: {value}`"
        for axis, value in sorted(
            values.items(), key=lambda entry: (entry[0].casefold(), entry[0])
        )
    ]
    return " · " + " ".join(badges)


def _endpoint_rows(pairs, depth):
    indent = "  " * depth
    for index, pair in enumerate(pairs, 1):
        source = " | ".join(pair["source"]["domains"])
        target = " | ".join(pair["target"]["domains"])
        yield f"{indent}- Pair {index} · `Source Domain: {source}` `Target Domain: {target}`"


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


def _structure_node(identity, row, root):
    parent = row["parent"]
    node = {
        "id": f"component:{identity}",
        "label": row["fields"]["name"],
        "kind": "component_declaration",
        "parent": root if parent == "C00" else f"component:{parent}",
        "source_ref": row["ref"],
        "source_path": row["source_path"],
        "source_sha256": row["sha256"],
    }
    if parent != "C00":
        node["parent_relation"] = "IS_CHILD_OF"
    return node


def _add_structure(tree, structure):
    [root] = [
        node["id"]
        for node in tree["nodes"]
        if node.get("kind") == "project_structure"
    ]
    nodes = [
        _structure_node(identity, row, root)
        for identity, row in structure["components"].items()
    ]
    parent_by_id = {node["id"]: node["parent"] for node in nodes}
    for node in nodes:
        parent = node["parent"]
        lineage = {node["id"]}
        while parent != root:
            if parent in lineage or parent not in parent_by_id:
                raise ValueError(
                    f"Invalid Structure ancestry for {node['id']} at {parent}"
                )
            lineage.add(parent)
            parent = parent_by_id[parent]
        node["tier"] = len(lineage)
    return {**tree, "nodes": tree["nodes"] + nodes}


def render_model_tree(tree, *, with_constraints=False):
    nodes = {node["id"]: node for node in tree["nodes"]}
    if len(nodes) != len(tree["nodes"]):
        raise ValueError("Duplicate Model node identity")
    children = defaultdict(list)
    parent_markers = {
        node["label"]: node["reverse_name"]
        for node in nodes.values()
        if "reverse_name" in node
    }
    parent_markers.update(tree["parent_notations"])
    for key, node in nodes.items():
        parent = node.get("parent")
        if parent is None:
            continue
        relation = node.get("parent_relation")
        children[parent].append(
            (key, parent_markers[relation] if relation else "")
        )

    lines = [
        "# Anechoic Model and Structure",
        "",
        "The tree uses the Model's Relation notation. `<-->` gives the reverse name of the same Relation.",
        "",
        "Axes appear in alphabetical order by name. Each Relation pair lists its possible endpoint domains.",
        "A concrete endpoint has one domain. Instance denotes a generic or unresolved instance classifier.",
        "",
    ]
    if with_constraints:
        lines[0] += " with value constraints"
        lines.extend(
            [
                "Property and Axis cardinality counts occurrences. Value cardinality counts values per occurrence.",
                "`*` marks an unbounded maximum. `Empty` is the Lean type for a field that holds no values.",
                "",
            ]
        )
    _append_tree_rows(lines, nodes, children, tree["roots"], with_constraints)
    if bindings := tree.get("constraint_bindings"):
        lines += ["", "## Constraint relations", ""]
        for binding in sorted(
            bindings, key=lambda item: (item["target"], item["source"])
        ):
            lines.append(
                f"- {binding['source']} `{binding['relation']}` {nodes[binding['target']]['label']}"
            )
    return "\n".join(lines) + "\n"


def _append_tree_rows(lines, nodes, children, roots, with_constraints):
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
        classification = ""
        if node.get("kind") == "model_manifest_template" and (
            branch := node.get("viewpoint_branch")
        ):
            classification = f" · `Viewpoint: {branch['root']}`"
        if component_id := node.get("governing_component_id"):
            component = nodes.get(f"component:{component_id}")
            owner = (
                f"{component_id} ({component['label']})"
                if component
                else component_id
            )
            classification += f" · `Component: {owner}`"
        lines.append(
            f"{'  ' * depth}- {prefix}{node['label']}{kind}{axes}{classification}{constraints}"
        )
        lines.extend(_endpoint_rows(node.get("endpoint_pairs", []), depth + 1))
        if reverse_name := node.get("reverse_name"):
            reverse_axes = _axis_suffix(node.get("reverse_axes"))
            lines.append(
                f"{'  ' * (depth + 1)}- `<-->` {reverse_name}{reverse_axes}"
            )
            lines.extend(
                _endpoint_rows(
                    node.get("reverse_endpoint_pairs", []), depth + 2
                )
            )
        for child, relation in children[key]:
            append(child, relation, depth + 1)

    for key in roots:
        append(key, "", 0)
    if seen != nodes.keys():
        raise ValueError("The Model tree has unresolved nodes or cycles")


def _properties_by_node(tree):
    nodes = {node["id"]: node for node in tree["nodes"]}
    owned = defaultdict(list)
    model_nodes = []
    for node in nodes.values():
        if node.get("parent_relation") == "IS_PROPERTY_OF":
            owned[node["parent"]].append(node)
        else:
            model_nodes.append(node)

    def descend(owner, path=()):
        for prop in owned[owner]:
            parts = (*path, prop["label"])
            yield parts, prop
            yield from descend(prop["id"], parts)

    for node in sorted(
        model_nodes, key=lambda item: (item["label"].casefold(), item["id"])
    ):
        ancestry = [node]
        while ancestry[-1].get("parent_relation") == "IS_NARROWER_THAN":
            ancestry.append(nodes[ancestry[-1]["parent"]])
        properties = {}
        for ancestor in reversed(ancestry):
            for path, prop in descend(ancestor["id"]):
                properties[path] = (prop, ancestor["id"])
        yield node, properties.items()


def _property_reports(tree, output):
    reports = {
        "node-ssot-properties.md": (
            "SSOT Properties by Model node",
            True,
            False,
        ),
        "node-all-properties.md": (
            "All Properties by Model node",
            False,
            False,
        ),
        "node-ssot-property-constraints.md": (
            "SSOT Properties and constraints by Model node",
            True,
            True,
        ),
    }
    properties = list(_properties_by_node(tree))
    for filename, (title, ssot_only, constraints) in reports.items():
        lines = [
            f"# {title}",
            "",
            "Includes direct Properties, nested Properties, and Properties inherited through narrowing.",
            "Instance rules can restrict inherited Properties to specific Atom families or roles.",
            "",
            "Each Property declares Authority as SSOT or Derived.",
            "",
        ]
        for node, declarations in properties:
            lines += [f"## {node['label']}", "", f"`{node['id']}`", ""]
            found = False
            for path, (prop, owner) in declarations:
                axes = prop.get("axes", {})
                authority = axes.get("Authority", axes.get("Value Authority"))
                if ssot_only and authority != "SSOT":
                    continue
                found = True
                line = f"- `{'.'.join(path)}`"
                if not ssot_only:
                    line += f" · `Authority: {authority or 'Undeclared'}`"
                if constraints:
                    line += _constraint_suffix(prop)
                if owner != node["id"]:
                    line += f" · inherited from `{owner}`"
                lines.append(line)
            if not found:
                lines.append("- No Properties in this report.")
            lines.append("")
        (output / filename).write_text("\n".join(lines), encoding="utf-8")


def _manifest_report(model_root, output, retained):
    lines = [
        "# Lean Ontology Engine Declaration inventory",
        "",
        "The Atom ID identifies a Declaration across revisions.",
        "Lean lines count the authored Formal Declaration block, including blank lines.",
        "",
        "| Source ID | Atom ID | Summary | Lean lines |",
        "| --- | --- | --- | ---: |",
    ]
    for directory in (model_root, model_root / "relations"):
        entries = json.loads(
            (directory / "declaration-evidence.json").read_text(
                encoding="utf-8"
            )
        )
        for name in sorted(entries):
            key = (directory / name).relative_to(model_root).as_posix()
            if retained is not None and key not in retained:
                continue
            source = (directory / entries[name]["carrier"]).resolve()
            text = source.read_text(encoding="utf-8")
            header = (
                text.split("\n---\n", 1)[0] if text.startswith("---\n") else ""
            )
            atom_id = re.search(r"(?m)^Atom ID: (AN-S-[0-9]+)$", header)
            _, summary = text.split("## Summary\n", 1)
            summary, formal = summary.split("## Formal Declaration\n", 1)
            summary = " ".join(summary.split("\n## ", 1)[0].split()).replace(
                "|", r"\|"
            )
            _, formal = formal.split("```lean\n", 1)
            lean, _ = formal.split("\n```", 1)
            source_id = source.name
            lines.append(
                f"| [{source_id}]({source}) | {atom_id[1] if atom_id else '—'} "
                f"| {summary} | {len(lean.splitlines())} |"
            )
    (output / "declaration-inventory.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tree", type=Path)
    parser.add_argument(
        "--structure", type=Path, help="compiled Project Structure JSON"
    )
    parser.add_argument(
        "--json-output", type=Path, help="also write the complete tree as JSON"
    )
    parser.add_argument(
        "--constraints-output",
        type=Path,
        help="write a second Markdown tree with value constraints",
    )
    parser.add_argument(
        "--reports-dir",
        type=Path,
        help="write Model tree, Property, and Manifest reports",
    )
    parser.add_argument(
        "--blueprint",
        type=Path,
        help="Ontology Blueprint FORMAL_LEAN directory for the Manifest report",
    )
    parser.add_argument(
        "--manifest-statements",
        type=Path,
        help="limit the Manifest report to verified sources",
    )
    args = parser.parse_args()
    if args.reports_dir is not None and args.blueprint is None:
        parser.error("--reports-dir requires --blueprint")
    tree = json.loads(args.tree.read_text(encoding="utf-8"))
    if args.structure is not None:
        tree = _add_structure(
            tree, json.loads(args.structure.read_text(encoding="utf-8"))
        )
    markdown = render_model_tree(tree)
    if args.json_output is not None:
        args.json_output.write_text(
            json.dumps(tree, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    if args.constraints_output is not None:
        args.constraints_output.write_text(
            render_model_tree(tree, with_constraints=True), encoding="utf-8"
        )
    if args.reports_dir is not None:
        args.reports_dir.mkdir(parents=True, exist_ok=True)
        (args.reports_dir / "model-tree.md").write_text(
            markdown, encoding="utf-8"
        )
        _property_reports(tree, args.reports_dir)
        retained = None
        if args.manifest_statements is not None:
            statements = json.loads(
                args.manifest_statements.read_text(encoding="utf-8")
            )
            retained = {name for name, _ in statements["manifests"]}
        _manifest_report(args.blueprint.resolve(), args.reports_dir, retained)
    print(markdown, end="")


if __name__ == "__main__":
    main()
