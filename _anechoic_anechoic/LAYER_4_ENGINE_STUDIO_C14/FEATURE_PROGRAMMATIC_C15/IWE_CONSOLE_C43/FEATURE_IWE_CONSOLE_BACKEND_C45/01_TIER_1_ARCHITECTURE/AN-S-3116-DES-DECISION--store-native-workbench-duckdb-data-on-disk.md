---
atom_family: SPEC
atom_id: AN-S-3116
concern:
  subject: "Projection"
  path: "Model/Graph/Node//Artifact//Derived"
  relation: "is_narrower_than"
container:
  component: C45
tier: 1
context:
  template: DECISION
  viewpoint: DES
state:
  status: active
  version: 4
  updated_at: "2026-11-27T17:35:01.150345+00:00"
---
## Summary

Store native Workbench DuckDB data on disk

## Claim

### Prose Claim

- Use one Project-local DuckDB file and the existing serialized owner.
- Keep the database and spill files in Workbench runtime state.
- Keep Project sources and the Journal authoritative for their facts.
- Validate retained data before serving queries.
- Reuse valid parsed imports and reconcile changes made while Workbench was stopped.
- Store live results in the database. Apply AN-S-1363 to result retention and disposal.
- Apply AN-S-1940 and AN-S-3156 to on-demand rebuild.
- Apply AN-S-1363 to publishing replacement result IDs with View bindings and pins.
- Report rebuild failures to stderr and the requesting HTTP or MCP client.
- Roll back failed SQL writes.
- Require an explicit restart if a failure may have invalidated graph registration.
- Make a second writer exit with an explicit lock error.

### Formal Claim

For one HTTP rebuild SQL failure before publication, `diagnostic` is a stderr
report identifying the failed rebuild operation. `clientError` is the terminal
response to the requesting client.

```lean
namespace WorkbenchRebuildFailure

inductive Event where
  | failed | diagnostic | published | clientError | clientSuccess
  deriving DecidableEq

def afterFailure : Bool → List Event → Bool
  | _, [] => false
  | _, .diagnostic :: rest => afterFailure true rest
  | seen, [.clientError] => seen
  | seen, .failed :: rest => afterFailure seen rest
  | _, _ => false

def conforms : List Event → Bool
  | [] => false
  | .failed :: rest => afterFailure false rest
  | _ :: rest => conforms rest

example : conforms [.failed, .diagnostic, .clientError] = true := by decide
example : conforms [.failed, .diagnostic, .diagnostic, .clientError] = true := by decide
example : conforms [.failed, .clientError] = false := by decide
example : conforms [.failed, .published, .diagnostic, .clientError] = false := by decide
example : conforms [.failed, .diagnostic, .clientSuccess] = false := by decide
example : conforms [.failed, .diagnostic, .clientError, .published] = false := by decide

end WorkbenchRebuildFailure
```
