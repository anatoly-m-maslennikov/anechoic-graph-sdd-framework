---
atom_family: TKT
atom_id: AN-T-4190
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T23:08:39+00:00'
---
## Summary

Port the passive DB Server to Rust behind the SQL contract

## Work

- Port the passive DB Server after its SQL boundary is established.
- Retain the RO and RW library contract, DuckDB Project isolation, transactional publication, error receipts and query behavior.
- Profile the full path before selecting further Rust ports.

Prepare DB Kernel Beta with its own disposable fixtures and tests. Keep
Current selected and leave Component bindings disconnected in this phase.

The target is a passive DB Runtime. Authorized non-frontend Components
use its RO and RW interfaces through the corresponding in-process
libraries. MCP and the IWE Console frontend are excluded. C115 has zero
cross-Component code imports and exports and zero outbound calls.

Integration and selection require separate authorization. The original
Definition of Done remains open. See AN-S-5259, AN-S-5260, and AN-S-5261.

## Definition of Done

- Compare the Python and Rust servers on the same frozen Projects and SQL operations. Check startup, concurrent reads, incremental refresh, rollback, and the existing Workbench SQL endpoints.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.

Compare the fixed native `content.summary` projection on Current
`34ff806b` and selected C115 mode 2, including Summary extraction,
the rejection of a non-Summary SQL column, and rollback on a real
observed Header shape change. Exercise the native audit reset targets,
undeclared Relation findings and dependent Result receipts. Native
selection does not issue async audit credentials. The general declared
Content seam and its audit operations have explicit fixture evidence
only. Full AN-S-2565 conformance requires a separate baseline with the
compiled declared schema on its native route.
