## Summary

Header.Relations.BLOCKS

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
