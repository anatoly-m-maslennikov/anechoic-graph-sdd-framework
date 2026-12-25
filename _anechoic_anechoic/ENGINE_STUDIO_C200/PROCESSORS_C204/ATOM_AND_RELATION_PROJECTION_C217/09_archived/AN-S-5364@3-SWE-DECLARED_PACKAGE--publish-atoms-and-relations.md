---
atom_family: SPEC
atom_id: AN-S-5364
container:
  component: C217
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: archived
  version: 3
  updated_at: '2026-12-22T22:57:16Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5364@2
---

## Summary

publish_atoms_and_relations

## Purpose

Publish the validated Atom projection from staged carriers in DuckDB.

For the first live slice, read the Canonical Model and bootstrap Templates
installed from the verified image payload. Consume the exact retained C211
foreground staging generation and its receipt. A newer staging commit does
not substitute for that generation. In one C217 transaction, recheck the
installed Model and Template basis and retained staging attempt, validate
carriers, and publish parsed Atoms, Relations, issues, `mrt_atoms`, and
`mrt_current_hashes`. The published active Model Manifests are the inputs to
a later C213 applicable Project Model build. This endpoint does not run
Canon builders itself.

The first live slice supports only the bootstrap `decision` and
`model_declaration` templates and the fixtures' direct component containment
(`IS_CONTAINED_BY`). Validate the admitted header and required sections against
the installed basis, and resolve containment against a pinned fixture
component identity. Preserve a Model Declaration's authored `Formal
Declaration` section for C213; C217 does not execute it. A supported rule's
invalid carrier yields a parse issue and is excluded from published Atoms.
An unsupported applicable rule blocks publication and readiness; do not
publish partial results as success. The synthetic preparation-row fixture
does not establish live validation.

Use C217's separately issued read and write authorities on the same selected
Project database as C211. Correlate the staging receipt to the issued C211
writer and the `<jobId>/projection` receipt to the issued C217 writer. A
known refusal is not a publication. Unknown settlement is not retried even
if the published table can be read back.

## Formal Identity

```lean
import C217

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Foreground Anechoic.AtomPublication
open Anechoic.LocalDatabase (Connection)

def endpoint_identity : EndpointIdentity := ⟨.atomProjection, "publish_atoms_and_relations", some .background⟩
def endpoint_id : String := "EP28"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.AtomPublication.access
```

## Formal Contract

```lean
def publish_atoms_and_relations (binding : FormalSpec.Api.IpcBinding) : FormalSpec.Api.IpcContract access := Anechoic.AtomPublication.contract binding
```

## Formal Solution

```lean
def publication_evidence := Anechoic.AtomPublication.agrees_with_model

namespace publish_atoms_and_relations

@[imports] def imports : FormalSpec.SolutionImports :=
  [.db_adapter .ro, .db_adapter .rw]

end publish_atoms_and_relations

example : publish_atoms_and_relations.imports.within Anechoic.AtomPublication.access = true := by decide

@[endpoint]
def publish_atoms_and_relations (database : ProjectDatabase) (reader : Connection .ro)
    (ports : ProjectionPorts) (trace : String) (input : ProjectionInput) :
    PipelineReply ProjectionCommit :=
  if admits_projection database reader input then
    (read_basis reader ports input trace).and_then fun basis =>
      (prepare_projection ports input basis trace).and_then fun plan =>
        commit_projection database ports input.request plan trace
  else .failure (.invalid_input "Expected the committed staging basis and matching Project database")
```
