## Summary

Graph/Node//Artifact//SSOT//Recorded//Event Record.ID Manifest

## Meaning

ID identifies the Event Record.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//SSOT//Recorded//Event Record»

def id : PropertyManifest where
  property := ⟨"ID"⟩
  subject := .owned (.node event_record.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//SSOT//Recorded//Event Record»
```
