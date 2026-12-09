## Summary

GitHub Check Run.Conclusion Manifest

## Meaning

Conclusion records the reported outcome when one exists.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»

def conclusion : PropertyManifest where
  property := ⟨"Conclusion"⟩
  subject := .owned (.node github_check_run.ref)
  after := some ⟨some github_check_run.ref, ["Status"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»
```
