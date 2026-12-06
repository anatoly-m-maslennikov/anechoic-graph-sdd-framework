# Header.Relations.IS_BLOCKED_BY

## Meaning

Declare the SSOT IS_BLOCKED_BY Property under Header.Relations.
Each value is a stable Task Atom ID.

## Formal Manifest

```lean
def is_task_atom_id (value : String) : Bool :=
  match value.splitOn "-" with
  | [project_prefix, "T", number] =>
      !project_prefix.isEmpty && project_prefix.toList.all (fun char => 'A' ≤ char && char ≤ 'Z') &&
      !number.isEmpty && number.toList.all (fun char => '0' ≤ char && char ≤ '9')
  | _ => false

def is_blocked_by_property : PropertyManifest where
  property := ⟨is_blocked_by.name⟩
  subject := .owned (.property atom_relations.ref)
  cardinality := ⟨0, some 1⟩
  value := {
    value_type := String
    authority := some .ssot
    cardinality := ⟨1, none⟩
    accepts := fun target => is_task_atom_id target = true
  }
```
