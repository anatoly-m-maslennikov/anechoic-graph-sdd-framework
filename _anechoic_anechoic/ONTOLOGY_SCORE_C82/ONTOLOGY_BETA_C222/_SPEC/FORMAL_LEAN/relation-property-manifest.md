# Header.Relations.IS_BLOCKED_BY

## Meaning

Declare the SSOT Property for IS_BLOCKED_BY.
Each value names the blocking Ticket Atom.

## Formal Manifest

```lean
namespace Atom.Header.Relations

def is_blocked_by : PropertyManifest :=
  ticket_relation_reference Anechoic.RelationModel.is_blocked_by

end Atom.Header.Relations
```

## Formal Validation

```lean
theorem is_blocked_by_reference_property_matches_relation :
    Atom.Header.Relations.is_blocked_by.ref.path = ["Header", "Relations", is_blocked_by.name] ∧
    Atom.Header.Relations.is_blocked_by.value.authority = some "SSOT" := ⟨rfl, rfl⟩
```
