## Summary

GitHub Issue Model Manifest

## Meaning

A GitHub Issue records work tracked in a GitHub repository. [GitHub](https://docs.github.com/en/issues/tracking-your-work-with-issues/about-issues)

## Formal Manifest

```lean
def github_issue : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Issue"⟩
  properties := ["ID", "Repository ID", "Number", "Title", "State", "Body"]
  authority := "SSOT"

def github_issue_parent : ModelRelationFact :=
  ⟨github_issue.ref.name, is_narrower_than, github_artifact.ref.name⟩
```
