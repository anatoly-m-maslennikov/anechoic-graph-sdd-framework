---
atom_family: SPEC
atom_id: AN-S-2486
container:
  component: C18
tier: 4
context:
  viewpoint: QA
state:
  status: archived
  version: 22
  updated_at: 2026-10-26 00:46:35 +0400
---
## Summary

Describe one admitted Atom replacement

# Summary

Describe one admitted Atom replacement

## Scope

Workflow admission owns identity, Version/time, lifecycle and complete schema decisions. Connector calls use CA-D-625 only to verify the supplied request, source preconditions and permission and to perform the explicit mechanical operation. A connector does not choose those decisions.

CA-O-031's mutation-free description of one predecessor replacement and independent replacement descriptions under CA-M-372.

## Claim

The description preserves the exact predecessor and explicit proposed or admitted successor set, with currentness and permission evidence. It does not turn a description into an applied replacement or one cross-Atom transaction.

## Details

### Required test cases

- Describe one exact predecessor and one explicit fresh-ID successor proposal. Separately retain the complete already-active successor set where the governing replacement rules admit it; no pair-only normalization drops an admitted successor.
- Change the Summary only by wording. Verify the description requires a new Atom ID and predecessor archival; ordinary same-ID Modify is rejected even when the Claim is unchanged.
- Reject missing, unresolved, inactive, duplicate, self-referential, stale or unadmitted existing successor evidence. A proposal is not falsely reported as an existing active Atom.
- For several predecessor mappings, describe each independent action in order. On the first failure, retain earlier descriptions, leave later mappings unperformed and invent no transactional batch or application.
- Independently check the example target 100, created 200 and archived 100. Before application, created and archived remain proposed, not observed effects. Incoming references to 100 are listed or discoverable but never automatically rewritten.

### Acceptance criteria

Descriptions are mutation-free and distinguish proposed from observed identities. Every mapping preserves the explicit predecessor/successor inputs and its own admission boundary. Application needs separately current sealed authorization; the description's permission does not authorize a new action. Resume/retry of the new workflow family remains deferred.

### Failure disposition

Reject lost or invented IDs, changed mappings, false effect/completion claims, implicit reference rewrites or cross-Atom rollback guarantees. Retain the exact descriptions and source-state evidence. These cases specify later checks and record no observed pass.
