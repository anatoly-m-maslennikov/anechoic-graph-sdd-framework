## Summary

Atom Container Format

## Meaning

An Atom container reference identifies a Component or another Atom.
Each form carries its own identifier.

## Formal Manifest

```lean
inductive AtomContainerRef where
  | component (component_id : String)
  | atom (atom_id : String)
  deriving DecidableEq, Repr
```
