---
Atom Family: SPEC
Atom ID: AN-S-5492
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5492@3
  - AN-S-5492@1
  - AN-S-5492@2
State:
  Status: active
  Version: 4
---

## Summary

Component Formal Spec References

## Meaning

has_formal_spec links a Component to the exact Active Spec revision and section for each role.
Formal Access, Formal Contract, and Formal Solution each have their own reference.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_declaration_atom_revision_identity_population_constraint_declaration
namespace Anechoic.Model
open Anechoic.RelationModel

inductive ComponentKind where
  | component | declared_package | api_endpoint
  deriving DecidableEq

structure ComponentIdentity where
  kind : ComponentKind
  id : String
  deriving DecidableEq

inductive FormalSpecSection where
  | access | contract | solution
  deriving DecidableEq

def FormalSpecSection.heading : FormalSpecSection → String
  | .access => "Formal Access"
  | .contract => "Formal Contract"
  | .solution => "Formal Solution"

inductive ComponentSpecTemplate where
  | component_declaration | declared_package | component_solution
  deriving DecidableEq

structure FormalSpecSectionRef where
  atom_id : String
  version : Nat
  «section» : FormalSpecSection
  deriving DecidableEq

structure ComponentSpecAtom where
  identity : ComponentIdentity
  template : ComponentSpecTemplate
  revision : AtomRevision
  sections : List FormalSpecSection

structure ComponentFormalSpecRefs where
  access : Option FormalSpecSectionRef := none
  contract : Option FormalSpecSectionRef := none
  solution : Option FormalSpecSectionRef := none
  deriving DecidableEq

inductive FormalSpecLookupError where
  | ambiguous | missing_section
  deriving DecidableEq

private def component_spec_section_ref (identity : ComponentIdentity) (requested_section : FormalSpecSection)
    (atoms : List ComponentSpecAtom) : Except FormalSpecLookupError (Option FormalSpecSectionRef) := do
  let template := match identity.kind, requested_section with
    | .declared_package, _ | .api_endpoint, _ => ComponentSpecTemplate.declared_package
    | .component, .solution => .component_solution
    | .component, .access | .component, .contract => .component_declaration
  let uses_component_solution := identity.kind == .component && requested_section == .solution
  match atoms.filter (fun atom => atom.identity == identity &&
      (atom.template == template || (uses_component_solution && atom.template == .component_declaration &&
        atom.sections.contains .solution)) &&
      atom.revision.family == .spec && atom.revision.status == "active") with
  | [] => .ok none
  | [atom] =>
    if atom.sections.contains requested_section then
      .ok (some ⟨atom.revision.atom_id, atom.revision.version, requested_section⟩)
    else if requested_section != .contract then .ok none
    else .error .missing_section
  | _ => .error .ambiguous

def derive_formal_spec_refs (identity : ComponentIdentity) (atoms : List ComponentSpecAtom) :
    Except FormalSpecLookupError ComponentFormalSpecRefs := do
  let access ← component_spec_section_ref identity .access atoms
  let contract ← component_spec_section_ref identity .contract atoms
  let solution ← component_spec_section_ref identity .solution atoms
  return { access, contract, solution }

end Anechoic.Model
```
