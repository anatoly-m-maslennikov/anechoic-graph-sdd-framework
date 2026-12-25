---
atom_family: SPEC
atom_id: AN-S-5915
container:
  component: C200
tier: 2
context:
  template: behavior_trait
  viewpoint: SWE
state:
  status: active
  version: 1
  updated_at: '2026-12-23T18:44:55Z'
---

## Summary

Run a task process to completion

## Claim

Apply only to a separately launched process, not to a call or a Component
running inside another process. A task process runs one assigned invocation,
reports its outcome, then exits. It does not advertise resident readiness
or accept a second invocation. A lost reply or unexpected exit does not
prove settlement of external effects; the supervisor preserves uncertainty.

## Formal Claim

```lean
import FormalSpecBackend

namespace FormalSpec.Api.ProcessLifecycle

inductive Role where
  | task | residentRequest | residentEventSource
  deriving DecidableEq, Repr

def Role.key : Role → String
  | .task => "task"
  | .residentRequest => "resident_request"
  | .residentEventSource => "resident_event_source"

inductive Phase where
  | starting | ready | stopping | reported | exited
  deriving DecidableEq, Repr

inductive Event where
  | confirmReady | request | observe | reportOutcome | beginStop | confirmExit
  deriving DecidableEq, Repr

def taskStep : Phase → Event → Option Phase
  | .starting, .reportOutcome => some .reported
  | .reported, .confirmExit => some .exited
  | _, _ => none

#guard taskStep .starting .confirmReady == none &&
  taskStep .starting .reportOutcome == some .reported &&
  taskStep .reported .confirmExit == some .exited &&
  taskStep .exited .request == none

end FormalSpec.Api.ProcessLifecycle
```
