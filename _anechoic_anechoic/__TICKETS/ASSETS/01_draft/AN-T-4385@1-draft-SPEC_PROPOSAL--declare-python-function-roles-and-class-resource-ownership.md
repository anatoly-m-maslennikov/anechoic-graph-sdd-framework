---
atom_family: TKT
atom_id: AN-T-4385
container:
  component: C00
priority: 2
context:
  template: spec_proposal
state:
  status: draft
  version: 1
  updated_at: '2026-12-08T13:22:28.495005+00:00'
---

## Summary

Declare Python function roles and class resource ownership

## Proposed Spec

### Spec endpoints and bindings

Name each operation or class endpoint in the Spec. Bind the endpoint to
its Python definition with the same name. For example, the Spec endpoint
`read__atom` binds to the implementation function `read__atom`.
Apply these naming rules to bound endpoints. Resolve re-exports to the
original definition and check it once.

### Function prefixes

Use one leading prefix for an operation endpoint with a declared primary
role. The Contract declares the full effects, including effects through
calls and aliases.

| Prefix | Meaning | Formal criterion |
| --- | --- | --- |
| `read__` | Get a value from a declared source. May decode it. | Reads only granted sources and performs no domain writes. |
| `validate__` | Check supplied inputs against rules. | Returns a verdict or diagnostics and performs no domain writes. |
| `build__` | Construct a value from supplied inputs. | Returns a new value and performs no domain writes. Renderings, projection rows, and plans are values. Local scratch state is allowed. |
| `write__` | Change a declared target. | Each write matches a granted target and operation. Success satisfies the declared write condition. Files, tables, and channels are targets. |
| `execute__` | Invoke a callable supplied as a parameter. | Invokes the supplied callable. Its effects, including writes, must fit the executor's grants. |

Preserve each read-only input and every object reachable from it. Check writes
through aliases even if the original value is restored before return.

### Class suffixes

Derive a class endpoint's operation roles from its declared method endpoints.
Declare ownership separately for each resource held by an instance. A Spec
class endpoint named `ProcessFence__owner` binds to the Python class
`ProcessFence__owner`.

| Suffix | Meaning | Formal criterion |
| --- | --- | --- |
| `__owner` | The instance owns the declared resource. | It acquires the resource or receives an explicit transfer. It releases or transfers it when responsibility ends, including constructor failure where applicable. |
| `__borrower` | The instance holds a granted reference. | It stays within the read or write grant, retains the reference only for the granted lifetime, and neither releases nor transfers ownership. |

Use a suffix when the declared resources share one ownership role. Give
mixed-ownership classes a name based on their responsibility and declare
each resource's role. An alias preserves the resource's ownership. Singleton
cardinality is a separate constraint on instances in a declared scope.

### Diagnostics

The shared operation decorator may write to the declared technical
diagnostics channel. Record that write in the effect trace and check it
against the channel grant. Exclude it from the function's primary role.
For example, `read__atom` remains a reader when its failure decorator
logs an error. The shared sink chooses stderr or another destination.
The diagnostics grant permits no writes to domain targets.

### Static verification

Resolve each Spec binding to its Python definition. Verify that the names
match, then use the AST and Realization Graph to check the declared role,
effects, and ownership against the implementation and modeled APIs. Report
a name mismatch or forbidden effect as a violation. Report a relevant
unresolved binding, call, target, or transfer as unverified.
