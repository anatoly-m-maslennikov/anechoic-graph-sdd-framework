---
atom_family: TKT
atom_id: AN-T-4111
container:
  component: C14
priority: 2
context:
  template: task
  label: Epic
state:
  status: draft
  version: 1
  updated_at: "2026-11-29T10:05:26.682885+00:00"
---
## Summary

Centralize Python runtime timeouts

## Objective

Give the Operator one mounted runtime settings file for database storage,
Work Journal storage, and all non-test Python timeouts.

## Scope

- Add a Studio Runtime Settings Component Seed. Reuse the mounted settings
  loader and replace the mounted settings filename with
  `<mounted_folder>/.anechoic_global_runtime_settings.toml`.
- Put `workbench_storage` (`memory` or `disk`) and `journal_storage`
  (`files` or `duckdb`) in the same file. Reuse the existing backends.
- Use at most 10 named timeout durations across the file. Aim for 5 by
  sharing settings where operations use the same budget. The separate
  `timeouts.enabled` switch defaults to enabled.
- Require every non-test Python timeout or deadline to use the Seed library
  directly or receive a remaining budget derived from it. The Seed owns
  loading, validation, and resolution. Callers select a named timeout.
- Keep test timeouts under the test suite. Reconcile startup and readiness
  with the existing no-deadline rule in AN-S-4731.
- AN-T-4116 replaces the Standard Template with Policy in the Model and
  migrates Current and Draft Standard Atoms and their consumers.

## Acceptance

- The Seed validates both storage choices and passes them to the existing
  database and journal startup paths.
- The same mounted settings govern timeout calls in Studio and its workers.
  Changing a named duration changes its effective bound. The master switch
  disables all covered timeouts.
- Publish a Programmatic Policy and bind it to its AST-based implementation
  in the existing Static suite. The check reports ad-hoc timeout sites by
  path and line. The migrated non-test Python scope has zero findings.

## Implementation evidence

- AN-S-5210 declares Policy in the Active Model. Migrated 22 Current and
  Draft Standard carriers and kept archived revisions.
- AN-S-5211 declares the Runtime Settings Seed. The mounted file configures
  database and Journal storage, 10 duration settings, and one master
  switch. Setup reads the previous mounted filename for compatibility.
- AN-S-5212 is bound to the Static AST check. The checkout scan reports
  zero ad-hoc timeout findings. The mounted switch was verified through
  the Release settings command and a subprocess consumer.
- The Active Model compiled. Focused tests cover mounted settings,
  runtime launch, and the Static checker. Full checkout verification
  still reports unrelated Code Access and Test Gate fixture failures.
