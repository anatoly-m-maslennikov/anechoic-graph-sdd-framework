## Summary

Graph/Node//Artifact//SSOT//Recorded//Event Record.Happened At Manifest

## Meaning

Happened At records when the occurrence happened.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//SSOT//Recorded//Event Record»

def happened_at : PropertyManifest where
  property := ⟨"Happened At"⟩
  subject := .owned (.node event_record.ref)
  after := some ⟨some event_record.ref, ["ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value =>
      (Std.Time.ZonedDateTime.fromISO8601String value).isOk = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//SSOT//Recorded//Event Record»
```
