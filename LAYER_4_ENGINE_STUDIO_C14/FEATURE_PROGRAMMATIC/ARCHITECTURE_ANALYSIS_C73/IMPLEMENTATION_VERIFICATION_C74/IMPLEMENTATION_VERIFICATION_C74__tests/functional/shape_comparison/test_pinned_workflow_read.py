"""Check C73's pinned workflow read through the Spec Engine."""

from pathlib import Path
import json
import os
import shutil

import pytest

from FEATURE_PROGRAMMATIC.ARCHITECTURE_ANALYSIS_C73.IMPLEMENTATION_VERIFICATION_C74.formal_runtime_client import (
    verify_formal_chain,
)

ROOT = next(
    path
    for path in Path(__file__).resolve().parents
    if (
        path / "AN-S-3037-SPEC-PROJECT_MANIFEST--declare-anechoic.md"
    ).is_file()
)
BASE = "_anechoic_anechoic/LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/KERNEL_MIXER_beta_C67/"
MANIFEST = {
    "path": BASE
    + "01_draft/AN-S-3333@35-draft-SPEC-COMPONENT_MANIFEST--declare-database-server-beta.md",
    "atom_id": "AN-S-3333",
    "version": 35,
    "status": "draft",
    "container_component": "C67",
}
SOLUTION = {
    "path": BASE
    + "DATABASE_SERVER_beta_C71/01_draft/AN-S-5041@1-draft-DES-SOLUTION--serve-view-sql-and-structure.md",
    "atom_id": "AN-S-5041",
    "version": 1,
    "status": "draft",
    "container_component": "C71",
}


def test_workflow_source_pin_is_read_and_stale_version_is_rejected():
    def run(solution):
        return verify_formal_chain(
            ROOT,
            "C71",
            MANIFEST,
            solution=solution,
            action="run_view_sql",
            lean="/nonexistent",
        )

    pinned = run(SOLUTION)
    assert pinned["outcome"] == "incomplete"
    assert pinned["diagnostics"][0]["field"] == "translation"
    stale = run({**SOLUTION, "version": 2})
    assert stale["outcome"] == "incomplete"
    assert stale["diagnostics"][0]["field"] == "state.version"
    assert stale["diagnostics"][0]["role"] == "solution"


def test_pinned_workflow_is_rendered_and_checked_by_real_lean():
    lean = shutil.which(os.environ.get("LEAN_BIN") or "lean")
    if lean is None:
        pytest.skip("Lean is not installed")
    result = verify_formal_chain(
        ROOT,
        "C71",
        MANIFEST,
        solution=SOLUTION,
        action="run_view_sql",
        lean=lean,
    )
    assert result["outcome"] == "compared"
    assert result["translation"]["status"] == "matched"
    assert result["sources"]["solution"]["sha256"] == (
        "d2bffe6a5e77f38c4c54e91ddd48e7067ceeae5e6a76c198bac4a26744bfede4"
    )
    stages = result["evidence"]["stages"]
    assert stages["rendering"]["action"] == "run_view_sql"
    assert stages["generated_claims"] == stages["lean_claims"]
    assert "stateDiagram-v2" in result["mermaid"]
    assert any(
        json.loads(program["stdout"]) == ["matched", "matched", "matched"]
        for program in result["evidence"]["comparison_programs"]
    )
    assert result["status"] == "unresolved"
