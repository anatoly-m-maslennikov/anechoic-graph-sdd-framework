"""Report repeated authored Lean statements along verified Model branches."""

import argparse
from collections import defaultdict
from itertools import groupby
import json
from pathlib import Path


def _ancestors(node, parents):
    seen = {node}
    while (node := parents[node]) is not None:
        if node in seen:
            raise ValueError(f"Cyclic Model ancestry at {node}")
        seen.add(node)
        yield node


def _statement_occurrences(manifests, placements):
    by_statement = defaultdict(list)
    unplaced = []
    for manifest, statements in manifests:
        nodes = placements[manifest]
        if not nodes:
            unplaced.append(manifest)
        for row in statements:
            key = row["slot"], tuple(row["tokens"])
            for node in sorted(nodes):
                by_statement[key].append(
                    {
                        "manifest": manifest,
                        "node": node,
                        "line": row["line"],
                        "text": row["text"],
                    }
                )
    return by_statement, unplaced


def detect(tree, source):
    parents = {node["id"]: node.get("parent") for node in tree["nodes"]}
    placements = defaultdict(set)
    for manifest, (node, _) in source["placements"]:
        if node in parents:
            placements[manifest].add(node)
    ancestry = {node: list(_ancestors(node, parents)) for node in parents}
    by_statement, unplaced = _statement_occurrences(
        source["manifests"], placements
    )

    findings = []
    for (slot, _), occurrences in by_statement.items():
        occurrences.sort(
            key=lambda item: (item["manifest"], item["line"], item["node"])
        )

        def report(scope, anchor, matches):
            if (
                len({item["manifest"] for item in matches}) > 1
                and len({item["node"] for item in matches}) > 1
            ):
                findings.append(
                    {
                        "scope": scope,
                        "anchor": anchor,
                        "slot": slot,
                        "occurrences": matches,
                    }
                )

        groups = defaultdict(list)
        for item in occurrences:
            groups[parents[item["node"]]].append(item)
        for parent, members in groups.items():
            if parent is not None:
                report("siblings", parent, members)

        matching_nodes = {item["node"] for item in occurrences}
        upstream_matches = {
            node for item in matching_nodes for node in ancestry[item]
        }
        for leaf in sorted(matching_nodes - upstream_matches):
            branch = {leaf, *ancestry[leaf]}
            report(
                "branch",
                leaf,
                [item for item in occurrences if item["node"] in branch],
            )

    return {
        "manifests": len(source["manifests"]),
        "placed": len(source["manifests"]) - len(unplaced),
        "unplaced": sorted(unplaced),
        "findings": sorted(
            findings,
            key=lambda item: (
                item["scope"],
                item["anchor"],
                item["slot"],
                item["occurrences"][0]["text"],
            ),
        ),
    }


def write_reports(tree, source, blueprint, output):
    report = detect(tree, source)
    carriers = {}
    retained = {name for name, _ in source["manifests"]}
    for directory in (blueprint, blueprint / "relations"):
        catalog = json.loads(
            (directory / "declaration-evidence.json").read_text()
        )
        for name, evidence in catalog.items():
            key = (directory / name).relative_to(blueprint).as_posix()
            if key in retained:
                carriers[key] = (directory / evidence["carrier"]).resolve()
    report["sources"] = {
        name: str(path) for name, path in sorted(carriers.items())
    }
    (output / "formal-boilerplate.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    )

    lines = [
        "# Formal boilerplate",
        "",
        "Repeated record-field assignments and declaration bodies with identical Lean syntax.",
        "Whitespace and comments are ignored. These are review findings. A repeated value can be intentional.",
        f"Compared {report['placed']} of {report['manifests']} Manifests with compiled Model placement.",
        f"Found {len(report['findings'])} groups.",
        "",
    ]
    for scope, items in groupby(
        report["findings"], key=lambda item: item["scope"]
    ):
        lines.extend([f"## {scope.title()}", ""])
        for item in items:
            lines.append(f"- `{item['slot']}` under `{item['anchor']}`")
            occurrences = item["occurrences"]
            sample = occurrences[0]["text"]
            lines.extend(
                [
                    "",
                    "  ```lean",
                    *(f"  {line}" for line in sample.splitlines()),
                    "  ```",
                    "",
                ]
            )
            for match in occurrences:
                path = carriers[match["manifest"]]
                lines.append(
                    f"  - [{path.name}:{match['line']}](<{path}#L{match['line']}>)"
                )
            lines.append("")
    lines.extend(["## Manifests without compiled tree placement", ""])
    lines.extend(f"- `{name}`" for name in report["unplaced"])
    (output / "formal-boilerplate.md").write_text("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tree", type=Path, help="verified Model tree JSON")
    parser.add_argument(
        "statements",
        type=Path,
        help="statement input exported by verify.py --boilerplate-input",
    )
    parser.add_argument("--blueprint", type=Path, required=True)
    parser.add_argument("--reports-dir", type=Path, required=True)
    args = parser.parse_args()
    args.reports_dir.mkdir(parents=True, exist_ok=True)
    write_reports(
        json.loads(args.tree.read_text()),
        json.loads(args.statements.read_text()),
        args.blueprint.resolve(),
        args.reports_dir,
    )


if __name__ == "__main__":
    main()
