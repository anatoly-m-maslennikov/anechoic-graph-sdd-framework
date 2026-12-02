"""Bind the reviewed C75 Status defaults to a selected Framework installation."""

import json
from pathlib import Path

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.project.framework_database__pub import (
    read_framework_installation,
)

from ..LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1.compiler import (
    read_project_model_sources,
)
from ..LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.native.native_manifest_model import (
    compile_native_bindings,
    reviewed_model_records,
)
from .lifecycle_candidate import _STATUS_FALLBACK


_VERSION = 1
_MODEL_SHA256 = (
    "5a6d9bac92f1b1c0b9edb20fd1feb08b6a47fc8cad23cdb41075cb75eb8f85e8"
)
_INSTALLATION = "000_ANECHOIC_framework"
_SPECIFICATIONS = {
    "AN-S-2125": (
        13,
        "LAYER_1_META_ONTOLOGY_C9/_DOM/CONT/AN-S-2125-CONT-MANIFEST_PROPERTY--declare-atom-status.md",
        "766bc3149ced1b3e259b1216d9ce37daac5893732fe968463ac9bf616eeaef96",
    ),
    "AN-S-4913": (
        7,
        "LAYER_1_META_ONTOLOGY_C9/_DOM/CONT/AN-S-4913-CONT-MANIFEST_PROPERTY--declare-specification-status-values.md",
        "3b693ff2a756c9e6a1fda9c1547619e93e0bb6bdbf42267e943a0045de49e2dd",
    ),
    "AN-S-4914": (
        6,
        "LAYER_1_META_ONTOLOGY_C9/_DOM/CONT/AN-S-4914-CONT-MANIFEST_PROPERTY--declare-ticket-status-values.md",
        "d580ede352677b3f3ad1310d1f8bbeaed7e9cd996fdedb7aaba1384182c02706",
    ),
    "AN-S-1604": (
        41,
        "LAYER_2_META_METHODOLOGY_C58/_DOM/MTD/AN-S-1604-MTD--govern-atom-lifecycle-identity-and-version.md",
        "41686659f263a23c6aba513fc8bd03a0a2793c05ad521412f77ac4e836e7ab45",
    ),
    "AN-S-1831": (
        3,
        "LAYER_2_META_METHODOLOGY_C58/_DOM/MTD/AN-S-1831-MTD-ACTION--set-one-current-atom-status.md",
        "49c9f2c4ec5edb14201c317eee3f54f60173ee8fce6773f735994831751f1974",
    ),
}


def read_reviewed_status_authority(control_root, model):
    """Admit Framework defaults only for the exact reviewed Model selection."""
    records, originals, fingerprint = reviewed_model_records()
    bindings = json.loads(
        json.dumps(compile_native_bindings(records, originals))
    )
    if (
        model.get("binding_schema") != 1
        or model["declarations"] is not None
        or model["model_sha256"] != fingerprint
        or fingerprint != _MODEL_SHA256
        or model["bindings"] != bindings
    ):
        raise ValueError(
            "Framework Status authority requires the exact reviewed Model"
        )

    control = Path(control_root)
    try:
        declarations = read_project_model_sources(control)
    except (ValueError, OSError) as error:
        raise ValueError(
            "Project Model selection changed before Framework Status admission"
        ) from error
    if declarations is not None:
        raise ValueError(
            "Project Model selection changed before Framework Status admission"
        )
    digest, framework = read_framework_installation(control / _INSTALLATION)
    specifications = {}
    for path, atom_id, version, sha256 in framework:
        if atom_id not in _SPECIFICATIONS:
            continue
        if (
            atom_id in specifications
            or (version, path, sha256) != _SPECIFICATIONS[atom_id]
        ):
            raise ValueError(
                f"Ambiguous or changed delivered Status Specification {atom_id}"
            )
        specifications[atom_id] = {
            "ref": f"{atom_id}@{version}",
            "path": path,
            "sha256": sha256,
        }
    if specifications.keys() != _SPECIFICATIONS.keys():
        raise ValueError("Missing delivered Framework Status Specifications")

    return {
        "version": _VERSION,
        "model_sha256": fingerprint,
        "installation": _INSTALLATION,
        "framework_sha256": digest,
        "policy": "direct_atom_status",
        "status_domains": {
            family: sorted(values)
            for family, values in _STATUS_FALLBACK.items()
        },
        "specifications": list(specifications.values()),
    }
