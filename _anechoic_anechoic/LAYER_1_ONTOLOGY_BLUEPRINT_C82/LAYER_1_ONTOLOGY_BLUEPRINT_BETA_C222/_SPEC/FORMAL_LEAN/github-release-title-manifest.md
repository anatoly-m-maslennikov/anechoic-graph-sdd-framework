## Summary

GitHub Release.Title Manifest

## Meaning

Title gives the Release its displayed name when supplied.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def title : PropertyManifest where
  property := ⟨"Title"⟩
  subject := .owned (.node github_release.ref)
  after := some ⟨some github_release.ref, ["Tag Name"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»
```
