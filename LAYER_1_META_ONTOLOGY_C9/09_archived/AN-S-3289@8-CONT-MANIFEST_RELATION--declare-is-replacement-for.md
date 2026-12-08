---
atom_family: SPEC
atom_id: AN-S-3289
concern:
  subject: IS_REPLACEMENT_FOR
  path: Model/Graph/Relation
  relation: is_narrower_than
container:
  component: C9
tier: 2
context:
  template: manifest_relation
  viewpoint: DOM/CONT
state:
  status: archived
  version: 8
  updated_at: '2026-11-28T09:21:26.937336+00:00'
---

## Summary

Declare IS_REPLACEMENT_FOR

## Semantics

This Relation points from a successor to the stable Atom ID of a different
predecessor. One successor can replace several predecessors. A new
revision of the same Atom uses its revision history to identify the
predecessor.

For SPEC, a Draft or Ready successor can declare the intended
replacement. Activation completes the replacement and archives the
Active predecessor.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import Atom, Relation

class Relation3289(Relation):
    name = 'IS_REPLACEMENT_FOR'
    relation.inverse_alias = 'IS_REPLACED_BY'
    relation.source_endpoint = {'level': 'instances', 'entity_paths': (Atom,)}
    relation.target_endpoint = {'level': 'instances', 'entity_paths': (Atom,), 'reference_form': 'base_atom_id'}
    relation.forbidden_status_pairs = (('active', 'active'),)
```
