## Summary

GitHub Pull Request Model Manifest

## Meaning

A GitHub Pull Request proposes integrating a head into a base branch. [GitHub](https://docs.github.com/en/rest/pulls/pulls)

## Formal Manifest

```lean
def github_pull_request : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Pull Request"⟩
  properties := ["ID", "Repository ID", "Number", "Title", "State", "Draft", "Base Branch", "Head Branch", "Head Repository ID", "Head Commit ID", "Merged At"]
  authority := "SSOT"

def github_pull_request_parent : ModelRelationFact :=
  ⟨github_pull_request.ref.name, is_narrower_than, github_artifact.ref.name⟩
```
