---
Atom Family: SPEC
Atom ID: AN-S-5479
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C235
  IS_REPLACEMENT_FOR:
  - AN-S-5479@4
  - AN-S-5479@3
  - AN-S-5479@1
  - AN-S-5479@2
State:
  Status: active
  Version: 5
---

## Summary

Atom Revision Replacement

## Meaning

A transition with replacement archival archives other live revisions with the same ID and exact linked revisions.
Each named predecessor must resolve to one revision. The transitioned revision keeps its links.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_declaration_atom_revision_identity_population_constraint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.model_declaration_lifecycle_declaration_base_types
namespace Anechoic.Model
open Anechoic.RelationModel

def exact_revision_ref (revision : AtomRevision) : String × Nat :=
  (revision.atom_id, revision.version)

def replacement_archival_targets (edge : LifecycleTransition) (revision : AtomRevision)
    (links : List (String × Nat)) (revisions : List AtomRevision) : Except String (List (String × Nat)) := do
  if !edge.archive_replaced_revisions then return []
  let candidate := exact_revision_ref revision
  if links.contains candidate then throw "A revision cannot replace itself"
  let relevant := revisions.filter fun candidate_revision =>
    candidate_revision.atom_id == revision.atom_id || links.contains (exact_revision_ref candidate_revision)
  let references := relevant.map exact_revision_ref
  for ref in links do
    unless references.contains ref do
      throw s!"Missing replacement revision {ref.1}@{ref.2}"
  unless references.Nodup do throw "Ambiguous replacement revision"
  return relevant.filterMap fun revision =>
    let ref := exact_revision_ref revision
    if ref == candidate || revision.status == "archived" then none else some ref

def replacement_links_after_transition (existing archival_targets : List (String × Nat)) :
    List (String × Nat) :=
  existing ++ archival_targets.filter (fun target => !existing.contains target)

end Anechoic.Model
```
