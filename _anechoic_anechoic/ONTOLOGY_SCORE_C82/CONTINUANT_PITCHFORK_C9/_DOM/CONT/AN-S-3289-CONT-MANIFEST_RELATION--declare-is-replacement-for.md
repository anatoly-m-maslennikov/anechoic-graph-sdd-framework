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
  lens: DOM/CONT
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-3289@10
state:
  status: active
  version: 11
  updated_at: '2026-12-01T17:13:11+00:00'
---

## Summary

Declare IS_REPLACEMENT_FOR

## Semantics

This Relation points from a successor to a predecessor. New revision
Drafts persist the exact predecessor binding in the Carrier under
AN-S-5255. It includes the Project prefix, Atom ID, Version, Status,
and carrier digest. The predecessor can have the same Atom ID as
the successor. Existing scalar targets use the public selector rules.
Reject a missing, stale, ambiguous, or self-referential target.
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
