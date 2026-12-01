---
atom_family: SPEC
atom_id: AN-S-3040
container:
  component: C82
tier: 1
context:
  template: component_manifest
  lens: SPEC
state:
  status: "active"
  version: 9
  updated_at: '2026-12-01T16:55:46+00:00'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-3040@8
  CONTRIBUTES_TO:
  - AN-S-3328
---

## Summary

Declare Meta-ontology

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C9',
    name='Continuant Pitchfork',
    layer=1,
    lens_whitelist=['DES', 'DES/DOM', 'DOM/CONT', 'DOM/OCC', 'DOM/ONT', 'DevOps', 'QA', 'SWD'],
)
```
