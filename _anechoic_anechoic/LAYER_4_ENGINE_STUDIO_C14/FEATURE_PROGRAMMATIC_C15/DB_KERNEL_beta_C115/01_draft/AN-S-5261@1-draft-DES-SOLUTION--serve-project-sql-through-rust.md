---
atom_family: SPEC
atom_id: AN-S-5261
container:
  component: C115
tier: 0
context:
  template: solution
  viewpoint: DES
relations:
  ANSWERS:
  - AN-S-5260@1-draft
state:
  status: draft
  version: 1
  updated_at: '2026-12-04T22:40:18+00:00'
---
## Summary

Serve Project SQL through Rust

## Claim

### Prose Claim

Run C115 as the owner of the single live DuckDB database file described in
AN-S-5260. Provisioning binds the file identity and the private listener to
the admitted Project. C115 opens one DuckDB database instance for that file.
Its query sessions use separate connections to that instance.

Use a read-only transaction for read-only SQL and enforce the read-only grant
at dispatch. Use an admitted read-write connection for write SQL and DDL.
Keep write credentials separate from existing public query credentials.

The Python owner computes transformation inputs and sends database work to
C115 through the admitted adapter. Run rebuild work in the owner transaction.
Remove generation export, copy, activation, retirement, and query-time
handoff when the live owner path replaces them.

Preserve the Project, Runtime, caller, endpoint, Manifest, Model, Structure,
catalog and epoch checks at their actual owners. The owner must preserve
startup readiness, stale-basis refusal, watcher coverage and audit scopes.
One failed invocation returns an explicit error when possible, with no
automatic retry or fallback. An unknown effect remains unknown.

Commit projection changes in the owner transaction. Existing readers use
DuckDB transaction visibility to finish their reads. Preserve the earlier
committed state on failure. Keep retained Results and Workspace references
where existing callers use them.

Run evaluates admitted user SQL once on the secured reader. Reuse the existing
retained Result and Page behavior where it works. Preserve order, metadata,
isolation and explicit failure. Do not re-execute SQL for pagination.

Enable DuckDB QueryLog in the Project database instance. Read the built-in
system view through the ordinary SQL path. Use the in-memory storage supplied
by DuckDB and leave saved SQL definitions under their separate authority.

Retire the C115-specific typed upload, source decoding and projection logic
only after the Python owner supplies equivalent behavior through the reviewed
query boundary. Preserve Current as default, scoped C111 reads, C116/C45 public
routes and existing compatibility exports. Keep prior receipts as evidence
for their exact sources; they do not qualify this new architecture.

Current streaming, Arrow conversion and producer read-ahead optimization are
deferred from the immediate C115 query check. They remain separate work; their
absence is not evidence that they are complete. Reuse existing saved output
where it serves the normal query flow.

## Implementation convergence

The accepted baseline gives the Python owner a writable Project file and
opens a read-only copy in C115. The cutover must move the live file open and
SQL execution to C115 and connect the Python producer through that owner.

Update the C115, C45 and database adapter declarations with the implementation.
Use the contract's acceptance cases to verify that normal startup, rebuild,
and queries use the same file and that a write is visible to authorized readers.
