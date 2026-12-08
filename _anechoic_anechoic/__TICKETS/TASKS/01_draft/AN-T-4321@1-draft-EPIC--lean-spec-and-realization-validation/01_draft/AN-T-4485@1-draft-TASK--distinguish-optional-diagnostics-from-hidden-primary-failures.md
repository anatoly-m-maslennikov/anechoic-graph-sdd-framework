---
atom_family: TKT
atom_id: AN-T-4485
container:
  atom: AN-T-4321
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-08T15:58:48.618726+00:00'
---

## Summary

Distinguish optional diagnostics from hidden primary failures

## Acceptance

Use the false positive and masking defect in AN-T-4336. Suppress the
hidden-failure finding only when the checker can establish that the
failure is in optional diagnostics and the same primary failure still
reaches the caller. Use a semantic pattern without path exemptions.

Exercise the allowed case, a primary error masked by cleanup, and an
unresolved caller path. Rerun the previously confirmed findings.
