---
atom_family: SPEC
atom_id: AN-S-3356
container:
  component: C61
tier: 1
context:
  template: DECISION
  viewpoint: DES
state:
  status: active
  version: 2
  updated_at: '2026-11-26T16:38:46.245252+00:00'
---

## Summary

Report JavaScript import time effects and initialization cycles

## Claim

### Prose Claim

Report witnessed effects during Module evaluation and cycles with an order-
dependent binding read. Apply the selected CommonJS or ESM loader rules and
report source locations.
