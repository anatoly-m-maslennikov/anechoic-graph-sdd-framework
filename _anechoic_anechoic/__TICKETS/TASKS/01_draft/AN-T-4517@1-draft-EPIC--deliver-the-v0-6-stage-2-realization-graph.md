---
atom_family: TKT
atom_id: AN-T-4517
container:
  component: C14
priority: 2
context:
  template: task
  label: Epic
relations:
  IS_BLOCKED_BY:
    - AN-T-4514
state:
  status: draft
  version: 1
  updated_at: '2026-12-21T07:30:55Z'
---

## Summary

Deliver the v0.6 Stage 2 Realization Graph

## Task

Build the first SQL-queryable As-Is Realization Graph on the accepted
Stage 1 baseline. Preserve existing Spec Bind relations so users can relate
As-Is realization facts to the published Formal Spec.

## Decomposition

1. Review the Active Stage 1 baseline and the C212 Implementation Loader
   contract. Use the shared watcher. Stage implementation facts independently
   from C211. Capture source, imports, calls, and ingestion issues.
2. Bind C216 As-Is publication to committed implementation staging. Publish
   queryable Realization nodes and edges with a matching basis. Preserve
   existing Spec Bind relations on that basis.
3. Review the C202 DuckPGQ import contract and qualify it on the shipped
   DuckDB build. Exercise
   `CREATE PROPERTY GRAPH` and `GRAPH_TABLE` against the published graph.
4. Review the Component and Endpoint declarations, Schemas, code
   bindings, and actual effects. Verify initial publication and an
   incremental implementation-source change on a disposable Project.
5. Migrate Static test cases to generation from the current Active Spec.
   Preserve the existing Static checks and their coverage. Verify that the
   required Static case inventory is complete and rejects stale or handwritten
   case definitions. This migration is Stage 2 work, not a Stage 1 gate.

## Definition of Done

- Stage 2 uses exact Active Project, Component, Endpoint, and import
  authority. Compile and check the exact carrier revisions; compilation of
  shared Lean modules alone does not close this item.
- The disposable Project exposes the As-Is graph through SQL, including
  imports and calls. The test links staged source, the committed graph,
  query results, and preserved Spec Bind references.
- The exact shipped DuckDB build passes both graph SQL controls.
- The Stage 1 acceptance path still passes. The registered scope and
  evidence link to the exact delivered implementation.
- Static case definitions are generated from the current Active Spec, with
  equivalent coverage and verified provenance.

Automatic conformance publication, additional editing tools, and IWE
Console are out of scope for Stage 2.
