---
atom_family: SPEC
atom_id: AN-S-5261
container:
  component: C113
tier: 0
context:
  template: solution
  lens: DES
relations:
  ANSWERS:
  - AN-S-5260@1-draft
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T21:57:50+00:00'
---
## Summary

Serve Project SQL through Rust

## Claim

### Prose Claim

Use a Project-bound private Unix socket. Admit one native SELECT on a secured
reader connection in a read-only transaction. Initialize DuckPGQ and security
settings before locking configuration. Require the Project write grant and a
bounded batch for writes. Execute each admitted batch in one transaction under
serialized writer admission. Roll back on failure.

Keep each read transaction on one committed snapshot. Do not infer that the
snapshot lasts across requests. Apply the governing retained Result and refresh
rules when Workbench operations are added. Preserve the existing Current path.

This Draft describes the target. The initial executable checkpoint covers the
private SQL boundary only; it does not yet establish Workbench, Graph,
generation, full data type, Project Manifest or Model admission parity.
