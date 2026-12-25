"""Check the real Project identity topology against a paired Model export."""

import argparse
import json
from pathlib import Path

from ENGINE_STUDIO_C200.PROCESSORS_C204.PROJECT_STRUCTURE_C214.structure_engine__shared import (
    compile_structure,
)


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
    runtime = source(
        "component_declaration",
        "studio-runtime.md",
        {
            "id": "C200",
            "name": "ENGINE_STUDIO",
            "parent": "C00",
            "parameters": {
                "order": {"ordered": False},
                "execution": "Multi-Process",
                "runtime_role": "Root Runtime",
            },
        },
    )
    child = source(
        "component_declaration",
        "engine-runtime.md",
        {
            "id": "C201",
            "name": "Engine Runtime",
            "parent": "C200",
            "parameters": {
                "order": {"ordered": True, "number": 1},
                "execution": "Process",
            },
        },
    )
    p, nodes, endpoints, warnings = compile_structure(
        model, [runtime, root, studio, child]
    )
    assert (
        p is not None
        and p["id"] == "C00"
        and "parent" not in p
        and not endpoints
        and not warnings
    )
    assert {key: row["parent"] for key, row in nodes.items()} == {
        "C14": "C00",
        "C200": "C00",
        "C201": "C200",
    }
    legacy = {**root, "template": "project_manifest"}
    assert compile_structure(model, [runtime, legacy, studio, child]) == (
        p,
        nodes,
        endpoints,
        warnings,
    )
    _, unrooted, _, warnings = compile_structure(model, [root, child])
    assert not unrooted and any(
        "C200" in row["diagnostic"] for row in warnings
    )
    rooted_with_parent = {
        **root,
        "identity": {**root["identity"], "parent": "C14"},
    }
    p, _, _, warnings = compile_structure(
        model, [rooted_with_parent, studio, runtime, child]
    )
    assert p is None and any(
        row["diagnostic"] == "Unexpected Identity fields" for row in warnings
    )
    p, duplicates, _, warnings = compile_structure(
        model, [root, {**legacy, "source": "other.md"}, studio, runtime, child]
    )
    assert p is None and not duplicates and warnings
    print(
        "PASS C14 and C200 under C00, C201 under C200; refused missing ancestor, parented root, and duplicate root"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    try:
        model = json.loads(parser.parse_args().model.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        parser.error(str(error))
    check(model)
