---
atom_family: TKT
atom_id: AN-T-4102
container:
  atom: AN-T-4100
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-11-28T17:09:46+00:00'
---
## Summary

Separate branch Axis assignments from subtypes

## Acceptance

Define each Axis and its allowed values once, with Node or Relation as its bearer. Specify `set_axis_branch(parent=Node, axis_name=Perspective, value="To Be")`, inheritance, overrides, and forward and inverse Relation assignments. Inventory branches such as Prescribed and move pure classifications to Axis assignments while preserving inherited rules. Keep grouping labels in the classification projection.
