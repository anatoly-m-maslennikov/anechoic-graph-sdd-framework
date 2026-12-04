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

Run C115 as a passive Project query executor on its private Unix socket.
C115 opens a completed immutable Project generation read-only. It executes
admitted queries and may use query-local state only to serve those queries.
It cannot execute Project writes or publication transactions.

The admitted Python owner executes schema changes, source capture, `stg`
to `int`, `biz` and `mrt` projection SQL, writes and rebuild orchestration.
It owns the publish and activate decision. Reuse existing Current projection
logic where its ownership and access contracts permit. Move required logic to
an admitted Python owner or library without an undeclared private import.

Complete and close the writable generation before a C115 reader opens it.
Bind the immutable generation and query to the exact Project, Runtime,
endpoint, caller and authority. Keep a prior generation available while an
in-flight query depends on it. A failed handoff leaves the
prior generation active. C115 does not activate or retire generations.

The Python owner must not give C111, C21, C46 or a public caller its write
authority. Keep the existing public Workbench SQL boundary read-only. C115
has no generic write, transaction execution, shared writer or projection
publication endpoint. Do not retain those operations under a new name.

Preserve the Project, Runtime, caller, endpoint, Manifest, Model, Structure,
catalog and epoch checks at their actual owners. The owner must preserve
startup readiness, stale-basis refusal, watcher coverage and audit scopes.
One failed invocation returns an explicit error when possible, with no
automatic retry or fallback. An unknown effect remains unknown.

The Python owner commits publication before activation. Readers see the prior
complete generation until activation. On failure, retain the prior projection
and Workspace state. Settle the owned writer, query readers and resources
before declaring a generation closed. Do not create output remaps or store
query output in Workspace.

Run evaluates admitted user SQL once on the secured reader and streams output
in bounded units during that response. Preserve order, metadata and explicit
failure, including a failure after partial delivery. Do not retain output for
later Page, rematerialize it on refresh, or re-execute SQL for pagination.

Database-owned lazy query history is a separate open decision. Do not add a
C115 per-Run log write or make query completion wait for that history. Keep
saved SQL definition authorization and durable lifecycle separate. History
expiry must not remove a saved definition. Neither store contains output rows.

Retire the C115-specific typed upload, source decoding and projection logic
only after the Python owner supplies equivalent behavior through the reviewed
query boundary. Preserve Current as default, scoped C111 reads, C116/C45 public
routes and existing compatibility exports. Keep prior receipts as evidence
for their exact sources; they do not qualify this new architecture.

Current streaming, Arrow conversion and producer read-ahead optimization are
deferred from the immediate C115 query check. They remain separate work; their
absence is not evidence that they are complete. Do not create new retained
query-output paths as an interim solution.

## Implementation convergence

The current code does not implement this target. C59 owns Python projection
logic and a DuckDB connection. C115 owns another writer, typed publication,
Result refresh and Workspace installation. A separate Python writer cannot
safely share that file with the running C115 owner.

The existing Python owner must create and activate immutable generations.
Define its generation handoff and post-commit installation. Remove the retained
Result registry and output-remap paths when the streaming route is verified.
Update the C115, C45 and C112 Manifests and retire the old route declarations
together with the implementation. Existing source does not yet prove this
handoff, reader continuity or the new streaming and query-log behavior.
