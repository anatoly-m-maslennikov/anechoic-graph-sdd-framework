---
atom_family: SPEC
atom_id: AN-S-2103
container:
  component: C15
tier: 3
context:
  viewpoint: DES
state:
  status: "archived"
  version: 1
  updated_at: "2026-11-27T15:07:37.342283+00:00"
---
## Summary

Declare CODEX_HOOK

## Claim

### Formal Claim

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import ScopeUnit

declare_entity(
    entity_name='CODEX_HOOK',
    instance=ScopeUnit(
        id='CA-SU-49',
        name='CODEX_HOOK',
        label='FEATURE',
        ordered=False,
        container='PROGRAMMATIC',
        structural_level=3,
    ),
)
```
