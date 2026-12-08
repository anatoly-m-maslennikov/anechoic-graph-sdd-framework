---
atom_family: TKT
atom_id: AN-T-4500
container:
  atom: AN-T-4499
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-08T22:22:06.321655+00:00'
---

## Summary

Give agents compact QA and Release results

## Work

Return the outcome, grouped failures, next action, and full evidence links. Use existing QA reports and Release receipts. Include exact commit, image, and gate results when qualifying a release.

## Evidence

The QA suite and Local Release CLI default to compact output with a full log path. Use `--verbose` for full terminal output. The selected suite and exit semantics stay the same. QA links the complete run evidence. Local Release returns the candidate, verified gates, and receipt or failure paths.
