---
atom_family: TKT
atom_id: AN-T-4259
container:
  component: C00
priority: 2
context:
  template: task
  label: Epic
state:
  status: draft
  version: 1
  updated_at: '2026-12-04T10:09:30.396+00:00'
---

## Summary

Version 0_5 Architecture Refactoring

## Objective

Move DB Kernel Beta (C115), the query-only Rust DB Server, under a new
`PROGRAMMATIC_BETA` Component. Make it a sibling of `PROGRAMMATIC` (C15)
under Engine Studio (C14). Keep the C115 identity and name. Assign the new
parent's Component ID through the normal declaration workflow.

## Source baseline

- The Active Engine Studio Manifest (AN-S-3039) declares C14. The Active
  PROGRAMMATIC Manifest (AN-S-3045) declares C15 under C14. The C15 source
  directory is `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC`.
- The C115 Manifest Draft (AN-S-5259@1-draft) at `3b398a25cfe1`
  declares `DB Kernel Beta` under C15. Its carrier is in the C15 spec
  directory. Its contract and solution Drafts are in that directory's
  `DB_KERNEL_beta_C115` child.
- The Rust crate is at
  `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115`.
- The Stage 2 candidate describes a single-Project server with scoped
  publication routes. The Version 0_5 target below defines the query and
  ownership boundary for this Epic. Review differences before changing
  any caller or route in the implementation.

## Target structure

```text
Engine Studio (C14)
├── PROGRAMMATIC (C15)
└── PROGRAMMATIC_BETA
    └── DB Kernel Beta (C115)
```

## Ownership and scope

- C115 serves queries for databases that their authorized owners create
  or open. Support multiple databases with explicit database selection.
  Check the owner and applicable Project and Runtime binding for each
  request. Isolate database handles, queries, and results.
- Keep decisions to create or open a database with its owner. C115 executes
  authorized requests under that owner's scope. Keep ingestion and
  transformation ownership in the Python Loader and Transformer under
  PROGRAMMATIC. Keep their control of preparation and publication.
- Preserve the private DB Server boundary. C115 imports and exports no
  Component code and makes no outbound Component calls. Preserve caller
  grants and explicit errors. Leave Current as the default and keep
  AN-T-4180 and its Tasks outside this Epic's change scope.

## Work

1. Declare PROGRAMMATIC_BETA under C14 and move C115's declaration and
   source ownership to it. Update Spec Bindings, affected Component
   Manifests and Project Structure derivation. Keep C115's identity and
   reconcile its contract with the target ownership.
2. Trace imports, launch paths and callers. Update path-based references,
   adapter bindings, selectors, grants and fixtures as needed. Map each
   existing publication or query caller to its owner and approved route.
   Keep Python Loader and Transformer responsibilities with PROGRAMMATIC.
3. Update Cargo and build contexts, Studio image inputs, launcher artifact
   paths, and packaging and release checks that refer to the old location.
   Keep C115 selection explicit.

## Definition of Done

- Source admission and architecture checks show one C115 at the new parent
  and both sibling Components directly under C14. Spec Bindings resolve and required
  imports, launch paths, callers, and packaged artifacts use the new paths.
- Verify query parity through the packaged entry point. Use at least two
  owner-created or owner-opened databases. Verify correct database
  selection, isolation, and explicit errors for missing or unauthorized
  bindings.
- Verify that the Python Loader and Transformer retain control and that
  Current remains the default.
- Record verification commands and results against the exact candidate.
