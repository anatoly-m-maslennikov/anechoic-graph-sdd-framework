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
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-3289@9
state:
  status: draft
  version: 10
  updated_at: '2026-12-03T01:45:13.720710+00:00'
---
## Summary

Declare IS_REPLACEMENT_FOR

## Semantics

This Relation points from a successor to a predecessor. New revision
Drafts use an exact revision reference, which can have the same Atom ID
as the successor. Existing stable Atom ID references also resolve.
One successor can replace several predecessors.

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
