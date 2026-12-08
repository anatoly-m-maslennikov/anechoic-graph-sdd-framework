---
atom_family: SPEC
atom_id: AN-S-5049
concern:
  subject: IMPORTS
  path: Model/Graph/Relation
  relation: is_narrower_than
container:
  component: C15
tier: 0
context:
  template: POLICY
  viewpoint: SWD/SWCS
state:
  status: "active"
  version: 3
  updated_at: '2026-12-03T21:36:27+00:00'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5049@2
---

## Summary

Require zero PROGRAMMATIC import violations

## Semantics

Imports preserve Package ownership and Component code boundaries. This
Standard covers authored PROGRAMMATIC Python, JavaScript, TypeScript, and
Svelte imports, including tests.

## Claim

### Formal Claim

```lean
namespace ProgrammaticImports

def conforms
    (deniedImports undeclaredBypasses ownershipViolations : Nat) : Bool :=
  deniedImports + undeclaredBypasses + ownershipViolations == 0

end ProgrammaticImports
```

### Prose Claim

Use current source and Component Manifests for the Static import gate.
Allow exact declared entry bypasses. Report unresolved imports separately.
Fail the gate if it cannot check the Component or its source.
