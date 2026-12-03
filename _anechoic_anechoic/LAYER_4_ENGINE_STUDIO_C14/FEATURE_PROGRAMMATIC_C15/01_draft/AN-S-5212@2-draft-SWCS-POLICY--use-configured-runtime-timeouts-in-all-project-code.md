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
  updated_at: '2026-12-02T23:58:41.033696+00:00'
---

## Summary

Use configured runtime timeouts in all Project code

## Claim

### Prose Claim

Every Project code site that sets an elapsed-time limit, including tests,
fixtures, test helpers and development tools, must obtain the limit through
the Studio Runtime Settings Seed. Ad-hoc elapsed-time limits are forbidden.

When the global `timeouts.enabled` setting is false, Project code must not
apply elapsed-time limits. The setting applies to tests and their helpers as
well as production code. Cancellation and resource guards remain available.
Polling cadence is not an elapsed-time limit when it does not end the work.

Static checks Project code and test code for timeout arguments, positional
timeout APIs and deadline calculations. It reports violations with their
source path and line. A test location does not exempt a timeout from this
policy.
