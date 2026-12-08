## Summary

Component Architecture Property Binding

## Meaning

The Component ID selects the Active Spec Atom for Component Boundaries, Contract, or Solution.
The Endpoint ID selects the Active Endpoint Manifest for its Contract and Solution.

## Formal Manifest

```lean
inductive ComponentKind where
  | component | api_endpoint
  deriving DecidableEq

structure ComponentIdentity where
  kind : ComponentKind
  id : String
  deriving DecidableEq

inductive ComponentArchitectureProperty where
  | boundaries | contract | solution

inductive ComponentArchitectureTemplate where
  | component_manifest | endpoint_manifest | component_solution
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
    Except ComponentPropertyLookupError (Option Value) := do
  let template := match identity.kind, property with
    | .api_endpoint, .boundaries => none
    | .api_endpoint, _ => some ComponentArchitectureTemplate.endpoint_manifest
    | .component, .solution => some .component_solution
    | .component, _ => some .component_manifest
  let some template := template | .ok none
  match atoms.filter (fun atom => atom.identity == identity &&
      atom.template == template && atom.status == "active") with
  | [] => .ok none
  | [atom] => .ok (match property with
      | .boundaries => atom.content.boundaries
      | .contract => atom.content.contract
      | .solution => atom.content.solution)
  | _ => .error .ambiguous
```
