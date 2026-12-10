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
  status: active
  version: 9
  updated_at: '2026-12-01T00:34:12.517512+00:00'
---

## Summary

Declare IS_REPLACEMENT_FOR

## Semantics

This Relation points from a successor to a predecessor. New revision
Drafts use an exact revision reference, which can have the same Atom ID
as the successor. Existing stable Atom ID references also resolve.
One successor can replace several predecessors.

SPEC activation and initial Ticket publication complete the applicable
replacement. Archive each live predecessor selected by the operation.
An already Archived predecessor remains in history.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import Atom, Relation

class Relation3289(Relation):
    name = 'IS_REPLACEMENT_FOR'
    relation.inverse_alias = 'IS_REPLACED_BY'
    relation.source_endpoint = {'level': 'instances', 'entity_paths': (Atom,)}
    relation.target_endpoint = {'level': 'instances', 'entity_paths': (Atom,)}
    relation.forbidden_status_pairs = (('active', 'active'),)
```
