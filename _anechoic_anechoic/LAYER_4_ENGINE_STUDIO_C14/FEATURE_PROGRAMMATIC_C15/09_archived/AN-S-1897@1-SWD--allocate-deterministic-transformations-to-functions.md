---
atom_family: SPEC
atom_id: AN-S-1897
container:
  component: C15
tier: 3
context:
  viewpoint: SWD
state:
  status: archived
  version: 1
  updated_at: '2026-10-21T23:29:13+00:00'
---
## Summary

Allocate deterministic transformations to functions

# Summary

Allocate deterministic transformations to functions

use a side-effect-free function as the default unit of PROGRAMMATIC behavior.
implement one deterministic transformation as a function **when** its result
follows **only** from its declared inputs **and** the responsibility needs no identity
across calls.

## Details

Candidate source: [CA-M-157@12](archive/CA-M-157-PROGRAMMATIC-CORE-METHOD--allocate-deterministic-transformations-to-functions@12.md)

## Applicable when

apply **when** Tools, App backend services, **or** MCP components parse, classify,
validate, plan, project, format, **or** **otherwise** transform explicit input into a
result.

## Procedure

- use a function **unless** the responsibility **must** own mutable state, an
   invariant across calls, a resource, a lifecycle, **or** a replaceable adapter.
- give the function a specific, intention-revealing verb phrase that states
   its one responsibility; prefer clarity over brevity **and** split a function
   whose accurate name requires multiple responsibilities.
- state the function's input, result, **and** failure values explicitly.
- do **not** mutate inputs **or** shared state, perform I/O **or** logging export, **or** read
   the filesystem, process, clock, environment, network, persistence, **or**
   randomness.
- pass **every** required observation **and** setting as explicit input rather than
   obtaining them implicitly.
- group related functions **in** a specifically named module; do **not** create a
   class **only** **to** provide a namespace.

## Outcome

behavior is locally readable, reproducible from declared input, **and** free of
observable side effects. it can be reused, checked, **or** extended **without**
constructing component lifecycle state.

## Failure or stop

stop treating the unit as a deterministic transformation **when** it applies an
external effect. a bounded one-shot effect **may** remain a function under
CA-M-425; allocate an object **only** **when** identity across calls **or** owned state,
invariant, resource, lifecycle, **or** adapter behavior is required.

## Sources

- [Python Functional Programming HOWTO](https://docs.python.org/3.14/howto/functional.html)
- [PEP 8 — Style Guide for Python Code](https://peps.python.org/pep-0008/)
- [CA-A-053 — Reconcile shared PROGRAMMATIC policy decisions](../02_analysis/CA-A-053-PROGRAMMATIC-ANALYSIS_RPRT--reconcile-shared-programmatic-policy-decisions.md)
