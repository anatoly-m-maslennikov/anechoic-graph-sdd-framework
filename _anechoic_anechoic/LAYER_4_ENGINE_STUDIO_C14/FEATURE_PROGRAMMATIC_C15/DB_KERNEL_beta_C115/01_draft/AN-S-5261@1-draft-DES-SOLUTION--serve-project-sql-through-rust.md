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
in-flight query or retained Result depends on it. A failed handoff leaves the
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

The Python owner commits publication and affected Result refreshes before
activation. Readers see the prior complete generation until activation.
Install Result IDs and Workspace remaps only after confirmed publication.
On failure, retain the prior projection and Results. Settle the owned writer,
query readers and resources before declaring a generation closed.

Run evaluates admitted user SQL once on the secured reader. Stream large
output in bounded units into one stable retained Result. Preserve ordering,
metadata, lifetime and Page behavior. Refresh must see staged changes and
prior dependent Results; avoid redundant copies only where this visibility
and the read-only boundary remain intact.

Retire the C115-specific typed upload, source decoding and projection logic
only after the Python owner supplies equivalent behavior through the reviewed
query boundary. Preserve Current as default, scoped C111 reads, C116/C45 public
routes and existing compatibility exports. Keep prior receipts as evidence
for their exact sources; they do not qualify this new architecture.

## Implementation convergence

The current code does not implement this target. C59 owns Python projection
logic and a DuckDB connection. C115 owns another writer, typed publication,
Result refresh and Workspace installation. A separate Python writer cannot
safely share that file with the running C115 owner.

The existing Python owner must create and activate immutable generations.
Define its generation handoff, Result registry and post-commit installation.
Update the C115, C45 and C112 Manifests and retire the old route declarations
together with the implementation. Existing source does not yet prove this
handoff, reader continuity or retained Result behavior.
