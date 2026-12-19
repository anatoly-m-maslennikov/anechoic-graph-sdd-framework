---
Atom Family: SPEC
Atom ID: AN-S-5721
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5721@4
  - AN-S-5721@3
  - AN-S-5721@2
  - AN-S-5721@1
State:
  Status: active
  Version: 5
---

## Summary

Status Group Declaration

## Meaning

Each Status has one direct group. A subgroup also belongs to its parent group.
Preparation contains Editing and Ready for Activation. Current contains Open and Complete.

## Formal Declaration

```lean
namespace Anechoic.Model

-- AN-S-2125@13
namespace Atom.Header.Revision

inductive StatusGroup where
  | preparation | editing | ready_for_activation | current | open | complete | archived
  deriving DecidableEq, Repr

def StatusGroup.parent : StatusGroup → Option StatusGroup
  | .editing | .ready_for_activation => some .preparation
  | .open | .complete => some .current
  | .preparation | .current | .archived => none

def StatusGroup.is_within (group ancestor : StatusGroup) : Bool :=
  group == ancestor || group.parent == some ancestor

private def StatusGroup.progression_rank : StatusGroup → Nat
  | .preparation | .editing => 0
  | .ready_for_activation => 1
  | .current | .open | .complete => 2
  | .archived => 3

def StatusGroup.allows_move (source target : StatusGroup) : Bool :=
  source.progression_rank < target.progression_rank ||
    (source.is_within .current && target.is_within .current)

end Atom.Header.Revision

end Anechoic.Model
```
