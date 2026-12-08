---
atom_family: SPEC
atom_id: AN-S-2796
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: "archived"
  version: 2
  updated_at: "2026-11-25T23:14:20.844148+00:00"
---
## Summary

Require functional dependencies between Property tuples

## Claim

### Prose Claim

Equal ordered key tuples require equal ordered dependent tuples. An optional condition restricts the selected states.

- Use one explicit Project evaluation context. Resolve the complete relevant state history selected by Kind, including versions and rebuild states, rather than only the latest Current snapshot.
- The context supplies the historical population, Property-value resolution and declared reference-identity bindings. These are evaluation inputs, not new Artifact fields.
- Evaluate an optional condition separately on each candidate historical state before resolving tuple Properties. Relative or selected-Kind Property references in that condition bind to that same state. A false condition excludes the state. An unresolved, invalid or ambiguous condition is an error. Without a condition, use all selected states. Do not select by only the latest state and then include its excluded historical states.
- Bind every tuple Property to the same selected state. Each must resolve to exactly one valid scalar value. Missing, invalid or multiple values are errors; do not skip rows.
- Compare tuple positions in order. Compare scalar values using their declared Format without implicit normalization or coercion. A declared reference compares by its resolved target identity. Missing or ambiguous reference bindings are errors; raw text or Carrier locators are not fallback identities.
- For every pair of selected states, equal keys require equal dependents. Repeated keys with equal dependents are allowed. Different keys may have equal dependents.
- An unresolved or incomplete required history is an error. A known complete empty selection satisfies the constraint.

Functional dependency permits repeated keys with the same dependent tuple.
