## Summary

Project Config Status Values Manifest

## Meaning

Active is the Current Project Config status.
Project Config also receives the base Status values.

## Formal Manifest

```lean
-- AN-S-4915@4
def project_config_status_groups : List (String × Atom.Header.State.StatusGroup) :=
  [("active", .current)]
```
