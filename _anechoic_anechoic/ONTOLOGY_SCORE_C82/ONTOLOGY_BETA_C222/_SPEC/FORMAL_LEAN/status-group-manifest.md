## Summary

Status Group Manifest

## Meaning

A Status Group classifies a lifecycle state.
The group names are shared by the Atom families.

## Formal Manifest

```lean
-- AN-S-2125@13
namespace Atom.Header.State

inductive StatusGroup where
  | current | draft | archived | future
  deriving DecidableEq

end Atom.Header.State
```
