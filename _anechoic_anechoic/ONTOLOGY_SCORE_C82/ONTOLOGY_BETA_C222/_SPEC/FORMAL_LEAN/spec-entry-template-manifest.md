# Entry Manifest Template Manifest

## Meaning

An Entry Manifest describes one entry of a Component.
The Anechoic Project Model declares this Template.

## Formal Manifest

```lean
def entry_manifest_template : AtomTemplate where
  name := "Entry Manifest"
  scope := .project
  parent := ⟨spec_manifest_parent.source⟩
  token := "entry_manifest"
  allows_omission := true

def entry_manifest_template_parent : ModelRelationFact :=
  ⟨entry_manifest_template.ref.name, is_narrower_than, entry_manifest_template.parent.name⟩
```

## Formal Validation

```lean
#guard entry_manifest_template.accepts "entry_manifest"
```
