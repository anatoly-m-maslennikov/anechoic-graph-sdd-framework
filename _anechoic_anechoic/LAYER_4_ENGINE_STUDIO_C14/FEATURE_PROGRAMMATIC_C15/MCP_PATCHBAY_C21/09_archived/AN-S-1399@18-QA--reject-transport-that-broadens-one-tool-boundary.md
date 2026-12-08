---
atom_family: SPEC
atom_id: AN-S-1399
container:
  component: C21
tier: 3
context:
  viewpoint: QA
state:
  status: archived
  version: 18
  updated_at: 2026-11-09 07:45:15 +0400
---

## Summary

Reject transport that broadens one Tool boundary

## Claim

### Prose Claim

MCP cannot alter a canonical Tool's authority, cardinality, failure, **or** side-effect boundary.

## Details

### Test case

Forward one Atom Doer request while attempting **to** substitute a broader target set **or** success for a partial Tool outcome.

### Acceptance criteria

the request is rejected **or** the exact Tool outcome is retained; no broader **or** fabricated success crosses the boundary.

### Failure disposition

Stop the invocation **and** record the attempted semantic alteration.
