## Summary

GitHub Review Model Manifest

## Meaning

A GitHub Review records a review decision and optional feedback on a pull request. [GitHub](https://docs.github.com/en/rest/pulls/reviews)

## Formal Manifest

```lean
def github_review : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Review"⟩
  properties := ["ID", "Repository ID", "Pull Request Number", "State", "Commit ID", "Body"]
  authority := "SSOT"

def github_review_parent : ModelRelationFact :=
  ⟨github_review.ref.name, is_narrower_than, github_artifact.ref.name⟩
```
