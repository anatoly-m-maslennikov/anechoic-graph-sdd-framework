---
atom_family: SPEC
atom_id: AN-S-5840
container:
  component: C200
tier: 2
context:
  template: method_standard
  viewpoint: SWE
state:
  status: active
  version: 2
  updated_at: '2026-12-25T08:02:27Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5840@1
---

## Summary

Avoid direct elapsed operation deadlines

## Purpose

Do not supply finite operation-completion timeouts or implement an elapsed
deadline directly in Beta source. Polling cadence, explicit cancellation,
retention, expiry and resource stops have their own rules.

The source check requires a resolved API or mechanism before it can report a
confirmed violation.

## Formal Standard

```lean
import MethodStandards

open Anechoic.Programmatic

#guard method_standards.contains ⟨.studio, .no_direct_operation_deadline⟩
```
