---
atom_family: SPEC
atom_id: AN-S-5260
container:
  component: C113
tier: 0
context:
  template: component_contract
  lens: SPEC
relations:
  ANSWERS:
  - AN-S-5259@1-draft
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T21:57:50+00:00'
---
## Summary

Serve one Project database

## Guarantee

Admit a Project, its Manifest revision, and the relevant Model and basis before
their operations. Reject foreign bindings. Let independent read-only requests
observe a complete committed database snapshot while a writer prepares and
publishes. Serialize authorized writes and roll back a failed batch.

Preserve the selected Project's retained Results, query log ordering, paging,
exports, DuckPGQ, Graph and generation behavior under their governing Specs.
Keep published data and retained state valid after a failed publication.
Honor AN-S-3377@4, AN-S-5193@2 and AN-S-3401@1 where applicable. Review and
record exact retained-result refresh and trace authority before acceptance.

## References

AN-S-3047@45, AN-S-3377@4, AN-S-5193@2, AN-S-3401@1, AN-T-4181,
AN-T-4182 and AN-T-4190.
