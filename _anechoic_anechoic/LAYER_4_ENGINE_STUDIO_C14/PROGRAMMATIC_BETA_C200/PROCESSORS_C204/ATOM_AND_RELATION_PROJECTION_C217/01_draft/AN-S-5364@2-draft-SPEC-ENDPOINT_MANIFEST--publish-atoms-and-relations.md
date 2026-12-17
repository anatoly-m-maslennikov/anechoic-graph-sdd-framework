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

Validate staged Atoms against the applicable Model. Publish one row per
Atom revision in `atom_processor.mrt_atoms`, including its relations and
derived fields.

Derived file name, file path and Relation values use their flattened
Model column names. Keep the authored Relation object and parsed edges
in the intermediate tables.

Published Atom schema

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
/-
Accept the matching C211 staging commit and the projection request
for its Project, Model and manifest. Return a publication receipt
only after the generated table, Current formal hash view, and all
projection rows commit on that database.
-/

def entryContract (binding : FormalSpec.Api.IpcBinding) := Anechoic.AtomPublication.contract binding
```

## Solution

```lean
/-
Startup

Engine Runtime calls `publish_atoms_and_relations` with the committed staging
batch. The worker reads the retained snapshot for that exact C211 commit
and the committed Model on the same Project database. It maps authored
headings through each resolved Template before writing the canonical
Atom columns and formal section hash inputs. Generate the table definition
from the compiled column list. Bind the batch of flat Atom rows and the
Model-derived JSON types to the fixed DuckDB INSERT BY NAME statement.
Use the same canonical paths at every Model-supported depth. Submit the table
definition, row insert, and Current formal hash view in one DB Adapter
transaction. On bootstrap, Runtime uses the receipt for Backend readiness.
-/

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
    (read_snapshot reader ports input trace).and_then fun snapshot =>
      (project_atoms ports snapshot trace).and_then fun rows =>
        commit_projection database ports snapshot rows trace
  else .failure (.invalid_input "Expected the committed staging basis and matching Project database")
```
