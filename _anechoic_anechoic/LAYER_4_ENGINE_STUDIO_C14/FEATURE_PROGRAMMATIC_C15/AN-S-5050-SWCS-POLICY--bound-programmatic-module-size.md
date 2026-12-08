---
atom_family: SPEC
atom_id: AN-S-5050
concern:
  subject: Module
  path: Model/Graph/Node//Artifact//SSOT//Realization/Content Artifacts
  relation: is_contained_by
container:
  component: C15
tier: 0
context:
  template: POLICY
  viewpoint: SWD/SWCS
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5046
state:
  status: "active"
  version: 4
  updated_at: "2026-11-30T17:13:59.477562+00:00"
---

## Summary

Bound PROGRAMMATIC Module size

## Semantics

The bound limits authored Python, JavaScript, and TypeScript Modules in
PROGRAMMATIC, including tests. Count each Svelte file as one Module.
Count Statements in the whole Module, including declarations and the
bodies of nested functions and methods. Count each Statement once.
Ignore Python documentation strings and web blocks and empty statements.
Apply the limit of 150 Statements.

## Claim

### Formal Claim

```lean
namespace ProgrammaticModuleBounds

def conforms (moduleStatements : Nat) : Bool :=
  decide (moduleStatements ≤ 150)

end ProgrammaticModuleBounds
```
