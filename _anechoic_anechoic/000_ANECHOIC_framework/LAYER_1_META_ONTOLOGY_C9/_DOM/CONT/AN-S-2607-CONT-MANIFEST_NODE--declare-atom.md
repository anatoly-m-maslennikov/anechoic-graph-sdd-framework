---
atom_family: SPEC
atom_id: AN-S-2607
concern:
  subject: Atom
  path: Model/Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts
  relation: is_contained_by
container:
  component: C9
tier: 2
context:
  template: manifest_node
  lens: DOM/CONT
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-2607@26
state:
  status: "active"
  version: 27
  updated_at: '2026-12-01T16:30:03+00:00'
---

## Summary

Declare Atom

## Formal Manifest

```python anechoic-edsl
primary_entity(name=Atom, parent=Prescribed, identity=header.atom_id)
```

## Semantics

An **Atom Revision** is an instance of an Atom with an Atom ID and a
Version. A Draft and a non-Draft can share these values. When they do,
`ID@Version` is ambiguous. Use `ID@Version-draft` to select the Draft.
See AN-S-5255 for revision selection.

The authoritative Markdown file stores the Atom revision’s YAML Header and Markdown Content. Use the actual Carrier path and filename to locate that revision. Header.Container determines its containment. Carry the applicable authored properties on the Atom. Resolve other Atoms and governing declarations by reference.

Each contained Atom has its own identity and lifecycle. A change confined to the contained Atoms preserves the containing Atom’s identity.

Derive the expected Carrier filename and path from the Header and Content Summary using the declared Project Structure. A different filename or path is a placement discrepancy.
