---
atom_family: TKT
atom_id: AN-T-4078
container:
  atom: AN-T-4076
priority: 2
context:
  template: task
  label: Task
state:
  status: "in_queue"
  version: 1
  updated_at: "2026-11-27T16:39:25.540164+00:00"
---
## Summary

Package the OpenAPI document in the beta image

## Acceptance

Generate deterministic OpenAPI JSON as part of the beta_next build.
Use the packaged Framework Version and make the document readable
from the exact candidate image.
