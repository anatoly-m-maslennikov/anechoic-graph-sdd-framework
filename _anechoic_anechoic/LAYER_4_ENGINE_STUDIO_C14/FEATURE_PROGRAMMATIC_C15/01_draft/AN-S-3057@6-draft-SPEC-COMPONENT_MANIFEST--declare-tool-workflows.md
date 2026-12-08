---
atom_family: SPEC
atom_id: AN-S-3057
container:
  component: C15
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 6
  updated_at: '2026-11-29T02:30:53+00:00'
---

## Summary

Declare TOOL_WORKFLOWS

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C18',
    name='TOOL_WORKFLOWS',
    viewpoint_whitelist=['DES', 'DES/DOM', 'DevOps', 'QA', 'SWD'],
)
```

## Component Boundaries

```python
{'code': {'peer_access': 'peer-open'}}
```
