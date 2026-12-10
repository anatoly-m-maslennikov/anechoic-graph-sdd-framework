## Summary

Git Worktree.Head Ref Manifest

## Meaning

Head Ref records the symbolic target of HEAD, including an unborn branch.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Worktree»

def head_ref : PropertyManifest where
  property := ⟨"Head Ref"⟩
  subject := .owned (.node git_worktree.ref)
  after := some ⟨some git_worktree.ref, ["Path"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Worktree»
```
