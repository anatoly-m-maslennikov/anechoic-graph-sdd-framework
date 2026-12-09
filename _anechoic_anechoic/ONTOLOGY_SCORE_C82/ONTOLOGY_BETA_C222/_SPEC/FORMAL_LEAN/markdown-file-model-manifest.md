## Summary

Markdown Model Manifest

## Meaning

A Markdown File carries Markdown content.

## Formal Manifest

```lean
def markdown : Node where
  ref := ⟨asset_file.ref.name ++ "//Markdown"⟩
  properties := []
  authority := "SSOT"

def markdown_parent : ModelRelationFact :=
  ⟨markdown.ref.name, is_narrower_than, asset_file.ref.name⟩
```
