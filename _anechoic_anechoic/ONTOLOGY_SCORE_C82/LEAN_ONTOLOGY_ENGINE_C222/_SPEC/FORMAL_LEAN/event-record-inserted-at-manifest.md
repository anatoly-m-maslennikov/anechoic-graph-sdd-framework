## Summary

Graph/Node//Artifact//SSOT//Recorded//Event Record.Inserted At Manifest

## Meaning

Inserted At records when the database accepted the row.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//SSOT//Recorded//Event Record»

def inserted_at : PropertyManifest where
  property := ⟨"Inserted At"⟩
  subject := .owned (.node event_record.ref)
  after := some ⟨some event_record.ref, ["Happened At"]⟩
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
