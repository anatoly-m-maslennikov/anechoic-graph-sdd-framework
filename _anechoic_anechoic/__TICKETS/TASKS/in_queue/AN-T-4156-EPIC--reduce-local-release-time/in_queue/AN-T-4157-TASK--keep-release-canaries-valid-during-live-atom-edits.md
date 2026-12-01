---
atom_family: TKT
atom_id: AN-T-4157
container:
  atom: AN-T-4156
priority: 2
context:
  template: task
  label: Task
state:
  status: "in_queue"
  version: 1
  updated_at: "2026-11-30T13:22:36.246899+00:00"
---
## Summary

Keep release canaries valid during live Atom edits

## Work

Complete the existing change that removes live Atom content from canary proof invalidation. Continue to bind proofs to the relevant implementation, test inputs, installed framework, and target settings. Use the disposable Dev E2E Project and its retained database for packaged smoke.

## Acceptance

Run one sealed Local Release with an ordinary edit to a live Project Atom during testing. Verify that the passing checks and candidate image are reused through delivery. Verify that an effective target settings or installed framework change still invalidates the affected proof.

## Evidence

Run stage1-4135-main repeated three successful Dev E2E passes after live input changes. The discarded passes took 19m 14s.