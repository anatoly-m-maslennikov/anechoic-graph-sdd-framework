---
atom_family: SPEC
atom_id: AN-S-4973
container:
  component: C72
tier: 0
context:
  template: solution
  viewpoint: DevOps
relations:
  ANSWERS:
  - AN-S-3342@6
state:
  status: active
  version: 1
  updated_at: '2026-11-29T15:49:58.147897+00:00'
---

## Summary

Provide locked environments.

## Claim

### Prose Claim

Each of `engine`, `release`, and `setup` holds its own uv project and lock.

### Formal Claim

```python group
component_group(roles={}, entry_points=())
```
