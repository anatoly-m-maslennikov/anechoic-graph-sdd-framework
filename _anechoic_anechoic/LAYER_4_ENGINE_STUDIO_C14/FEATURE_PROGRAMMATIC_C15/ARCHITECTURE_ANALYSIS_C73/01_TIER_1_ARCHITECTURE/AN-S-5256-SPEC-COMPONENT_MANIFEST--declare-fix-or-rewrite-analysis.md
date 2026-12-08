---
atom_family: SPEC
atom_id: AN-S-5256
container:
  component: C73
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:22:28.495005+00:00'
---

## Summary

Declare Fix or Rewrite Analysis

## Purpose

Help maintainers choose how to satisfy a changed Spec for one Component
or Package. Keep evidence, estimates, and unresolved work visible.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C118',
    name='Fix or Rewrite Analysis',
    viewpoint_whitelist=['DES', 'SPEC'],
)
```

## Component Boundaries

```python
{'code': {'exports': {'assessment__shared.assess': 'shared'}},
 'state': 'pure'}
```

## Component Contract

### Assess a fix and a rewrite

#### Guarantee

Given a Realization Graph snapshot, a scope, two sets of Spec obligations,
and two comparable effort estimates, return the baseline metrics, a bounded
code map, the obligation delta, and a recommendation or unresolved result.
Keep assessment within the C73 Runtime.
