# Component Manifest Container Instance Constraint Manifest

## Meaning

A Component Manifest and an Entry Manifest belong directly to a Component.
An Axiom belongs to the Project Component, whose role is resolved by the Project.

## Formal Manifest

```lean
def component_manifest_container_admitted (template : Option NodeRef) (container : AtomContainerRef) : Bool :=
  match container with
  | .component _ => true
  | .atom _ =>
    template != some component_manifest_template.ref && template != some entry_manifest_template.ref &&
      template != some axiom_template.ref

def component_manifest_container_constraint : InstanceConstraint (Option NodeRef × AtomContainerRef) where
  name := "Template requires a Component container"
  properties := [Atom.Header.Context.template, Atom.Header.container]
  holds := fun (template, container) => component_manifest_container_admitted template container = true
```

## Formal Validation

```lean
#guard component_manifest_container_admitted (some component_manifest_template.ref) (.component "C1")
#guard !component_manifest_container_admitted (some component_manifest_template.ref) (.atom "AN-S-1")
#guard component_manifest_container_admitted (some decision_template.ref) (.atom "AN-S-1")
```
