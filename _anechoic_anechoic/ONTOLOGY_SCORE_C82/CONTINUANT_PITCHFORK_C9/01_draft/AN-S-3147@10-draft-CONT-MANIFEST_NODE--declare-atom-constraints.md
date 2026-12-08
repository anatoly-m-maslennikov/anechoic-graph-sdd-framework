---
atom_family: SPEC
atom_id: AN-S-3147
concern:
  subject: Constraints
  path: Model/Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom
  relation: is_property_of
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: draft
  version: 10
  updated_at: '2026-11-29T08:31:48.375245+00:00'
---

## Summary

Declare Atom Constraints

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import (
    Atom, Component, MarkdownWithYAMLFrontMatter, NodeConstraints,
)

def check_atom_identity(atom: Atom) -> bool:
    parts = atom.atom_id.split("-")
    if len(parts) != 3:
        return False
    prefix, family, number = parts
    if not (prefix.isascii() and prefix.isalpha() and prefix.isupper()
            and (family == atom.family_marker or (atom.family_marker == 'C' and family == 'P'))
            and number.isascii() and number.isdecimal()):
        return False
    revision = f"{atom.atom_id}@{atom.version}"
    return atom.ref_id in (revision, f"{revision}-draft")

class Constraints(NodeConstraints):
    bearer = Atom
    node.constraints.ssot_carrier = MarkdownWithYAMLFrontMatter
    node.constraints.instance_check = check_atom_identity
    node.constraints.instance_relations = {'IS_CONTAINED_BY': {'target_entity_paths': (Component, Atom), 'targets_per_source': 1}}
    node.constraints.population_unique = (
        {"scope": "Project", "keys": ("Header.Atom ID", "Header.State.Version")},
        {
            "scope": "Project",
            "keys": ("Header.Atom ID",),
            "status_group": "Current",
        },
        {
            "scope": "Project",
            "keys": ("Header.Atom ID",),
            "status": "Ready",
            "single_value_paths": ("Header.Atom ID",),
        },
    )
```

## Formal Claim Explanation

The Project scope covers authoritative revision carriers for all Atom
families and statuses. It includes archive identity keys and counts
each source carrier once.

Current uses the admitted Model's status-group definition. Ready keeps
its own uniqueness constraint. Distinct Draft revisions can share the
same Atom ID. The Ref ID derives from the Atom ID, Version, and Status
marker in the Carrier format.
