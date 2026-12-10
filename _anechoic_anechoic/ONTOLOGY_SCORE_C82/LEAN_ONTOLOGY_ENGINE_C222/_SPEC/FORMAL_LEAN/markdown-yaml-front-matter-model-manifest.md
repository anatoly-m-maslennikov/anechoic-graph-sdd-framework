## Summary

Markdown with YAML Front Matter Model Manifest

## Meaning

Markdown with YAML Front Matter carries YAML metadata before the Markdown body.

## Formal Manifest

```lean
def markdown_yaml_front_matter : Node where
  ref := ⟨markdown.ref.name ++ "//Markdown with YAML Front Matter"⟩
  properties := []
  authority := "SSOT"

def markdown_yaml_front_matter_parent : ModelRelationFact :=
  ⟨markdown_yaml_front_matter.ref.name, is_narrower_than, markdown.ref.name⟩
```
