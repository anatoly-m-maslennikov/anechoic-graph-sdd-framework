---
atom_family: SPEC
atom_id: AN-S-5364
container:
  component: C217
tier: 2
context:
  template: endpoint_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---

## Summary

publish_atoms_and_relations

## Purpose

Project staged Atoms in DuckDB through INT to MRT. Validate each admitted
carrier and derive fields and Relations from the applicable Model. Include
dependents of old and new keys. Keep accepted Atoms with Relation warnings
where the Model allows it. Require SQL and Lean Model validation to agree.

## Identity

```lean
import C217

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Foreground Anechoic.AtomPublication
open Anechoic.LocalDatabase (Connection)

def entryIdentity : EntryIdentity := ⟨.atomProjection, "publish_atoms_and_relations", .endpoint⟩
```

## Contract

```lean
def entryContract (binding : FormalSpec.Api.IpcBinding) := Anechoic.AtomPublication.contract binding
```

## Solution

```lean
namespace publish_atoms_and_relations

@[imports] def imports : FormalSpec.SolutionImports :=
  [.db_adapter .ro, .db_adapter .rw]

end publish_atoms_and_relations

example : publish_atoms_and_relations.imports.within Anechoic.AtomPublication.access = true := by decide

@[solution_function]
def publish_atoms_and_relations (database : ProjectDatabase) (reader : Connection .ro)
    (ports : ProjectionPorts) (trace : String) (input : ProjectionInput) :
    PipelineReply ProjectionCommit :=
  if admits_projection database reader input then
    (read_basis reader ports input trace).and_then fun basis =>
      (prepare_projection ports input basis trace).and_then fun plan =>
        commit_projection database ports input.request plan trace
  else .failure (.invalid_input "Expected the committed staging basis and matching Project database")
```
