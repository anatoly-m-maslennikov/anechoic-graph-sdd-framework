---
atom_family: SPEC
atom_id: AN-S-3750
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: archived
  version: 10
  updated_at: 2026-10-29 07:17:19 +0400
---
## Summary

Define Entity/Occurrent/Execution/Action Run

# Summary

Define Entity/Occurrent/Execution/Action Run

## Scope

Actual executions of Actions.

## Claim

an Action Run **means** **`=1`** actual execution of **`=1`** Action. it is distinct from the Action definition **and** from records describing the execution.

## Details

Candidate #6 keeps Action definitions and actual Action Runs separate. CA-R-1452 defines the reusable Action. CA-R-853 governs Action Run attribution and authorization, but does not define Action Run itself.

 Action Run already has a governing R constraint in CA-R-853; the missing part is its substantive definition.
