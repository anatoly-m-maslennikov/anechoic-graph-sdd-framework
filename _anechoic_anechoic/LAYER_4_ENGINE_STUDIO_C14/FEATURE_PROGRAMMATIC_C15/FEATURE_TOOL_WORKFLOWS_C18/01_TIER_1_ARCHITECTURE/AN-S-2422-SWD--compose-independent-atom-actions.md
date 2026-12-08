---
atom_family: SPEC
atom_id: AN-S-2422
container:
  component: C18
tier: 1
context:
  viewpoint: SWD
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-2422@12
state:
  status: active
  version: 13
  updated_at: '2026-12-03T17:42:14.918975+00:00'
---

## Summary

Compose independent Atom Actions

## Claim

### Formal Claim

```lean
namespace C18Revision

inductive Scope where
  | native | legacySealed
  deriving DecidableEq

structure RevisionEffect where
  beforeVersion : Nat
  afterVersion : Nat
  carrierChanged : Bool
  metadataChanged : Bool
  historyChanged : Bool
  explicitTarget : Bool
  exactSourceBound : Bool
  sourceRulesSatisfied : Bool
  changeClassBound : Bool
  previewSatisfied : Bool
  permissionBound : Bool
  governingRuleSatisfied : Bool
  deriving DecidableEq

def legacyVersion (effect : RevisionEffect) : Bool :=
  !effect.carrierChanged || effect.afterVersion == effect.beforeVersion + 1

def validRevision (scope : Scope) (effect : RevisionEffect) : Bool :=
  effect.explicitTarget && effect.exactSourceBound && effect.sourceRulesSatisfied &&
    effect.changeClassBound && effect.previewSatisfied && effect.permissionBound &&
    effect.governingRuleSatisfied &&
    (if effect.carrierChanged then effect.metadataChanged else
      effect.afterVersion == effect.beforeVersion && !effect.metadataChanged && !effect.historyChanged) &&
    (match scope with
      | .native => true
      | .legacySealed => legacyVersion effect)

end C18Revision
```

### References

- AN-S-2481@26
- AN-S-4884@2
- AN-S-1604
- AN-S-2517@53

## Semantics

The Workflow composes separate outcomes. The Action applies the
bound lifecycle rules for the selected carrier.
