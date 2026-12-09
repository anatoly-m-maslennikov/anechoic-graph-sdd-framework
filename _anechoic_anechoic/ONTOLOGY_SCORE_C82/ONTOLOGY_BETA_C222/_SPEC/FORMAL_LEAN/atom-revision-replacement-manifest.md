## Summary

Atom Revision Replacement

## Meaning

Promotion archives other live revisions with the same ID and exact linked revisions.
The promoted revision records the replacement links.

## Formal Manifest

```lean
def exact_revision_ref (revision : AtomRevision) : String × Nat :=
  (revision.atom_id, revision.version)

def replacement_archival_targets (edge : LifecycleTransition) (promoted : AtomRevision)
    (links : List (String × Nat)) (revisions : List AtomRevision) : List (String × Nat) :=
  if edge.effect != .promote then [] else
    (revisions.filterMap fun revision =>
      let ref := exact_revision_ref revision
      if ref != exact_revision_ref promoted && revision.status != "archived" &&
          (revision.atom_id == promoted.atom_id || links.contains ref) then some ref else none).eraseDups

def replacement_links_after_promotion (existing archival_targets : List (String × Nat)) :
    List (String × Nat) :=
  existing ++ archival_targets.filter (fun target => !existing.contains target)
```
