# Component Manifest Template Manifest

## Meaning

A Component Manifest identifies a Component.
It carries its Boundaries and API Contract.

## Formal Manifest

```lean
def component_manifest_template : AtomTemplate where
  name := "Component Manifest"
  scope := .project
  parent := ⟨spec_manifest_parent.source⟩
  token := "component_manifest"

def component_manifest_template_parent : ModelRelationFact :=
  ⟨component_manifest_template.ref.name, is_narrower_than, component_manifest_template.parent.name⟩
```

## Formal Validation

```lean
#guard component_manifest_template.accepts "component_manifest"
```
