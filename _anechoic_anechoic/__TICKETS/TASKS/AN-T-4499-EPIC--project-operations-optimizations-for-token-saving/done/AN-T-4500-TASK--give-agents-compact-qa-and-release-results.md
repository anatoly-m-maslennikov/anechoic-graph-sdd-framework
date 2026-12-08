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
  status: done
  version: 1
  updated_at: '2026-12-08T22:51:33.001731+00:00'
---

## Summary

Give agents compact QA and Release results

## Work

Return the outcome, grouped failures, next action, and full evidence links. Use existing QA reports and Release receipts. Include exact commit, image, and gate results when qualifying a release.

## Evidence

QA and Local Release default to compact JSON with the full `log` path.
Use `--verbose` for terminal output. Release keeps complete gate logs.
QA includes the first matching unittest failure and its bounded excerpt.
