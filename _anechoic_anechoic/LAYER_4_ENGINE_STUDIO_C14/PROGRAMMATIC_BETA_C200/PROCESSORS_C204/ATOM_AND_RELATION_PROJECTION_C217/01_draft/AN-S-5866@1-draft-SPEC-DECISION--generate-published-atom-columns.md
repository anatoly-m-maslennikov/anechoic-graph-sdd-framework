---
atom_family: SPEC
atom_id: AN-S-5866
container:
  component: C217
tier: 2
context:
  template: DECISION
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-17T10:49:29.514370+00:00'
---
## Summary

Define published Atom columns

## Purpose

Publish one row per validated Atom revision. Generate its columns from
the effective compiled Model and resolved Templates. Use canonical
Property paths as quoted SQL column names.

Use `Header.Identity.ID` and `Header.Revision.version` as the revision
key. Flatten each declared Relation under `Header.Relations`, including
derived counterparts. The Model determines scalar and list shapes.
Use the resolved Template section names under `Content`.

C217 publishes the generated table and its Current formal hash view
under one Model basis. C204's startup installer owns the fixed part of
the Stage 1 catalog. Coordinate the cutover with failure handling and
the three Canon readers.

## Claim

The [Lean generator](../../../_SPEC/FORMAL_LEAN/programmatic-beta-endpoints/PublishedAtomSchema.lean)
emits the physical Table DDL for the admitted Model. C217 executes
that DDL and publishes the corresponding rows in the same transaction.
