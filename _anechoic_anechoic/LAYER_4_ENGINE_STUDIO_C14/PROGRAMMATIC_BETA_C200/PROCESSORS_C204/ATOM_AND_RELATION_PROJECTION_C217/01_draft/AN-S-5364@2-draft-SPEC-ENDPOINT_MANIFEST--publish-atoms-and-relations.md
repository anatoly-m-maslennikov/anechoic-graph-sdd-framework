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
only after the matching Atom rows, parsed relations, issues, and any
required table and view definitions commit on that database.
-/

def entryContract (binding : FormalSpec.Api.IpcBinding) := Anechoic.AtomPublication.contract binding
```

## Solution

```lean
/-
Engine Runtime queues C217 from the C211 staging commit. Read Model
and Template metadata, the installed table definition, and prior
publication receipts. The SQL compiler lowers the complete applicable
Model to one transaction plan. Keep carrier rows, intermediate rows,
diagnostics, and projected rows inside DuckDB.

In the writing transaction, bind the exact C211 attempt and committed
generation in stg_ops_load_attempts. Resolve its visible row versions
through the connection-local view c217_staged_atoms. Check the Model
and Templates before applying changes. If the generation is missing
or released, fail the transaction. C211 capture and staging preparation
can overlap C217 preparation. The DB Server runs their RW transactions
in order on the shared connection. C217 can use the retained earlier
generation after a newer C211 transaction has committed.
Refuse preparation when any required rule lowering is unavailable.

STG supplies affected carriers. INT normalizes Template headings,
validates Model rules, resolves typed references, and derives Relations
and Properties. Use both old and new keys and expand to dependent Atoms.
INT prepares changed accepted rows and rejected candidates with their
source paths. Publish from INT with INSERT BY NAME and use RETURNING
paths to correlate rejected candidates to diagnostics. Accepted
unchanged rows and intentional removals settle without an insert.
An admitted Atom may also have a diagnostic for a rejected Relation
when the governing rule permits that disposition. An unexplained
missing insert fails the transaction.

Compare the generated physical definition with the installed one.
Install it when absent. Replace it only when the Model changes the
physical definition. A Model update with the same layout or a gap in
staging continuity evaluates the complete retained generation and
applies row differences. A contiguous delta keeps the table and
updates only affected rows. SQL failure preserves the previous
projection. Runtime holds unknown commit outcomes until settlement.
A confirmed foreground commit supplies the Backend readiness basis.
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
    (read_basis reader ports input trace).and_then fun basis =>
      (prepare_projection ports input basis trace).and_then fun plan =>
        commit_projection database ports input.request plan trace
  else .failure (.invalid_input "Expected the committed staging basis and matching Project database")
```
