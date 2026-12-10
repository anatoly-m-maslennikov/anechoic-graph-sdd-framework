## Summary

Event Record Model Manifest

## Meaning

An Event Record identifies an observed occurrence.

## Formal Manifest

```lean
def event_record : Node where
  ref := ⟨recorded.ref.name ++ "//Event Record"⟩
  properties := ["ID", "Happened At", "Inserted At"]
  authority := "SSOT"

def event_record_parent : ModelRelationFact :=
  ⟨event_record.ref.name, is_narrower_than, recorded.ref.name⟩
```
