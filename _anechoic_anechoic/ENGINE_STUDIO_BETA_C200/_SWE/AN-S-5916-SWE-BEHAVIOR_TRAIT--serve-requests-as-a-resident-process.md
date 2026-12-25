---
atom_family: SPEC
atom_id: AN-S-5916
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

Serve requests as a resident process

## Claim

A separately launched resident request process confirms startup readiness
before accepting requests. It remains available between requests; settling
one request does not end the process. On an admitted stop, cease accepting
new work and confirm process exit before reporting stopped. Startup failure
or unexpected exit cannot be reported as Ready. Process readiness does not
imply that every dependency or Project is Ready.

## Formal Claim

```lean
import BehaviorTraits.run_a_task_process_to_completion

namespace FormalSpec.Api.ProcessLifecycle

def residentStep (trigger : Event) : Phase → Event → Option Phase
  | .starting, .confirmReady => some .ready
  | .starting, .beginStop | .ready, .beginStop => some .stopping
  | .stopping, .confirmExit => some .exited
  | .ready, event => if event == trigger then some .ready else none
  | _, _ => none

def requestStep := residentStep .request

#guard requestStep .starting .request == none &&
  requestStep .starting .confirmReady == some .ready &&
  requestStep .ready .request == some .ready &&
  requestStep .ready .observe == none &&
  requestStep .ready .beginStop == some .stopping &&
  requestStep .stopping .request == none &&
  requestStep .stopping .confirmExit == some .exited &&
  requestStep .exited .confirmReady == none

end FormalSpec.Api.ProcessLifecycle
```
