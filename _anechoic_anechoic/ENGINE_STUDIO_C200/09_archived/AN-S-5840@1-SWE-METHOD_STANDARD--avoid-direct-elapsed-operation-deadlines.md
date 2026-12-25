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
  status: archived
  version: 1
  updated_at: '2026-12-19T11:44:07Z'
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

#guard method_standards.contains ⟨.programmaticBeta, .no_direct_operation_deadline⟩
```
