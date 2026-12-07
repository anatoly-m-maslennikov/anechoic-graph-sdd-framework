# Component Seed Manifest

## Meaning

A Component Seed is a narrower type of Component.
A Component Seed Manifest carries its Boundaries, Contract, and Solution.
The Component Seed ID identifies that Manifest for Property lookup.

## Formal Manifest

```lean
def component_seed_parent : ModelRelationFact :=
  ⟨"Component Seed", is_narrower_than, component.ref.name⟩
```

## Formal Validation

```lean
example : (component_seed_parent.source, component_seed_parent.relation.name,
    component_seed_parent.target) = ("Component Seed", "IS_NARROWER_THAN", "Component") := rfl
```
