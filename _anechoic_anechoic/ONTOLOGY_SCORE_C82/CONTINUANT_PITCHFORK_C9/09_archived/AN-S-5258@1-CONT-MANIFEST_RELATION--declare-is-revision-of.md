---
atom_family: SPEC
atom_id: AN-S-5258
concern:
  subject: IS_REVISION_OF
  path: Model/Graph/Relation
  relation: is_narrower_than
container:
  component: C9
tier: 2
context:
  template: manifest_relation
  lens: DOM/CONT
state:
  status: archived
  version: 1
  updated_at: '2026-12-01T16:55:46+00:00'
---

## Summary

Declare IS_REVISION_OF

## Semantics

An Atom Revision belongs to one Atom with the same Atom ID. Its Version
belongs to the Revision. The Revision endpoint uses an exact internal
binding as defined in AN-S-5255. The Atom endpoint uses its stable ID.

`Atom Revision <@ Atom` means is revision for.
`Atom @> Atom Revision` means has revision.

## Formal Manifest

```python anechoic-edsl
from anechoic.model import Atom, Relation

class IsRevisionOf(Relation):
    name = 'IS_REVISION_OF'
    relation.inverse_alias = 'HAS_REVISION'
    relation.source_endpoint = {
        'level': 'instances',
        'entity_paths': (Atom,),
        'reference_form': 'exact_atom_revision',
    }
    relation.target_endpoint = {
        'level': 'instances',
        'entity_paths': (Atom,),
        'reference_form': 'base_atom_id',
    }
    relation.targets_per_source = 1
```
