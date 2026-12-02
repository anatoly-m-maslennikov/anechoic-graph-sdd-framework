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
