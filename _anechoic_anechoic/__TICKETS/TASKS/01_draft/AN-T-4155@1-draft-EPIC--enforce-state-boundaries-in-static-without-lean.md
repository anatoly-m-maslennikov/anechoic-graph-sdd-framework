---
atom_family: TKT
atom_id: AN-T-4155
container:
  component: C14
priority: 2
context:
  template: task
  label: Epic
state:
  status: draft
  version: 1
  updated_at: '2026-11-30T12:16:24.882195+00:00'
---

## Summary

Enforce state boundaries in Static without Lean

## Objective

Check whether code retains mutable state, and whether that state
stays private to its declared owner or is shared across a boundary.

## Refactoring 2 alignment

Follow the Stage 1 Runtime owners and named call contracts in
AN-T-4149. Reuse the Realization Graph and Call Graph from AN-T-4140
through the existing Runtime contract. Read the admitted Manifest
for ownership and grants. C30 adapters belong to their declared
Runtime owners.

## Work

1. Specify and bind a Policy to the exact Static check that enforces it.
   Reuse `boundaries.state` with `pure`, `local`, and named channel
   grants `r`, `w`, and `rw`.
2. Extract reads, writes, and escaping references from the AST. Resolve
   module-level state without needing an import or a `global` statement.
   Follow supported aliases, arguments, returns, and resolved calls.
   Check purity separately from retained state, including caller-owned
   mutation, I/O, clock, and randomness.
3. Run the checks in the Static suite without Lean. Report the source
   line, owner or channel, and access. Keep unsupported or dynamic
   access unresolved and distinguish it from a verified pass.

## Definition of Done

- Temporary mutable objects and pure reducers pass. A pure caller
  reading or mutating a persistent cache through a resolved call fails.
- An adapter may update its own private cache. An outside caller
  accessing that cache directly or receiving the same mutable object
  is reported. A read-only grant permits reads and rejects writes.
- The Static gate runs with Lean absent and consumes graph evidence
  without importing another Runtime's implementation.
