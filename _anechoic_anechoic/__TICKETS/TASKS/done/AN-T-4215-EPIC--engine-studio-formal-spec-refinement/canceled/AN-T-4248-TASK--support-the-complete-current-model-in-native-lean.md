---
atom_family: TKT
atom_id: AN-T-4248
container:
  atom: AN-T-4215
priority: 2
context:
  template: task
  label: Task
state:
  status: canceled
  version: 1
  updated_at: '2026-12-04T00:08:38.861454+00:00'
---
## Summary

Support the complete Current Model in native Lean

## Work

Carry the full admitted Current Model into native Lean under AN-T-4238. Pin the exact Model generation, governing declaration revisions, compiler output and source inventory. Keep the 20-statement target and 25-statement cap per authored formal Atom. Cite AN-S-3118@10, AN-S-3119@8, and AN-S-3175@8 for the first property and Relation controls.

- Preserve Nodes, inheritance, Forms, Roles, status domains, Axes, identity, carrier placement, and exact Model and instance references.
- Resolve each Property's bearer and qualified path. Preserve named and recursive dependent Properties. Check Property occurrence cardinality, direct value cardinality, dependent Property cardinality and dependent value cardinality independently. Preserve omitted bounds, value formats, explicit nulls, defaults, fixed values and explicit selections.
- Resolve `header.relations.X` through the exact writable Relation names in the admitted Model. Preserve source and target domains, aliases and direction, endpoint cardinalities, forbidden status pairs, acyclicity, and derived Relation rules. Keep inverse and derived-only names out of authored Headers.
- Preserve ordered dependents, scoped constraints, population uniqueness, functional dependencies, immutability and executable Model checks. Report a missing or unsupported rule as unverified with its exact source.

## Done when

Every active Model declaration and executable check has an exact Lean binding and parity evidence. Compare accepted and refused witness Atoms against the pinned Current validator, including separate cardinality failures and invalid Relation names. Verify the generated Runtime Model projection and the Entry Manifest controls. Keep the C115 adoption and existing Stage 2 gates in force.

## Progress

The first executable Header slice is in the AN-T-4215 worklog. It checks the retained Current Model descriptor, distinguishes writable Relations from inverse and derived-only names, and emits modeled controls. Full equivalence and actual Runtime conformance remain open.