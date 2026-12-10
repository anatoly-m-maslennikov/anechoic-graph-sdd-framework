## Summary

Plain Markdown Model Manifest

## Meaning

Plain Markdown carries a Markdown body without YAML front matter.

## Formal Manifest

```lean
def plain_markdown : Node where
  ref := ⟨markdown.ref.name ++ "//Plain Markdown"⟩
  properties := []
  authority := "SSOT"

def plain_markdown_parent : ModelRelationFact :=
  ⟨plain_markdown.ref.name, is_narrower_than, markdown.ref.name⟩
```
