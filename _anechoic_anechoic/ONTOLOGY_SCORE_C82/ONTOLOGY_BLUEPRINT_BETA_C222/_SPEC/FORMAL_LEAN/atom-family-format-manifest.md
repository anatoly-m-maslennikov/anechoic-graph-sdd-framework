## Summary

Atom Family Format

## Meaning

The format has one value per Atom family.
It maps those values to their source markers.

## Formal Manifest

```lean
inductive AtomFamily where
  | spec | ticket | project_config
  deriving DecidableEq, Repr

def AtomFamily.marker : AtomFamily → String
  | .spec => "SPEC"
  | .ticket => "TKT"
  | .project_config => "PROJECT_CONFIG"
```
