"""Check the real Project identity topology against a paired Model export."""

import argparse
import json
from pathlib import Path

from structure_engine import compile_structure


def source(template, filename, identity):
    return {
        "template": template,
        "source": filename,
        "status": "active",
        "identity": identity,
    }


def check(model):
    root = source(
        "project_declaration", "project.md", {"id": "C00", "name": "Anechoic"}
    )
    parameters = {"order": {"ordered": False}, "execution": "In-Process"}
    studio = source(
        "component_declaration",
        "engine-studio.md",
        {
            "id": "C14",
            "name": "Engine Studio",
            "parent": "C00",
            "parameters": parameters,
        },
    )
    beta = source(
        "component_declaration",
        "programmatic-beta.md",
        {
            "id": "C200",
            "name": "Programmatic Beta",
            "parent": "C14",
            "parameters": parameters,
        },
    )
    p, nodes, endpoints, warnings = compile_structure(
        model, [beta, root, studio]
    )
    assert (
        p["id"] == "C00"
        and "parent" not in p
        and not endpoints
        and not warnings
    )
    assert {key: row["parent"] for key, row in nodes.items()} == {
        "C14": "C00",
        "C200": "C14",
    }
    legacy = {**root, "template": "project_manifest"}
    assert compile_structure(model, [beta, legacy, studio]) == (
        p,
        nodes,
        endpoints,
        warnings,
    )
    _, unrooted, _, warnings = compile_structure(model, [root, beta])
    assert not unrooted and any("C14" in row["diagnostic"] for row in warnings)
    rooted_with_parent = {
        **root,
        "identity": {**root["identity"], "parent": "C14"},
    }
    p, _, _, warnings = compile_structure(
        model, [rooted_with_parent, studio, beta]
    )
    assert p is None and any(
        row["diagnostic"] == "Unexpected Identity fields" for row in warnings
    )
    p, duplicates, _, warnings = compile_structure(
        model, [root, {**legacy, "source": "other.md"}, studio, beta]
    )
    assert p is None and not duplicates and warnings
    print(
        "PASS C00 → C14 → C200; legacy alias agrees; missing ancestor, parented root, and duplicate root refused"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    check(json.loads(parser.parse_args().model.read_text(encoding="utf-8")))
