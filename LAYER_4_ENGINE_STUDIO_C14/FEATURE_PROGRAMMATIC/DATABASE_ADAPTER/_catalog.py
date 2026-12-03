"""Read the admitted lifecycle facts through a pinned Kernel generation."""

import json
from pathlib import Path
import re

from pydantic.dataclasses import dataclass


_CATALOG_SQL = """
SELECT g.id, g.model, g.structure,
       COALESCE((SELECT to_json(list(struct_pack(
          component_id := component_id, parent := parent, source_path := source_path,
          fields := fields, extra := component_extra, ref := ref, sha256 := sha256)))::VARCHAR
          FROM main.mrt_project_structure), '[]')
FROM main.int_lifecycle_generation g
"""
_NATIVE_ID = re.compile(r"[A-Z][A-Z0-9]*-[ST]-[0-9]+")


@dataclass(frozen=True)
class LifecycleCatalog:
    generation: str
    model: dict
    structure: dict
    components: dict

    def tier_one_directory(self):
        parameters = self.structure["project"].get("parameters", {})
        layout = parameters.get("project", {}).get("folder_layout", {})
        return layout.get("active_spec_by_tier", {}).get(
            "1", "01_TIER_1_ARCHITECTURE"
        )


def read_catalog(kernel, *, typed=False):
    rows = kernel.lifecycle_catalog() if typed else kernel.select(_CATALOG_SQL)
    if len(rows) != 1 or len(rows[0]) != 4:
        raise ValueError("One committed lifecycle generation is required")
    generation, model_json, structure_json, components_json = rows[0]
    if not isinstance(generation, str) or not generation:
        raise ValueError("Kernel returned no lifecycle generation")
    model, structure, facts = map(
        json.loads, (model_json, structure_json, components_json)
    )
    if (
        not isinstance(model, dict)
        or not isinstance(structure, dict)
        or not isinstance(facts, list)
    ):
        raise ValueError("Kernel returned invalid lifecycle facts")
    components = {}
    for item in facts:
        component_id = item["component_id"]
        if component_id in components:
            raise ValueError("Kernel returned an ambiguous Component")
        components[component_id] = {
            **(json.loads(item["extra"]) if item["extra"] else {}),
            "parent": item["parent"],
            "source_path": item["source_path"],
            "fields": json.loads(item["fields"]) if item["fields"] else {},
            "ref": item["ref"],
            "sha256": item["sha256"],
        }
    return LifecycleCatalog(generation, model, structure, components)


def component_directory(catalog, control_root, component_id):
    if component_id == "C00":
        return control_root if component_id in catalog.components else None
    directory = catalog.components.get(component_id, {}).get("spec_directory")
    if directory is None:
        return None
    path = Path(directory)
    if not path.parts or path.is_absolute() or ".." in path.parts:
        raise ValueError("Invalid admitted Component directory")
    return control_root / path


def find_atom_path(
    kernel, generation, control_root, reference, *, project_root=None
):
    """Find a carrier by a validated selector in one admitted generation."""
    atom_id = reference.atom_id
    if not _NATIVE_ID.fullmatch(atom_id):
        raise ValueError("Invalid Project Atom selector")
    if reference.version is not None and (
        type(reference.version) is not int or reference.version < 1
    ):
        raise ValueError("Invalid Atom Version")
    if project_root is not None:
        rows = kernel.lifecycle_atom_path(generation, reference)
    else:
        rows = _select_atom_path(kernel, atom_id, reference)
    if len(rows) != 1 or rows[0][0] != generation:
        return None
    relative = rows[0][1]
    if (
        not isinstance(relative, str)
        or Path(relative).is_absolute()
        or ".." in Path(relative).parts
    ):
        return None
    return (project_root or control_root) / relative


def _select_atom_path(kernel, atom_id, reference):
    if reference.version is None:
        condition = "a.status_group = 'Current'"
    else:
        exact = f"{atom_id}@{reference.version}" + (
            "-draft" if reference.draft else ""
        )
        condition = f"n.exact_ref = '{exact}'"
    return kernel.select(f"""
SELECT g.id, CASE WHEN a.relative_path = '.' THEN a.filename
                  ELSE a.relative_path || '/' || a.filename END AS source_path
FROM main.int_lifecycle_generation g, main.atoms a
JOIN main.native_references n ON a.reference = n.reference
WHERE split_part(n.exact_ref, '@', 1) = '{atom_id}' AND ({condition})
LIMIT 2
""")
