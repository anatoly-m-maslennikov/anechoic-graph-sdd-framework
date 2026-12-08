---
atom_family: SPEC
atom_id: AN-S-4703
container:
  component: C00
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: active
  version: 5
  updated_at: '2026-12-08T19:06:09.522727+00:00'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-4703@4
---

## Summary

Declare DevOps

## Purpose

Build Engine Studio and own Environments.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C80',
    name='DevOps',
    layer=3,
    viewpoint_whitelist=['DevOps'],
)
```

## Component Boundaries

```python
{'io': {'server': {}}}
```

## Component Contract

DevOps groups Environments and Release. The child Components own the entry points.

```python group
declare_group_contract(roles={'environments': 'C72'}, entry_points=())
```
