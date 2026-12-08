---
atom_family: SPEC
atom_id: AN-S-5207
concern:
  subject: Perspective Assignment
  path: Model/Graph/Node//Artifact//SSOT//Prescribed
  relation: is_property_of
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: active
  version: 1
  updated_at: '2026-11-28T19:42:40.433917+00:00'
---

## Summary

Set the Prescribed branch Perspective

## Formal Manifest

```python anechoic-edsl
set_axis_branch(
    parent=Prescribed,
    axis_name=Perspective,
    value="To Be",
)
```
