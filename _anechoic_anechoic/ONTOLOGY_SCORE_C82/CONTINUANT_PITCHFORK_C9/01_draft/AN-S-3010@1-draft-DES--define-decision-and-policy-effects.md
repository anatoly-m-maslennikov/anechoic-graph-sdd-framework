---
atom_family: SPEC
atom_id: AN-S-3010
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: draft
  version: 1
  updated_at: '2026-11-29T09:30:54.304040+00:00'
---
## Summary

Define Decision and Policy effects

## Claim

### Prose Claim

A Decision directly affects a specific part of its owning Component's Realization. A Policy governs its stated Specification or Realization scope. A Policy covering the Realization of an entire Component also governs descendant Components.

## Details

Acceptance: a Decision owned by Component A applies to its specified part of A's Realization; a Policy covering A's whole Realization applies to A and its descendants. A sibling outside A's descendant tree is not included by that Policy's scope.

Sources: CA-A-1462@1-draft, CA-P-3082@1. Task: CA-P-3082.
