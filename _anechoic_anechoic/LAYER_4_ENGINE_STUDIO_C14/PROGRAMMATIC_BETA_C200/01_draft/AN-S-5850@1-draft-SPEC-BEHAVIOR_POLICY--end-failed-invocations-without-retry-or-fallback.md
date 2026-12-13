---
atom_family: SPEC
atom_id: AN-S-5850
container:
  component: C200
tier: 2
context:
  template: behavior_policy
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-13T16:08:09.533762+00:00'
---

## Summary

End failed invocations without retry or fallback

## Purpose

On a reported failure or unknown outcome, terminate the invocation and
report it. A later attempt requires a separately initiated request.
Retaining the already-served Model leaves the failed invocation failed.

## Formal Policy

```lean
import Policies.NoAutomaticRetry

#check @FormalSpec.Graph.failure_does_not_continue
```
