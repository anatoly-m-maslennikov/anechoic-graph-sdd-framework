# IS_IMPORTED_BY

## Meaning

Reverse the source and target of `IMPORTS`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_imported_by := counterpart_relation "IS_IMPORTED_BY" imports
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check is_imported_by.source).isNone

theorem is_imported_by_reverses_endpoint_pairs :
    is_imported_by.source.endpoints =
      imports.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem is_imported_by_reverses_imports (facts : RelationFacts) (source target : String) :
    (match is_imported_by.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts imports.name target source := Iff.rfl
```
