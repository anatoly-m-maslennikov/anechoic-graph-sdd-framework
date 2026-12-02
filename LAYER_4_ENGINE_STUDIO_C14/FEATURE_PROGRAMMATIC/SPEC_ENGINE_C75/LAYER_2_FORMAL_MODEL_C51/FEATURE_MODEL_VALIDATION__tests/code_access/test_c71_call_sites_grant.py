"""Check the isolated C71 call-site admission grant."""

import ast
from pathlib import Path

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.structure.code_access_rules__pub import (
    parse_code_access,
)
from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_MODEL_VALIDATION.access.code_access import (
    allows_import,
)

ROOT = next(
    parent
    for parent in Path(__file__).resolve().parents
    if (
        parent / "AN-S-3037-SPEC-PROJECT_MANIFEST--declare-anechoic.md"
    ).is_file()
)
C15 = (
    ROOT
    / "_anechoic_anechoic/LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-3045-SPEC-COMPONENT_MANIFEST--declare-programmatic.md"
)
C71 = (
    ROOT
    / "_anechoic_anechoic/LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/KERNEL_MIXER_beta_C67/01_TIER_1_ARCHITECTURE/AN-S-3333-SPEC-COMPONENT_MANIFEST--declare-database-server-beta.md"
)
ENTRY = "realization_contracts.realization_sources__shared.CALL_SITES"


def boundaries(path):
    section = path.read_text().split("## Component Boundaries\n", 1)[1]
    return ast.literal_eval(
        section.split("```python\n", 1)[1].split("\n```", 1)[0]
    )


def test_exact_entry_is_granted_only_to_named_consumers():
    _, exports = parse_code_access(boundaries(C15))
    imports, _ = parse_code_access(boundaries(C71))
    assert imports[0] and ENTRY in imports[1]
    assert exports[ENTRY][1] == {
        "C71",
        "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_C59/kernel_services/realization_audit",
        "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_C59/KERNEL_MIXER_C59__tests",
    }
    provider = {"id": "C15", "parent": "C14"}
    caller = {"id": "C71", "parent": "C67"}
    assert allows_import(
        ENTRY, caller, provider, exports, inherited_imports=(imports,)
    )
    assert not allows_import(
        ENTRY,
        {"id": "C72", "parent": "C67"},
        provider,
        exports,
        inherited_imports=(imports,),
    )
    assert not allows_import(
        "realization_contracts.realization_sources__shared.SOURCE_RECORDS",
        caller,
        provider,
        exports,
        inherited_imports=(imports,),
    )


def test_source_graph_extractor_has_only_its_two_consumers():
    entry = "realization_contracts.source_graph.source_graph__shared.python_code_units"
    c61 = (
        ROOT
        / "_anechoic_anechoic/LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/IWE_CONSOLE_C43/01_TIER_1_ARCHITECTURE/AN-S-3082-SPEC-COMPONENT_MANIFEST--declare-import-graph.md"
    )
    c74 = (
        ROOT
        / "_anechoic_anechoic/LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/ARCHITECTURE_ANALYSIS_C73/01_TIER_1_ARCHITECTURE/AN-S-3394-SPEC-COMPONENT_MANIFEST--declare-implementation-verification.md"
    )
    package = "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARCHITECTURE_ANALYSIS_C73/IMPLEMENTATION_VERIFICATION_C74/source_analysis"
    _, exports = parse_code_access(boundaries(C15))
    assert exports[entry][1] == {"C61", package}
    for path, caller in ((c61, "C61"), (c74, package)):
        imports, _ = parse_code_access(boundaries(path))
        assert entry in imports[1]
        assert allows_import(
            entry,
            {"id": caller, "parent": "other"},
            {"id": "C15", "parent": "C14"},
            exports,
            inherited_imports=(imports,),
        )
    assert not allows_import(
        entry,
        {"id": "C71", "parent": "C67"},
        {"id": "C15", "parent": "C14"},
        exports,
    )


def test_current_spec_size_grant_is_limited_to_realization_audit():
    c59 = ROOT / (
        "_anechoic_anechoic/LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/"
        "01_TIER_1_ARCHITECTURE/AN-S-3047-SPEC-COMPONENT_MANIFEST--declare-kernel-mixer.md"
    )
    entry = "kernel_services.component_metrics._spec_sizes"
    audit = "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_C59/kernel_services/realization_audit"
    imports, exports = parse_code_access(boundaries(c59))
    assert exports[entry][1] == {audit}
    assert entry in imports[1]
    assert allows_import(
        entry,
        {"id": audit, "parent": "C59"},
        {"id": "C59", "parent": "C15"},
        exports,
        inherited_imports=(imports,),
    )
    assert not allows_import(
        entry,
        {"id": "C71", "parent": "C67"},
        {"id": "C59", "parent": "C15"},
        exports,
        inherited_imports=(imports,),
    )


