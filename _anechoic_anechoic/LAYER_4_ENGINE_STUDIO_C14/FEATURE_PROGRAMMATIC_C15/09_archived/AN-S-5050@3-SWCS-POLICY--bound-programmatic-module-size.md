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
  status: "archived"
  version: 3
  updated_at: '2026-11-29T09:23:25.908805+00:00'
---

## Summary

Bound PROGRAMMATIC Module size

## Semantics

The bound limits authored Python, JavaScript, and TypeScript Modules in
PROGRAMMATIC, including tests. Count each Svelte file as one Module.
Measure the source file as stored, including whitespace and line
endings. The limit is 6 KiB (6,144 bytes).

## Claim

### Formal Claim

```lean
namespace ProgrammaticModuleBounds

def conforms (moduleBytes : Nat) : Bool :=
  decide (moduleBytes ≤ 6144)

end ProgrammaticModuleBounds
```
