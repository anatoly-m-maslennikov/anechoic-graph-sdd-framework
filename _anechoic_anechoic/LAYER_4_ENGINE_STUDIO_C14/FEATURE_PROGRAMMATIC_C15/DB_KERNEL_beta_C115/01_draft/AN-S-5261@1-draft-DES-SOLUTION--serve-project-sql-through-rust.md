---
atom_family: SPEC
atom_id: AN-S-5261
container:
  component: C115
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
  updated_at: '2026-12-01T23:08:39+00:00'
---
## Summary

Serve Project SQL through Rust

## Claim

### Prose Claim

Use a fixture-bound private Unix socket. Admit one native SELECT on a secured
reader connection in a read-only transaction. Disable automatic extension
installation and loading before initializing DuckPGQ. Disable external access
and lock the configuration before serving. Require the fixture write grant and a
bounded batch for writes. Execute each admitted batch in one transaction under
serialized writer admission. Roll back on failure.

Keep each read transaction on one committed snapshot. Do not infer that the
snapshot lasts across requests. Use only C115-owned disposable tests and
fixtures. Admit zero Component clients. Do not import, export, call, or grant
access to another Component in either direction. The standalone executable
is not an admitted Model Runtime or server interface. Studio does not launch
or select C115.

This Draft describes the target. The initial executable checkpoint covers the
private SQL boundary only; it does not yet establish Workbench, Graph,
generation, full data type, Project Manifest or Model admission parity. The
fixture owner starts and stops the process and removes its private directory.
