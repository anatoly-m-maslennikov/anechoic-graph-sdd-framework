---
atom_family: TKT
atom_id: AN-T-4503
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

Automate Component folder moves

## Work

Preview Component folder moves and update manifests, Spec Bindings, and live
links. Reuse IDE refactoring for resolved code references. Verify compiled
Structure and Code Access. Use the QA and Release layer move as a regression
case.

## Evidence

The move preview reads an exact Git commit and emits a patch and report.
It updates exact path references, live links, sidecar paths, and resolved
Python path anchors. Active Spec references go through native lifecycle.

The QA and Release replay moved 571 files and edited 70 references.
The reviewed Manifest changes and Runtime Settings package rehome
completed the replay. Compiled Structure and C27/C223 Code Access passed.
The patch report preserves 28 paths for explicit review.
