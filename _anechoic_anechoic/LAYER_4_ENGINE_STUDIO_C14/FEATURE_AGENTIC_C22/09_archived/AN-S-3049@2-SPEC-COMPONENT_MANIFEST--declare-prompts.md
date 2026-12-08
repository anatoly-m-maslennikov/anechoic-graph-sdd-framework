---
atom_family: SPEC
atom_id: AN-S-3049
container:
  component: C22
tier: 0
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: "archived"
  version: 2
  updated_at: "2026-11-22T03:36:18.623690+00:00"
---

## Summary

Declare PROMPTS

## Formal manifest

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import ComponentManifest

declare_entity(
    entity_name='Component Manifest',
    instance=ComponentManifest(
        component_id='C24',
        name='PROMPTS',
        viewpoint_whitelist=['DES', 'DevOps', 'QA', 'SPEC', 'SWD'],
        boundaries={'code': {'imports': [
            'carrier_read__pub.CarrierError',
            'carrier_read__pub.parse_carrier',
        ]}},
    ),
)
```
