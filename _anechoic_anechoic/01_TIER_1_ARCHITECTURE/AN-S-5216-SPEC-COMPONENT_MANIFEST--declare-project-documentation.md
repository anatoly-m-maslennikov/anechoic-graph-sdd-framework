---
atom_family: SPEC
atom_id: AN-S-5216
container:
  component: C00
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5216@2
state:
  status: active
  version: 3
  updated_at: '2026-12-21T19:22:33Z'
---

## Summary

Declare Project Documentation

## Purpose

Provide one home for human-facing documentation for users, project maintainers,
and operators: installation and use, release and operations, and guides to Axioms
and Applicable Principles.

## Delivery

`LAYER_8_PROJECT_DOCUMENTATION_C97/` is the documentation home. The root
`README.md` and `INSTALL.md` remain entry points. Authoritative source Atoms and
component-local documentation stay with their owners.

This component takes over the documentation previously delivered by Operator
Documentation (`C25`). Its [former manifest](../09_archived/AN-S-3041@6-SPEC-COMPONENT_MANIFEST--declare-operator-documentation.md)
and [delivery binding](../LAYER_9_OPERATOR_DOCUMENTATION_C25/09_archived/AN-S-521@11-DEVOPS--bind-operator-documentation-delivery-place.md)
are retained as history.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C97',
    name='Project Documentation',
    layer=8,
    viewpoint_whitelist=['DevOps', 'SWD'],
)
```
