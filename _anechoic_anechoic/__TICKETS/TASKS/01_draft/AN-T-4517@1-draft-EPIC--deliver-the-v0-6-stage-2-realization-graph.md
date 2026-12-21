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
[Stage 1 MVP](AN-T-4514@1-draft-EPIC--rebuild-engine-studio-for-v0-6.md). Preserve existing Spec Bind links so
users can relate the As-Is graph to the published Formal Spec.

## Decomposition

1. Review the Active Stage 1 baseline and the Draft
   [C212 Implementation Loader](../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/SOURCE_LOADERS_C203/IMPLEMENTATION_LOADER_C212/01_draft/AN-S-5353@2-draft-SPEC-DECLARED_PACKAGE_MANIFEST--load-implementation.md).
   Use the shared watcher. Stage implementation facts independently from
   C211. Capture source, imports, calls, and ingestion issues.
2. Bind [C216 As-Is publication](../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/PROCESSORS_C204/IMPLEMENTATION_ANALYSIS_C216/01_draft/AN-S-5362@2-draft-SPEC-DECLARED_PACKAGE_MANIFEST--publish-as-is.md)
   to committed implementation staging. Publish queryable Realization
   nodes and edges with a matching basis. Preserve existing Spec Bind
   links on that basis.
3. Review the [C202 DuckPGQ Draft](../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/DB_SERVER_C202/01_draft/AN-S-5894@2-draft-SWE-IMPORT_MANIFEST--duckpgq-import-manifest.md)
   and qualify it on the shipped DuckDB build. Exercise
   `CREATE PROPERTY GRAPH` and `GRAPH_TABLE` against the published graph.
4. Review the Component and Endpoint declarations, Schemas, code
   bindings, and actual effects. Verify initial publication and an
   incremental implementation-source change on a disposable Project.

## Definition of Done

- The disposable Project exposes the As-Is graph through SQL, including
  imports and calls. The test links staged source, the committed graph,
  query results, and preserved Spec Bind references.
- The exact shipped DuckDB build passes both graph SQL controls.
- The Stage 1 acceptance path still passes. The registered scope and
  evidence link to the exact delivered implementation.

[Stage 3](AN-T-4518@1-draft-EPIC--deliver-the-v0-6-stage-3-studio-tools-and-console.md) owns automatic conformance publication,
additional editing tools, and IWE Console.
