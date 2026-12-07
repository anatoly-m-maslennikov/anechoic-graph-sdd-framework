# Project Config Status Values Manifest

## Meaning

Active is the Current Project Config status.
Project Config also receives the base Status values.

## Formal Manifest

```lean
-- AN-S-4915@4
def project_config_status_groups : List (String × Atom.Header.State.StatusGroup) :=
  [("active", .current)]
```

## Formal Validation

```lean
theorem project_config_status_groups_assign_each_status_once : (project_config_status_groups.map Prod.fst).Nodup := by decide
```

```lean
theorem project_config_adds_only_active :
    project_config_status_groups = [("active", .current)] := rfl
```
