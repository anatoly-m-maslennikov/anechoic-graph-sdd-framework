# Header.Relations.BLOCKS

## Meaning

Derive BLOCKS from the inverse of IS_BLOCKED_BY.
Materialize the blocking Ticket Atom references in the DB.

## Formal Manifest

```lean
namespace Atom.Header.Relations

def blocks : PropertyManifest :=
  ticket_relation_reference Anechoic.RelationModel.blocks.source

end Atom.Header.Relations
```

## Formal Validation

```lean
theorem blocks_reference_property_matches_relation :
    Atom.Header.Relations.blocks.ref.path = ["Header", "Relations", blocks.source.name] ∧
    Atom.Header.Relations.blocks.value.authority = some "Derived" := ⟨rfl, rfl⟩
```
