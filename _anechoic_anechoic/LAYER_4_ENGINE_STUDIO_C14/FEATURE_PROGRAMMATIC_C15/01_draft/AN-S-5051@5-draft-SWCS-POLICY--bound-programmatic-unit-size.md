---
atom_family: SPEC
atom_id: AN-S-5051
concern:
  subject: '(.Form in (function, method))'
  path: Model/Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module/Unit
  relation: is_narrower_than
container:
  component: C15
tier: 0
context:
  template: POLICY
  viewpoint: SWD/SWCS
state:
  status: draft
  version: 5
  updated_at: '2026-11-29T09:23:25.908805+00:00'
---

## Summary

Bound PROGRAMMATIC Unit size

## Semantics

The bound limits function and method scope in authored Python, JavaScript,
and TypeScript Modules in PROGRAMMATIC, including tests. The `unitLines`
input counts nonblank lines.

## Claim

### Formal Claim

```lean
namespace ProgrammaticUnitBounds

def conforms (unitLines nestingDepth : Nat) : Bool :=
  decide (unitLines ≤ 45 ∧ nestingDepth ≤ 3)

end ProgrammaticUnitBounds
```

### Prose Claim

#### Control-flow nesting

The maximum is three levels per function or method, including tests.
Apply the limit without exceptions.

Measure control-flow depth in each function and method's syntax tree.
Count conditional, loop, try, and match or switch statements. Count each
if/elif/else or if/else-if/else chain as one level. Measure nested
functions and methods independently. Use the locked frontend parser
for web functions, including Svelte scripts.
