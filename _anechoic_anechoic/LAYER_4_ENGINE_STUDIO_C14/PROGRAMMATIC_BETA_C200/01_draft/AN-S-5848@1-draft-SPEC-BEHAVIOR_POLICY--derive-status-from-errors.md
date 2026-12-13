---
atom_family: SPEC
atom_id: AN-S-5848
container:
  component: C200
tier: 2
context:
  template: behavior_policy
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-13T16:08:09.222307+00:00'
---

## Summary

Derive status from errors

## Purpose

Report Failed when the invocation has at least one error and Done when it
has none. Either report can contain warnings. The conclusion that a Done
report represents real work follows from the separate confirmed-success
rule.

## Formal Policy

```lean
import Policies.ErrorStatus

#check @FormalSpec.Report.failed_iff_errors
#check @FormalSpec.Report.done_iff_no_errors
```
