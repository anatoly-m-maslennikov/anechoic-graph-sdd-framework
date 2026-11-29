---
atom_family: TKT
atom_id: AN-T-4112
container:
  atom: AN-T-4111
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: "2026-11-29T09:16:50.296079+00:00"
---
## Summary

Add the Studio Runtime Settings Seed

## Acceptance

Write the Seed Manifest and Solution, then implement the library. Reuse
the mounted settings loader. Read and validate
`<mounted_folder>/.anechoic_global_runtime_settings.toml` at startup
and share the resolved settings with runtime processes.

Validate `workbench_storage` (`memory` or `disk`) and `journal_storage`
(`files` or `duckdb`). Preserve their existing defaults and pass the selected
values to the current database and journal startup paths.

Expose named timeout and deadline helpers. Define at most 10 duration
parameters and aim for 5. The `timeouts.enabled` switch is separate and
defaults to enabled. Only the Seed reads or resolves runtime timeout
settings. Verify the storage choices and both switch states.
