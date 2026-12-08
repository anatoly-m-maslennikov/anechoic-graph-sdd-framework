---
atom_family: SPEC
atom_id: AN-S-2695
container:
  component: C9
tier: 1
context:
  viewpoint: DES
state:
  status: archived
  version: 2
  updated_at: 2026-10-29 09:34:45 +0400
---
## Summary

Define IS_EXECUTION_OF Relation

## Claim

IS_EXECUTION_OF connects an actual execution to the reusable definition being
executed. The stored direction is Workflow Run to Workflow. HAS_EXECUTION is
its declared derived inverse, not a second stored fact.

## Semantics

Workflow Run ((IS_EXECUTION_OF)) Workflow

The reusable definition is not the execution itself. Workflow Run's binding to
one Workflow belongs in the Workflow Run Entity Definition, not in every use
of this Relation Type.

## Details

This named Type uses the general `((RELATION_TYPE))` form. It creates neither
a Current registration nor a runtime fact.

