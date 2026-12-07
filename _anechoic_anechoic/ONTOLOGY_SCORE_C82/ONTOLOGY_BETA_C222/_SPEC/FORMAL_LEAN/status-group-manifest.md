# Status Group Manifest

## Meaning

A Status Group classifies a lifecycle state.
The group names are shared by the Atom families.

## Formal Manifest

```lean
-- AN-S-2125@13
namespace Atom.Header.State

inductive StatusGroup where
  | current | draft | archived
  deriving DecidableEq

end Atom.Header.State
```

## Formal Validation

```lean
theorem status_groups_are_distinct :
    ([.current, .draft, .archived] : List Atom.Header.State.StatusGroup).Nodup := by decide
```
