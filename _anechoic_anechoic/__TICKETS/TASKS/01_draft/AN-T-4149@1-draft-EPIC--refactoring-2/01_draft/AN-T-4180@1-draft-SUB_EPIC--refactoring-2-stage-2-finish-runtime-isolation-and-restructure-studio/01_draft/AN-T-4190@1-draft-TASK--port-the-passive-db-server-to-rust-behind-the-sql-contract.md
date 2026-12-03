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

## Staged C115 boundary

AN-T-4190 first qualifies C115 as an isolated DB Kernel Beta, then qualifies explicit selected-mode integration through the in-process DB RO and RW libraries. Current is the default. C115 has zero cross-Component code imports and exports and zero outbound Component calls.

In selected mode only, admit inbound requests through those libraries for the exact Project, caller and named operation. C45 has only the approved startup, Atom, Workbench/save and rebuild capabilities. C111 has only the approved lifecycle catalog RO operations. C21 and C46 have no DB adapter access or grants.

Standalone controls may use the separate C45-only singleton grants RO `atom_audit_basis` and RW `atom_audit_publication`. Normal selected startup issues neither grant.

Native Current and selected mode use only `content.summary` on this basis. Generalized declared Content and background Atom audit remain open within the AN-S-2565 and CA-D-715 Spec scope. Standalone controls do not qualify those production paths.

Selected C115 is eligible only for observed Header schema mode 2. Use Current's effective Runtime Workbench setting, including its mode-2 default, and pin that setting at admission. Refuse explicit mode 1 before selected startup.

C59 owns Current watcher history, its SQL mirror and the reviewed Current empty live-run and Runtime diagnostic snapshots.

For selected C115, one live C45 Project Backend owns history through C15's non-Runtime watcher-history library. It owns continuation and relays scoped observations with its existing publication grants. C115 consumes typed facts and has no watcher file access.

The populated observations described by AN-S-2565 still lack production producers on this Current basis; populated setter controls are fixture evidence.

This later authority does not change AN-T-4200's C45 → Current C59 path or its historical release evidence. AN-T-4191 remains independent. AN-T-4190 retains its full parity and exact C63 acceptance requirements.

The Operator established the inbound boundary in @thread:thr_hxi6ijrbbr#msg=3921 and confirmed that DB adapters are libraries, not runtimes, in @thread:thr_hxi6ijrbbr#msg=3943. AN0's Stage 2 closure decision and approved grant scope are recorded at @thread:thr_ubfg8ww4bq#msg=162013.

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Use the passive C115 DB Server API and the scoped C112 read and write
declarations and grants in the approved Drafts (`AN-S-5251@1-draft`,
`AN-S-5259@1-draft`, `AN-S-5260@1-draft`, `AN-S-5261@1-draft` at
`887c6d2bd9b82e962fe59877aa2014fd72047b8b`). Current is the default.

For explicit C115 selection, check the declared edges and exercise the
actual allowed and denied routes. Check Project, Runtime, caller, interface
and operation scope. Verify C45's named routes, C111's catalog and exact
Atom reads, and denial of frontend DB access.

Record the scope of isolated bounded replay separately from explicit failure
results, full-size parity, Workbench SQL parity, full-path profiling and
AN2 acceptance with the exact C63 receipt. Bind each result or open item
to the candidate and route.

## Definition of Done

- Compare the Python and Rust servers on the same frozen Projects and SQL operations. Check startup, concurrent reads, incremental refresh and the existing Workbench SQL endpoints.
- On the exercised Current and selected C115 routes, record one explicit
  error for each failed invocation. Verify that it ends without automatic
  retry or fallback, including a switch from selected C115 to Current.
  Preserve the existing transaction and publication safeguards.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.

Compare the fixed native `content.summary` projection on Current
`34ff806b` and selected C115 mode 2, including Summary extraction,
the rejection of a non-Summary SQL column, and one explicit error per
failed invocation on a real observed Header shape change. Verify that each
failed invocation ends without automatic retry or fallback.

Exercise the native audit reset targets, undeclared Relation findings and
dependent Result receipts. Native
selection does not issue async audit credentials. The general declared
Content seam and its audit operations have explicit fixture evidence
only. Full AN-S-2565 conformance requires a separate baseline with the
compiled declared schema on its native route.
