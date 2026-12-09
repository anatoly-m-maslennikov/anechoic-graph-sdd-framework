## Summary

GitHub Check Run Model Manifest

## Meaning

A GitHub Check Run records an automated check on a Git commit. [GitHub](https://docs.github.com/en/rest/checks/runs)

## Formal Manifest

```lean
def github_check_run : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Check Run"⟩
  properties := ["ID", "Repository ID", "Commit ID", "Name", "Status", "Conclusion"]
  authority := "SSOT"

def github_check_run_parent : ModelRelationFact :=
  ⟨github_check_run.ref.name, is_narrower_than, github_artifact.ref.name⟩
```
