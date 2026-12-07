# Atom Container Format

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

## Formal Validation

```lean
theorem container_kinds_are_distinct (component_id atom_id : String) :
    AtomContainerRef.component component_id ≠ AtomContainerRef.atom atom_id := by
  intro same
  cases same
```
