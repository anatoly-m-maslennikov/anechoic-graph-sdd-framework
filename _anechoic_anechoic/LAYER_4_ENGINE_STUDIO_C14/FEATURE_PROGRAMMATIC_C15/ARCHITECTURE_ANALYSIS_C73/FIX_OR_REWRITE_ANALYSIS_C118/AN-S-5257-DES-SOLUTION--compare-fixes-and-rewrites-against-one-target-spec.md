---
atom_family: SPEC
atom_id: AN-S-5257
container:
  component: C118
tier: 0
context:
  template: solution
  viewpoint: DES
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:22:28.495005+00:00'
---

## Summary

Compare fixes and rewrites against one target Spec

## Claim

### Prose Claim

Compare reviewed obligations by stable key. Report keep, change, add, and
remove. Use Formal Spec and prose Spec as inputs to that review. Include
observable code behavior that may affect callers or stored state. Flag
unmapped behavior that could change the decision.

Read captured Realization Graph facts for the target scope. Count code
modules, Code Units, inbound callers, outbound imports and linked Test
Packages. List exact Spec bindings. Report unresolved outbound imports and
unreadable and unparseable sources separately. Call counts cover resolved static calls.
A linked Test Package gives ownership evidence. Use verified cases for
behavior coverage.

Render a compact map from resolved calls entering the measured implementation and representative
Code Units. Group by directory, show callers' entry points first, and cap
the result at 2,000 characters. The full counts precede truncation.

For each plan, sum the low and high engineering minutes for code, caller
changes, state, test authoring, and verification. Use the same target
obligations and required gates. Return unresolved when a material behavior
or estimate is open. Recommend rewrite when it is feasible and its high
cost is below the low cost of a feasible fix. Use the sole feasible plan
when the other is ruled out. Otherwise prefer a feasible fix.
