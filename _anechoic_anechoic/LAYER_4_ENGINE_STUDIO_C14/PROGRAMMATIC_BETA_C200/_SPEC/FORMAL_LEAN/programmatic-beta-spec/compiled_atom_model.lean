import anechoic_model_types

namespace Anechoic.Programmatic.Endpoint.AtomPolicy

inductive AtomFamily where
  | spec | ticket | project_config | asset
  deriving DecidableEq, Repr

inductive Status where
  | draft | ready | inQueue | active | done | canceled | archived | other
  deriving DecidableEq, Repr

structure AtomRef where
  atomId : String
  version : Nat
  deriving DecidableEq, Repr

structure Revision where
  ref : AtomRef
  family : AtomFamily
  status : Status
  deriving DecidableEq, Repr

end Anechoic.Programmatic.Endpoint.AtomPolicy

namespace Anechoic.Programmatic.Model

open Anechoic.Programmatic.Endpoint.AtomPolicy

def atom_manifest : PrimaryEntityManifest where
  root_properties := ["Header", "Content"]
  identity := ["Header.Atom ID"]

def specification_manifest : PropertyRefinement where
  base_entity := "Atom"
  property_path := "Header.Atom Family"
  required_value := "SPEC"

structure AtomVersionPropertyManifest where
  property_path : String
  minimum_value : Nat

def atom_version_property : AtomVersionPropertyManifest where
  property_path := "Header.State.Version"
  minimum_value := 1

def AtomVersionPropertyManifest.accepts (manifest : AtomVersionPropertyManifest) (value : Nat) : Bool :=
  decide (manifest.minimum_value ≤ value)

def atom_containment : RelationTargetConstraint where
  relation_name := "IS_CONTAINED_BY"
  source_entity := "Atom"
  target_entities := ["Component", "Atom"]
  targets_per_source := exactly 1

end Anechoic.Programmatic.Model
