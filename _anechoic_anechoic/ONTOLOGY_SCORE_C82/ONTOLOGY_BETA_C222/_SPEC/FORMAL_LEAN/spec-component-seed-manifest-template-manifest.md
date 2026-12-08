# Component Seed Manifest Template Manifest

## Meaning

A Component Seed Manifest identifies a Component Seed.
It carries the Seed’s architecture declarations.

## Formal Manifest

```lean
def component_seed_manifest_template : AtomTemplate where
  name := "Component Seed Manifest"
  scope := .project
  parent := ⟨spec_manifest_parent.source⟩
  token := "component_seed_manifest"

def component_seed_manifest_template_parent : ModelRelationFact :=
  ⟨component_seed_manifest_template.ref.name, is_narrower_than, component_seed_manifest_template.parent.name⟩
```

## Formal Validation

```lean
#guard component_seed_manifest_template.accepts "component_seed_manifest"
```
