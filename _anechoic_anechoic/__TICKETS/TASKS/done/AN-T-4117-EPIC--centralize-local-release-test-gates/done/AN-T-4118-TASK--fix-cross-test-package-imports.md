---
atom_family: TKT
atom_id: AN-T-4118
container:
  atom: AN-T-4117
priority: 2
context:
  template: task
  label: Task
state:
  status: "done"
  version: 1
  updated_at: "2026-11-29T11:04:51.016034+00:00"
---
## Summary

Fix cross-Test-Package imports

## Objective

Clear the existing cross-Test-Package imports reported by the
standalone Static check. The baseline is 69 import sites, including
65 imports of the Project Tools Test Package entry. The scan found
zero production-to-test imports.

## Acceptance

- Keep tests with their owning Packages and preserve fixture behavior
  when changing imports. Each Test Package keeps one registered suite
  owner.
- Demonstrate zero violations with the source-based Test Package
  import check enabled. Keep this check independent of the
  Realization Graph.
- Run the affected suites and verify Static allows Local Release to
  advance to Dev E2E Canary once its other checks pass.