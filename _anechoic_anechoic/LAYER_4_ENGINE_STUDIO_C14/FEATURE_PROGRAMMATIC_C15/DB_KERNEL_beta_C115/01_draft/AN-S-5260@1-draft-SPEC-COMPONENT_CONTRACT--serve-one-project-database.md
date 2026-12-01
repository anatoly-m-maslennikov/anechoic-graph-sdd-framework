---
atom_family: SPEC
atom_id: AN-S-5260
container:
  component: C115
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
  updated_at: '2026-12-01T23:08:39+00:00'
---
## Summary

Serve one Project database

## Guarantee

For a standalone fixture, accept its configured identity and reject a different
identity. Let independent read-only requests observe a complete committed
snapshot while a writer prepares and commits. Serialize authorized writes and
roll back a failed batch. Admit zero Component clients or providers. Import,
export, and call no other Component, and grant no Component access to C115.
Only C115-owned disposable tests may launch and call the OS process. It is
not an admitted Model Runtime or server interface. Studio does not launch or
select it.

The standalone scope does not establish Project Manifest or Model admission,
production generation publication, full retained Result behavior, exports, or
Graph parity. Future integration and its governing authority need separate
authorization and review. The fixture owner controls the process lifetime and
removes its private storage after the test.
