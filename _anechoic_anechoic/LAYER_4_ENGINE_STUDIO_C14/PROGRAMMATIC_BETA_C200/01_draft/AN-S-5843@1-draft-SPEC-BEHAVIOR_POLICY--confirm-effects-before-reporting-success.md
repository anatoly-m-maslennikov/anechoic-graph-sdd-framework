---
atom_family: SPEC
atom_id: AN-S-5843
container:
  component: C200
tier: 2
context:
  template: behavior_policy
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-13T16:08:07.876393+00:00'
---

## Summary

Confirm effects before reporting success

## Purpose

Report success only after the declared work is confirmed. For a publication,
require a commit receipt for the exact invocation and candidate. Allow an
effect-free success only when the Contract explicitly admits that outcome.

## Formal Policy

```lean
import Policies.ConfirmedSuccess

#check @FormalSpec.Graph.has_effect_evidence
```
