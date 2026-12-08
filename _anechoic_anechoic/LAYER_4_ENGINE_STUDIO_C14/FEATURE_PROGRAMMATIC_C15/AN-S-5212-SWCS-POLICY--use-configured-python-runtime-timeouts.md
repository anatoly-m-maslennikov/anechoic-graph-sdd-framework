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
  viewpoint: SWD/SWCS
state:
  status: active
  version: 2
  updated_at: '2026-12-03T21:36:27+00:00'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5212@1
---

## Summary

Use configured Python runtime timeouts

## Claim

### Prose Claim

Every non-test Python site that sets an elapsed-time limit gets it through the Studio Runtime Settings Seed library. Use a declared timeout
setting or a remaining budget resolved by the Seed. The mounted settings
file supplies the durations and the single runtime switch.

The Static suite checks timeout arguments, positional timeout APIs, and
deadline calculations. It reports bypasses with the source path and
line. Test-owned limits and polling intervals retain their own roles.
