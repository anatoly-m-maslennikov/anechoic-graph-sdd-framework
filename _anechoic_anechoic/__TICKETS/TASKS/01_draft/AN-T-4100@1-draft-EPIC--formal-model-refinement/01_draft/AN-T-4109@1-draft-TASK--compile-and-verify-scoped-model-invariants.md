---
atom_family: TKT
atom_id: AN-T-4109
container:
  atom: AN-T-4100
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: "2026-11-29T11:16:18.656646+00:00"
---

## Summary

Compile and verify scoped Model invariants

## Acceptance

After approval, compile the reviewed declarations to checks over the
candidate generation. Reuse the existing identity inventory and Viewpoint
group expansion. Evaluate carrier identity before deduplication and
report incomplete coverage when archive keys are unavailable.

Cover duplicate revision keys across status groups, duplicate Current
IDs, valid revision history, and preservation of the Ready constraint.
Bind each Viewpoint check to one Component instance and read its own
Manifest's whitelist. Verify that it never compares another Component's
selections. Cover equal, disjoint, nested, and partially overlapping
scopes, unknown names, and cyclic groups. Check affected keys on changes.
