---
Atom Family: SPEC
Atom ID: AN-S-5492
Context:
  Template: model_manifest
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
The Formal Contract contains Access. The Spec Atom keeps the section contents.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.constraint_manifest_atom_revision_identity_population_constraint_manifest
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
  | contract | solution
  deriving DecidableEq

def FormalSpecSection.heading : FormalSpecSection → String
  | .contract => "Formal Contract"
  | .solution => "Formal Solution"

inductive ComponentSpecTemplate where
  | component_manifest | declared_package_manifest | component_solution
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
  contract : Option FormalSpecSectionRef := none
  solution : Option FormalSpecSectionRef := none
  deriving DecidableEq

inductive FormalSpecLookupError where
  | ambiguous | missing_section
  deriving DecidableEq

private def component_spec_section_ref (identity : ComponentIdentity) (requested_section : FormalSpecSection)
    (atoms : List ComponentSpecAtom) : Except FormalSpecLookupError (Option FormalSpecSectionRef) := do
  let template := match identity.kind, requested_section with
    | .declared_package, _ | .api_endpoint, _ => ComponentSpecTemplate.declared_package_manifest
    | .component, .solution => .component_solution
    | .component, .contract => .component_manifest
  let uses_component_solution := identity.kind == .component && requested_section == .solution
  match atoms.filter (fun atom => atom.identity == identity &&
      (atom.template == template || (uses_component_solution && atom.template == .component_manifest &&
        atom.sections.contains .solution)) &&
      atom.revision.family == .spec && atom.revision.status == "active") with
  | [] => .ok none
  | [atom] =>
    if atom.sections.contains requested_section then
      .ok (some ⟨atom.revision.atom_id, atom.revision.version, requested_section⟩)
    else if requested_section == .solution then .ok none
    else .error .missing_section
  | _ => .error .ambiguous

def derive_formal_spec_refs (identity : ComponentIdentity) (atoms : List ComponentSpecAtom) :
    Except FormalSpecLookupError ComponentFormalSpecRefs := do
  let contract ← component_spec_section_ref identity .contract atoms
  let solution ← component_spec_section_ref identity .solution atoms
  return { contract, solution }

end Anechoic.Model
```
