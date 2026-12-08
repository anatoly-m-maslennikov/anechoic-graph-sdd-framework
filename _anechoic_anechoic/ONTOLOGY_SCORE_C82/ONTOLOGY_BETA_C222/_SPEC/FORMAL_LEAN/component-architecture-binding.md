## Summary

Component Architecture Property Binding

## Meaning

The owner ID selects the Active Spec Atom that declares a Component or Component Seed Property.
The applied Template determines which Atom supplies the requested section.

## Formal Manifest

```lean
inductive ComponentKind where
  | component | seed
  deriving DecidableEq

structure ComponentIdentity where
  kind : ComponentKind
  id : String
  deriving DecidableEq

inductive ComponentArchitectureProperty where
  | boundaries | contract | solution

inductive ComponentArchitectureTemplate where
  | component_manifest | component_seed_manifest | component_solution
  deriving DecidableEq

structure ComponentArchitectureContent (Value : Type) where
  boundaries : Option Value := none
  contract : Option Value := none
  solution : Option Value := none

structure ComponentArchitectureAtom (Value : Type) where
  identity : ComponentIdentity
  template : ComponentArchitectureTemplate
  status : String
  content : ComponentArchitectureContent Value

inductive ComponentPropertyLookupError where
  | ambiguous
  deriving DecidableEq

def component_architecture_property {Value : Type} (identity : ComponentIdentity)
    (property : ComponentArchitectureProperty) (atoms : List (ComponentArchitectureAtom Value)) :
    Except ComponentPropertyLookupError (Option Value) :=
  let template :=
    match identity.kind, property with
    | .seed, _ => ComponentArchitectureTemplate.component_seed_manifest
    | .component, .solution => .component_solution
    | .component, _ => .component_manifest
  match atoms.filter (fun atom => atom.identity == identity &&
      atom.template == template && atom.status == "active") with
  | [] => .ok none
  | [atom] => .ok (match property with
      | .boundaries => atom.content.boundaries
      | .contract => atom.content.contract
      | .solution => atom.content.solution)
  | _ => .error .ambiguous
```
