"""Exercise C96's Studio handoff through the existing C61 lint command."""

import json
import os
import subprocess
import sys
from hashlib import sha256

import pytest
from LAYER_1_TEST_GATES_C96 import boundary_lint

_TEMPLATES = (
    "project_declaration",
    "component_declaration",
    "declared_package",
    "import_declaration",
)


def _model():
    refs = [
        {"id": name, "address": f"Graph/Declaration/{name}"}
        for name in _TEMPLATES
    ]
    return {
        "templates": [
            {**ref, "scope": "project", "sections": ["Formal Identity"]}
            for ref in refs
        ],
        "canonical_model_schema": {
            "structure_model": {"identity_templates": refs}
        },
        "nodes": [
            {
                "parent": "Component.Parameters",
                "label": "Order",
                "value_constraints": {},
            }
        ],
        "component_parameter_profiles": [
            {
                "ordered": False,
                "has_number": False,
                "execution": None,
                "runtime_role": None,
            }
        ],
    }


def _json_file(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")
    return sha256(path.read_bytes()).hexdigest()


def _carrier(
    root,
    location,
    identifier,
    template,
    parent,
    primary,
    identity,
    companion,
    values,
    access=None,
):
    path = root / location
    path.parent.mkdir(parents=True, exist_ok=True)
    text = (
        f"---\natom_family: SPEC\natom_id: {identifier}\ncontainer:\n  component: {parent}\n"
        f"context:\n  template: {template}\n  viewpoint: SWE\nstate:\n  status: active\n  version: 1\n---\n"
        f"\n## Summary\n\nFixture\n\n## Formal Identity\n\n```lean\nimport Lean\n\nopen Lean\n\n"
        f"def {primary} : Lean.Json := json% {json.dumps(identity)}\n\n"
        f"def {companion} : Lean.Json := json% {json.dumps(values)}\n```\n"
    )
    if access is not None:
        text += f"\n## Formal Access\n\n```lean\ndef access : Lean.Json := json% {json.dumps(access)}\n```\n"
    path.write_text(text, encoding="utf-8")
    return sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def studio(tmp_path):
    root = tmp_path.resolve()
    control = "_anechoic_fixture"
    project = "AN-S-1-SWE-PROJECT_DECLARATION--fixture.md"
    pinned = {
        project: _carrier(
            root,
            project,
            "AN-S-1",
            "project_declaration",
            "C00",
            "projectIdentity",
            {"id": "C00", "name": "Fixture"},
            "projectStartupSettings",
            {
                "name": "Fixture",
                "parameters": {"root": {"prefix": "underscore"}},
            },
        )
    }
    for cid, name, access in (
        ("C200", "Studio", None),
        ("C14", "Shared", {"code": {"exports": {}}}),
    ):
        carrier = f"{control}/01_TIER_1_ARCHITECTURE/AN-S-{cid[1:]}-SWE-COMPONENT_DECLARATION--{name}.md"
        pinned[carrier] = _carrier(
            root,
            carrier,
            f"AN-S-{cid[1:]}",
            "component_declaration",
            "C00",
            "componentIdentity",
            {
                "id": cid,
                "name": name,
                "parent": "C00",
                "parameters": {"order": {"ordered": False}},
            },
            "componentPlacement",
            {
                "component_id": cid,
                "name": name,
                "layer": 4,
                "viewpoint_whitelist": ["SWE"],
            },
            access,
        )
    source = root / "ENGINE_STUDIO_C200" / "caller.py"
    provider = root / "SHARED_C14" / "provider__public.py"
    for path in (source, provider):
        path.parent.mkdir()
    source.write_text("import SHARED_C14.provider__public\n", encoding="utf-8")
    provider.write_text("value = 42\n", encoding="utf-8")
    model = root / "model.json"
    digest = _json_file(model, _model())
    map_path = root / "inventory.json"
    _json_file(map_path, pinned)
    declarations = root / "static-access.json"
    policy = {
        "version": 1,
        "python_roots": ["."],
        "components": {
            "C14": {"path": "SHARED_C14"},
            "C200": {
                "path": "ENGINE_STUDIO_C200",
                "code": {
                    "imports": {"only": ["SHARED_C14.provider__public"]},
                    "exports": {},
                },
            },
        },
    }
    _json_file(declarations, policy)
    return root, model, digest, map_path, declarations, policy, source


def _lint(studio, *, flags=True):
    root, model, digest, carriers, declarations, *_ = studio
    args = [
        "--import-component",
        "C200",
        "--state-severity",
        "off",
        "--report",
    ]
    if flags:
        args += [
            "--studio-boundary-model",
            str(model),
            "--studio-boundary-model-sha256",
            digest,
            "--studio-boundary-carriers",
            str(carriers),
            "--studio-boundary-declarations",
            str(declarations),
        ]
    framework = boundary_lint._ENGINE.parent
    env = {
        **os.environ,
        "PYTHONPATH": os.pathsep.join(
            map(
                str,
                (
                    framework,
                    framework / "LAYER_5_QUALITY_ASSURANCE_C223",
                ),
            )
        ),
    }
    return subprocess.run(
        [
            sys.executable,
            "-B",
            "-m",
            "LAYER_5_QUALITY_ASSURANCE_C223.LAYER_1_TEST_GATES_C96.boundary_lint",
            str(root),
            *args,
        ],
        cwd=framework,
        env=env,
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )


def test_resolved_studio_to_shared_import_is_a_c61_error(studio):
    result = _lint(studio)
    assert result.returncode == 1, result.stderr
    assert '[["code_access", "error", 1]]' in result.stdout
    assert "import denied: SHARED_C14.provider__public" in result.stderr
    assert '"resolved_internal_imports": 1' in result.stderr
    assert '"project": "AN-S-1@1"' in result.stderr


def test_incomplete_coverage_does_not_report_clean(studio):
    studio[-1].write_text(
        "import SHARED_C14.provider__public\nimport unresolved_fixture\n",
        encoding="utf-8",
    )
    result = _lint(studio)
    assert result.returncode == 2, result.stderr
    assert (
        "incomplete Studio import resolution: unresolved_fixture"
        in result.stderr
    )
    assert "import denied: SHARED_C14.provider__public" in result.stderr


def test_missing_policy_never_falls_back_to_legacy(studio):
    studio[4].unlink()
    result = _lint(studio)
    assert result.returncode == 2, result.stderr
    assert "static-access.json" in result.stderr
    assert "ANECHOIC_STUDIO_BOUNDARY_INPUTS" not in result.stderr
    result = _lint(studio, flags=False)
    assert result.returncode == 2, result.stderr
    assert "Studio Static requires" in result.stderr


def test_carrier_drift_is_a_preparation_error(studio):
    root = studio[0]
    path = next(root.glob("*-PROJECT_DECLARATION--*.md"))
    path.write_bytes(path.read_bytes() + b"\n")
    result = _lint(studio)
    assert result.returncode == 2, result.stderr
    assert "Frozen C214 carrier inventory differs" in result.stderr


def test_model_sha256_mismatch_is_a_preparation_error(studio):
    model = studio[1]
    model.write_bytes(model.read_bytes() + b"\n")
    result = _lint(studio)
    assert result.returncode == 2, result.stderr
    assert "Model SHA-256 differs" in result.stderr


def test_broad_import_selector_is_not_admitted(studio):
    declarations, policy = studio[4:6]
    policy["components"]["C200"]["code"]["imports"]["only"] = ["siblings"]
    _json_file(declarations, policy)
    result = _lint(studio)
    assert result.returncode == 2, result.stderr
    assert "policy needs exact imports.only" in result.stderr


def test_file_owner_cannot_be_silently_attributed_to_another_component(studio):
    declarations, policy = studio[4:6]
    policy["components"]["C14"]["path"] = "SHARED_C14/provider__public.py"
    _json_file(declarations, policy)
    result = _lint(studio)
    assert result.returncode == 2, result.stderr
    assert "C30 cannot represent file-owned Component C14" in result.stderr


def test_legacy_inputs_still_route_through_c75(tmp_path, monkeypatch):
    commands = []

    def request(command, options):
        commands.append((command[0], options))
        if command == (boundary_lint._COMPILER,):
            return {
                "control_root": str(tmp_path),
                "structure": {},
                "config": {},
            }
        return 0, []

    monkeypatch.setattr(boundary_lint, "_request", request)
    assert boundary_lint._analyze(tmp_path, "C14", False, False, False) == (
        0,
        0,
        0,
    )
    assert commands[0][1]["operation"] == "compile_static_structure"
    assert commands[1][1]["import_component"] == "C14"
