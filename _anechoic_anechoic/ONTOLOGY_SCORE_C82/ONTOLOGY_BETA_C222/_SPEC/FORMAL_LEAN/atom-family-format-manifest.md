# Atom Family Format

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

## Formal Validation

```lean
theorem atom_family_markers_are_distinct :
    ([AtomFamily.spec, .ticket, .project_config].map AtomFamily.marker).Nodup := by decide
```
