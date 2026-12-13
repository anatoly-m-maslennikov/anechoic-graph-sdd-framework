---
atom_family: SPEC
atom_id: AN-S-5847
container:
  component: C200
tier: 2
context:
  template: behavior_policy
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-13T16:08:09.048156+00:00'
---

## Summary

Classify invalid input and internal errors

## Purpose

Report invalid caller input as invalid_input and a failure of the admitted
operation as internal_error. At a Beta HTTP boundary, map them to 400 and
500 respectively. Preserve a trace for internal failures under the
applicable logging and reply contract.

## Formal Policy

```lean
import Policies.ErrorMapping

#check FormalSpec.ErrorClass.http
#check FormalSpec.ErrorPolicy
```
