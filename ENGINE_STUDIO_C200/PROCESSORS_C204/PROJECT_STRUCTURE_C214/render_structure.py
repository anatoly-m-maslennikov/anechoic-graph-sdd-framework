"""Export the Studio Component and Endpoint inventory from Lean."""

import argparse
import json
import os
import re
import runpy
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def export_structure(lean, ontology):
    directory = Path(__file__).resolve().parent
    repo = directory.parents[2]
    formal = repo / "_anechoic_anechoic/ENGINE_STUDIO_C200/_SPEC/FORMAL_LEAN"
    roots = [
        formal / name
        for name in ("programmatic-spec", "programmatic-endpoints")
    ]
    sources = {
        str(path.relative_to(root).with_suffix("")).replace("/", "."): (
            path,
            root,
        )
        for root in roots
        for path in root.rglob("*.lean")
    }
    exporter = directory / "export_structure.lean"
    if not (ontology / "C213.olean").is_file():
        raise ValueError(
            f"Build the C9 Ontology package first. Missing {ontology / 'C213.olean'}"
        )

    with TemporaryDirectory(prefix="studio-structure-") as temporary:
        objects = Path(temporary)
        generated = objects / "source"
        library = formal / "policy-library"
        sys.path.insert(0, str(library))
        try:
            policy = runpy.run_path(str(library / "verify.py"))
            policy_sources = policy["compile_sources"]()
        finally:
            sys.path.pop(0)
        for key, content in policy_sources.items():
            module = key.replace("/", ".")
            if module not in sources:
                path = generated / f"{key}.lean"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)
                sources[module] = path, generated
        env = {
            **os.environ,
            "LEAN_PATH": os.pathsep.join(map(str, (objects, ontology))),
        }
        built = set()
        visiting = set()

        def build_imports(path):
            try:
                content = path.read_text(encoding="utf-8")
            except OSError as error:
                raise ValueError(f"Cannot read Lean source {path}") from error
            imports = re.findall(
                r"(?m)^(?:(?:public|meta) )*import (\S+)", content
            )
            for module in imports:
                if module in built or module not in sources:
                    continue
                if module in visiting:
                    raise ValueError(f"Cyclic Lean imports at {module}")
                visiting.add(module)
                source, root = sources[module]
                build_imports(source)
                try:
                    relative = source.relative_to(root)
                except ValueError as error:
                    raise ValueError(
                        f"Lean source {source} is outside its declared root {root}"
                    ) from error
                output = objects / relative.with_suffix(".olean")
                try:
                    output.parent.mkdir(parents=True, exist_ok=True)
                except OSError as error:
                    raise ValueError(
                        f"Cannot create Lean output directory {output.parent}"
                    ) from error
                try:
                    subprocess.run(
                        [
                            lean,
                            f"--root={root}",
                            "-DwarningAsError=true",
                            "-o",
                            output,
                            source,
                        ],
                        env=env,
                        check=True,
                    )
                except (OSError, subprocess.CalledProcessError) as error:
                    raise ValueError(
                        f"Cannot compile Lean source {source}"
                    ) from error
                visiting.remove(module)
                built.add(module)

        try:
            build_imports(exporter)
        except ValueError as error:
            raise ValueError("Cannot compile Lean import dependencies") from error
        try:
            result = subprocess.run(
                [lean, "-DwarningAsError=true", "--run", exporter],
                cwd=directory,
                env=env,
                check=True,
                text=True,
                stdout=subprocess.PIPE,
            )
        except (OSError, subprocess.CalledProcessError) as error:
            raise ValueError("Cannot run the Lean structure exporter") from error
        try:
            return json.loads(result.stdout)
        except json.JSONDecodeError as error:
            raise ValueError("Lean structure exporter returned invalid JSON") from error


def render_tree(inventory, root_id):
    components = {
        component["id"]: component for component in inventory["components"]
    }

    def endpoint_node(endpoint):
        return {
            "label": endpoint["name"],
            "note": "Endpoint"
            if endpoint["admitted"]
            else "Endpoint · deferred in admission inventory",
        }

    def component_node(component_id):
        component = components[component_id]
        children = [
            component_node(child) for child in component["component_ids"]
        ]
        children.extend(
            endpoint_node(endpoint) for endpoint in component["endpoints"]
        )
        children.extend(
            {
                "label": group["name"],
                "note": "API Group",
                "children": [
                    endpoint_node(endpoint) for endpoint in group["endpoints"]
                ],
            }
            for group in component["api_groups"]
        )
        children.extend(
            {"label": seed, "note": "Bootstrap Seed"}
            for seed in component["bootstrap_seeds"]
        )
        return {
            "label": f"{component_id} · {component['name']}",
            "children": children,
        }

    return [component_node(root_id)]


def markdown(nodes, depth=0):
    lines = []
    for node in nodes:
        note = f" · {node['note']}" if "note" in node else ""
        lines.append(f"{'  ' * depth}- {node['label']}{note}")
        lines.extend(markdown(node.get("children", []), depth + 1))
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", required=True, type=Path)
    parser.add_argument(
        "--ontology",
        required=True,
        type=Path,
        help="Compiled C9 Ontology package.",
    )
    parser.add_argument(
        "--output",
        required=True,
        type=Path,
        help="Directory for the JSON and Markdown reports.",
    )
    parser.add_argument(
        "--root",
        help="Component ID for the rendered subtree. The inventory always includes all Components.",
    )
    options = parser.parse_args()

    inventory = export_structure(
        options.lean.resolve(), options.ontology.resolve()
    )
    root_id = options.root or inventory["root_id"]
    if root_id not in {
        component["id"] for component in inventory["components"]
    }:
        parser.error(f"Unknown Component ID {root_id}")
    tree = render_tree(inventory, root_id)
    options.output.mkdir(parents=True, exist_ok=True)
    for filename, value in (
        ("structure.json", inventory),
        ("structure-tree.json", tree),
    ):
        (options.output / filename).write_text(
            json.dumps(value, indent=2, ensure_ascii=False) + "\n"
        )
    (options.output / "structure.md").write_text(
        "\n".join(markdown(tree)) + "\n"
    )


if __name__ == "__main__":
    main()
