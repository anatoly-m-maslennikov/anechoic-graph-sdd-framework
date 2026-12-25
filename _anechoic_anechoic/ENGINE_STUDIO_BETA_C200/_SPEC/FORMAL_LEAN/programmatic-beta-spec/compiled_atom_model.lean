import anechoic_model_types
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.node_declaration_atom_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_state_version_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations

namespace Anechoic.Programmatic.Endpoint.AtomPolicy

/-- Current carrier discovery distinguishes an Asset companion from an Atom family. -/
inductive CarrierKind where
  | atom (family : Anechoic.Model.AtomFamily)
  | asset
  deriving DecidableEq, Repr

structure AtomRef where
  atomId : String
  version : Nat
  deriving DecidableEq, Repr

structure Revision where
  ref : AtomRef
  kind : CarrierKind
  status : String
  deriving DecidableEq, Repr

end Anechoic.Programmatic.Endpoint.AtomPolicy

namespace Anechoic.Programmatic.Model

def atom_manifest : PrimaryEntityManifest where
  root_properties := Anechoic.Model.atom.properties
  identity := ["Header.Atom ID"]

def specification_manifest : PropertyRefinement where
  base_entity := Anechoic.Model.atom.ref.name
  property_path := "Header.Atom Family"
  required_value := Anechoic.Model.AtomFamily.marker .spec

def ontologyVersionAdmitted (version : Nat) : Bool :=
  let rule : Option (Anechoic.Model.ValueRule Nat) := Anechoic.Model.Atom.Header.Revision.version.value.rule
  match rule with
  | some (.predicate accepts decision _) => @decide (accepts version) (decision version)
  | some (.closed_list values) => values.contains version
  | some .open_list => false
  | none => true

def atom_containment : RelationTargetConstraint where
  relation_name := "IS_CONTAINED_BY"
  source_entity := "Atom"
  target_entities := ["Component", "Atom"]
  targets_per_source := Anechoic.Model.exactly 1

end Anechoic.Programmatic.Model
