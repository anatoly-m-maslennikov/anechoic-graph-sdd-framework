"""Check C73's pinned workflow read through the Spec Engine."""

from pathlib import Path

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
