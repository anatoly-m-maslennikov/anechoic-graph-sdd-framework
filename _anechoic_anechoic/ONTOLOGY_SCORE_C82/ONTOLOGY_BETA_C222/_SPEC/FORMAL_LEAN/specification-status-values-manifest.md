## Summary

Specification Status Values Manifest

## Meaning

Ready is Future for a Specification.
Active is in Current.

## Formal Manifest

```lean
-- AN-S-4913@7
def specification_status_groups : List (String × Atom.Header.State.StatusGroup) :=
  [("ready", .future), ("active", .current)]
```
