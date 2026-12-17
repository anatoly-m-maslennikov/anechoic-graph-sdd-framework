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
Engine Runtime queues this Endpoint from C211's committed change list.
Read the staged generation, published Model, resolved Templates, and
the installed table and prior rows from the same Project database.
Use Runtime's last confirmed C217 receipt for that database to
establish staging continuity.

For a contiguous staging delta on the same Model, start with every
changed path and both sides of each rename. Include affected revisions
and the dependents of old and new relations and validation rules.
Read the old and new projection inputs for that complete affected set.
Rows outside that set keep their current values. Remove old keys when
a carrier is removed, changes identity, or stops passing validation.

After a Model change, compare the installed DuckDB definition with the
generated physical table definition. A change in columns, types, or
constraints requires full projection from the retained staging
generation. Normalize observed catalog metadata to the same definition.
If the same Model basis disagrees with the installed definition,
report a snapshot error. An unchanged definition evaluates all
retained staged Atoms under the new Model. With no previous Runtime
receipt or a gap in staging generations, reconcile the complete
retained generation in place if the definition agrees. Confirm absence before the first
installation. If an earlier commit has an unknown outcome, Runtime
holds the next dispatch until settlement.

Use the previous publication's canonical Atom values, parsed rows and
issues to select changed paths. Apply set-based deletes and one bound
INSERT BY NAME batch for those paths. Keep the Current formal hash
view installed on in-place writes. Commit the data and any required
table and view definitions in one DB Adapter transaction. Runtime
serializes C217 writers and uses the first confirmed commit for
Backend readiness.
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
