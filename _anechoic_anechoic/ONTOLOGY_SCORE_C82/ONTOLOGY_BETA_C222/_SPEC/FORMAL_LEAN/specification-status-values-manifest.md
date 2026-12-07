# Specification Status Values Manifest

## Meaning

Ready is in Draft for a Specification.
Active is in Current.

## Formal Manifest

```lean
-- AN-S-4913@7
def specification_status_groups : List (String × Atom.Header.State.StatusGroup) :=
  [("ready", .draft), ("active", .current)]
```

## Formal Validation

```lean
example : specification_status_groups = [("ready", .draft), ("active", .current)] := rfl
```
