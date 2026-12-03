---
atom_family: SPEC
atom_id: AN-S-5212
concern:
  subject: Module
  path: Model/Graph/Node//Artifact//SSOT//Realization/Content
  relation: is_contained_by
container:
  component: C15
tier: 0
context:
  template: POLICY
  lens: SWD/SWCS
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5212@1
state:
  status: draft
  version: 2
  updated_at: '2026-12-03T00:44:47.997588+00:00'
---

## Summary

Forbid elapsed-time timeouts in all Project code

## Claim

### Prose Claim

Project code must not impose elapsed-time timeouts or deadlines. This rule
applies to production code, tests, fixtures, test helpers and development
tools in every Project language. No timeout setting or switch is required.

Work may stop by explicit cancellation, resource guards, a completed
operation, process failure or loss of its peer. Polling cadence is allowed
when it does not impose an elapsed-time limit on the work.

Static must check Project code and test code for timeout arguments,
positional timeout APIs and deadline calculations. It must report violations
with their source path and line. Test ownership does not exempt a timeout.