def test_beta_staged_spec_delta_grant_is_limited_to_delta():
    entry = (
        "realization_support.model.analysis_projection.apply_staged_spec_delta"
    )
    delta = "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_beta_C67/DATABASE_SERVER_beta_C71/realization_support/delta"
    imports, exports = parse_code_access(boundaries(C71))
    assert exports[entry][1] == {delta}
    assert entry in imports[1]
    assert allows_import(
        entry,
        {"id": delta, "parent": "C71"},
        {"id": "C71", "parent": "C67"},
        exports,
        inherited_imports=(imports,),
    )
    assert not allows_import(
        entry,
        {"id": "C72", "parent": "C67"},
        {"id": "C71", "parent": "C67"},
        exports,
        inherited_imports=(imports,),
    )


def test_beta_batch_reader_has_only_the_two_admission_consumers():
    entry = "storage.generation.generation_batch.read_batch"
    prefix = "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_beta_C67/DATABASE_SERVER_beta_C71/"
    consumers = {
        prefix + "realization_support/delta",
        prefix + "server_runtime",
    }
    imports, exports = parse_code_access(boundaries(C71))
    assert exports[entry][1] == consumers
    for consumer in consumers:
        assert allows_import(
            entry,
            {"id": consumer, "parent": "C71"},
            {"id": "C71", "parent": "C67"},
            exports,
            inherited_imports=(imports,),
        )
    assert not allows_import(
        entry,
        {"id": "C72", "parent": "C67"},
        {"id": "C71", "parent": "C67"},
        exports,
        inherited_imports=(imports,),
    )


def test_analysis_successors_admit_only_named_packages():
    base = "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/"
    cases = [
        (
            "AN-S-3047",
            "C59",
            "native_projection.replace_component_metrics",
            base + "KERNEL_MIXER_C59/kernel_services/realization_audit",
        ),
        (
            "AN-S-3333",
            "C71",
            "analysis_sql.query.table_names.sync_query_views",
            base
            + "KERNEL_MIXER_beta_C67/DATABASE_SERVER_beta_C71/realization_support/model",
        ),
        (
            "AN-S-3333",
            "C71",
            "DATABASE_SERVER_beta_C71__tests.native.atoms.test_native_atoms._native_generation",
            base
            + "KERNEL_MIXER_beta_C67/DATABASE_SERVER_beta_C71/DATABASE_SERVER_beta_C71__tests/model/analysis",
        ),
        (
            "AN-S-3082",
            "C61",
            "realization_graph",
            base
            + "IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/realization",
        ),
        (
            "AN-S-3082",
            "C61",
            "realization_graph_cli",
            base
            + "IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/realization",
        ),
        (
            "AN-S-3082",
            "C61",
            "stg_boundaries",
            base
            + "IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/realization",
        ),
        (
            "AN-S-3082",
            "C61",
            "STATE_ANALYSIS.STATE_ANALYSIS__shared",
            base
            + "IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/state",
        ),
        (
            "AN-S-3334",
            "C69",
            "generation.worker_graph",
            base + "WORKERS_beta_C69/WORKERS_beta_C69__tests/worker",
        ),
        (
            "AN-S-3067",
            "C53",
            "access.code_access.allows_import",
            base
            + "SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_MODEL_VALIDATION__tests/code_access",
        ),
    ]
    for atom_id, provider_id, entry, consumer in cases:
        paths = list(
            (ROOT / "_anechoic_anechoic").glob(
                f"**/01_TIER_1_ARCHITECTURE/{atom_id}-SPEC-COMPONENT_MANIFEST*.md"
            )
        )
        assert len(paths) == 1
        imports, exports = parse_code_access(boundaries(paths[0]))
        provider = {"id": provider_id, "parent": "owner"}
        caller = {"id": consumer, "parent": "other"}
        assert allows_import(
            entry, caller, provider, exports, inherited_imports=(imports,)
        ), entry
        assert not allows_import(
            entry,
            {"id": base + "unrelated", "parent": "other"},
            provider,
            exports,
            inherited_imports=(imports,),
        ), entry


def test_code_access_test_uses_narrow_consumer_rule():
    paths = list(
        (ROOT / "_anechoic_anechoic").glob(
            "**/01_TIER_1_ARCHITECTURE/AN-S-3054-SPEC-COMPONENT_MANIFEST*.md"
        )
    )
    imports, _ = parse_code_access(boundaries(paths[0]))
    assert "access.code_access.allows_import" in imports[1]
    assert "access.code_access._visibility" not in imports[1]
