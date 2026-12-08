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
  status: "active"
  version: 6
  updated_at: "2026-11-30T17:18:53.260011+00:00"
---

## Summary

Bound PROGRAMMATIC Unit size

## Semantics

The bound limits function and method scope in authored Python, JavaScript,
and TypeScript Modules in PROGRAMMATIC, including tests. Count Statements
throughout each body. Measure nested functions and methods separately.
Count explicit parameters, including optional, keyword-only, and
variadic parameters. Exclude the method receiver.

## Claim

### Formal Claim

```lean
namespace ProgrammaticUnitBounds

def conforms (unitStatements nestingDepth parameters : Nat) : Bool :=
  decide (unitStatements ≤ 25 ∧ nestingDepth ≤ 4 ∧ parameters ≤ 5)

end ProgrammaticUnitBounds
```

### Prose Claim

#### Control-flow nesting

Measure control-flow depth in each function and method's syntax tree.
Count conditional, loop, try, and match or switch statements. Count each
if/elif/else or if/else-if/else chain as one level. Measure nested
functions and methods independently. Use the locked frontend parser
for web functions, including Svelte scripts.
