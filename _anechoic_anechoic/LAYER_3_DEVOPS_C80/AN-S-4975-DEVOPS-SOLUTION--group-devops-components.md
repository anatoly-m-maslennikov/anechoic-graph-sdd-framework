---
atom_family: SPEC
atom_id: AN-S-4975
container:
  component: C80
tier: 0
context:
  template: solution
  viewpoint: DevOps
relations:
  ANSWERS:
  - AN-S-4703@4
state:
  status: active
  version: 1
  updated_at: '2026-11-29T15:49:58.147897+00:00'
---

## Summary

Group devops components.

## Claim

### Prose Claim

The Project Structure assigns Environments to C72 and Release to C27.

### Formal Claim

```python group
component_group(roles={'environments': 'C72', 'release': 'C27'}, entry_points=())
```
