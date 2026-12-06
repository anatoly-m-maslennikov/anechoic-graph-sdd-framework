import relation_catalog

namespace Anechoic.Model

open Anechoic.RelationModel

structure ModelRelationFact where
  source : String
  relation : Relation
  target : String

-- Model Manifest
structure Model where
  name : String

def model : Model where
  name := "Model"

-- Graph Manifest
structure Graph where
  name : String

def graph_parent : ModelRelationFact :=
  ⟨"Graph", is_contained_by, model.name⟩

-- Node Manifest
structure NodeRef where
  name : String
  deriving DecidableEq

structure PropertyRef where
  node : Option NodeRef
  path : List String
  deriving DecidableEq

structure Node where
  ref : NodeRef
  properties : List String
  authority : Authority

def atom : Node where
  ref := ⟨"Atom"⟩
  properties := ["Header", "Content"]
  authority := .ssot

def atom_identity : PropertyRef :=
  ⟨some atom.ref, ["Header", "Atom ID"]⟩

-- Property Manifest
structure Property where
  name : String

def property_parent : ModelRelationFact :=
  ⟨"Property", is_contained_by, "Graph"⟩

def exactly (count : Nat) : Cardinality := ⟨count, some count⟩

inductive PropertyOwner where
  | node (ref : NodeRef)
  | property (ref : PropertyRef)

inductive PropertySubject where
  | owned (owner : PropertyOwner)
  | global

structure PropertyValue where
  cardinality : Cardinality
  value_type : Type := Empty
  allowed_values : Option (List value_type) := none
  authority : Option Authority := none
  accepts : value_type → Prop := fun _ => True

structure PropertyManifest where
  property : Property
  subject : PropertySubject
  cardinality : Cardinality
  value : PropertyValue
  after : Option PropertyRef := none

def PropertyManifest.ref (manifest : PropertyManifest) : PropertyRef :=
  match manifest.subject with
  | .global => ⟨none, [manifest.property.name]⟩
  | .owned (.node node) => ⟨some node, [manifest.property.name]⟩
  | .owned (.property owner) => ⟨owner.node, owner.path ++ [manifest.property.name]⟩

def cardinality_allows (cardinality : Cardinality) (count : Nat) : Bool :=
  decide (cardinality.minimum ≤ count) &&
    cardinality.maximum.all (fun maximum => decide (count ≤ maximum))

def atom_header : PropertyManifest where
  property := ⟨"Header"⟩
  subject := .owned (.node atom.ref)
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

def atom_content : PropertyManifest where
  property := ⟨"Content"⟩
  subject := .owned (.node atom.ref)
  cardinality := exactly 1
  after := some atom_header.ref
  value := { cardinality := exactly 0 }

def atom_id : PropertyManifest where
  property := ⟨"Atom ID"⟩
  subject := .owned (.property atom_header.ref)
  cardinality := exactly 1
  after := some ⟨some atom.ref, ["Header", "Atom Family"]⟩
  value := { value_type := String, authority := some .ssot, cardinality := exactly 1 }

def atom_state : PropertyManifest where
  property := ⟨"State"⟩
  subject := .owned (.property atom_header.ref)
  cardinality := exactly 1
  after := some ⟨some atom.ref, ["Header", "Relations"]⟩
  value := { cardinality := exactly 0 }

def atom_version : PropertyManifest where
  property := ⟨"Version"⟩
  subject := .owned (.property atom_state.ref)
  cardinality := exactly 1
  after := some ⟨some atom.ref, ["Header", "State", "Status"]⟩
  value := {
    value_type := Nat
    authority := some .ssot
    cardinality := exactly 1
    accepts := fun version => 1 ≤ version
  }

-- Property Constraints
theorem PropertyManifest.owner_is_not_self (manifest : PropertyManifest) (owner : PropertyRef)
    (bound : manifest.subject = .owned (.property owner)) : manifest.ref ≠ owner := by
  intro same
  have lengths := congrArg (fun ref : PropertyRef => ref.path.length) same
  simp [PropertyManifest.ref, bound] at lengths

-- Node Constraints
def check_atom_declared_root_properties (node : Node) : Bool :=
  node.ref == atom.ref && node.properties.isPerm ["Header", "Content"]

private def atom_root_property_manifests (properties : List PropertyManifest) : List PropertyManifest :=
  properties.filter fun property =>
    match property.subject with
    | .owned (.node owner) => owner == atom.ref
    | _ => false

def check_atom_owned_root_properties (properties : List PropertyManifest) : Bool :=
  (atom_root_property_manifests properties).map (·.property.name) |>.isPerm ["Header", "Content"]

def check_atom_root_property_occurrences (properties : List PropertyManifest) : Bool :=
  (atom_root_property_manifests properties).all fun property =>
    property.cardinality == exactly 1

-- constraint-manifests.md
inductive ConstraintScope where
  | model | instance | population

-- model-property-manifest.md
def model_property_parent : ModelRelationFact :=
  ⟨"Model Property", is_narrower_than, "Property"⟩

-- authority-property-manifest.md
def authority_property : PropertyManifest where
  property := ⟨"Authority"⟩
  subject := .global
  cardinality := exactly 1
  value := {
    value_type := Authority
    cardinality := exactly 1
    allowed_values := some [.ssot, .derived]
  }

def authority_parent : ModelRelationFact :=
  ⟨authority_property.property.name, is_instance_of, "Model Property"⟩

-- relations-property-manifest.md
def atom_relations : PropertyManifest where
  property := ⟨"Relations"⟩
  subject := .owned (.property atom_header.ref)
  cardinality := ⟨0, some 1⟩
  after := some ⟨some atom.ref, ["Header", "Context"]⟩
  value := { cardinality := exactly 0 }

-- relation-property-manifest.md
def is_task_atom_id (value : String) : Bool :=
  match value.splitOn "-" with
  | [project_prefix, "T", number] =>
      !project_prefix.isEmpty && project_prefix.toList.all (fun char => 'A' ≤ char && char ≤ 'Z') &&
      !number.isEmpty && number.toList.all (fun char => '0' ≤ char && char ≤ '9')
  | _ => false

def is_blocked_by_property : PropertyManifest where
  property := ⟨is_blocked_by.name⟩
  subject := .owned (.property atom_relations.ref)
  cardinality := ⟨0, some 1⟩
  value := {
    value_type := String
    authority := some .ssot
    cardinality := ⟨1, none⟩
    accepts := fun target => is_task_atom_id target = true
  }

-- blocks-property-manifest.md
def blocks_property : PropertyManifest where
  property := ⟨blocks.source.name⟩
  subject := .owned (.property atom_relations.ref)
  cardinality := ⟨0, some 1⟩
  value := {
    value_type := String
    authority := some .derived
    cardinality := ⟨1, none⟩
    accepts := fun target => is_task_atom_id target = true
  }

example : atom_id.ref = atom_identity := by decide
example : atom_version.ref.path = ["Header", "State", "Version"] := by decide

example : check_atom_declared_root_properties atom = true := by decide
example : check_atom_declared_root_properties
    { atom with properties := ["Header", "Content", "Atom ID"] } = false := by decide

example : check_atom_owned_root_properties
    [atom_header, atom_content, atom_id, atom_state, atom_version,
     atom_relations, is_blocked_by_property, blocks_property] = true := by decide

example : check_atom_owned_root_properties
    [atom_header, atom_content, { atom_id with subject := .owned (.node atom.ref) }] = false := by decide

example : check_atom_root_property_occurrences [atom_header, atom_content, atom_id] =
    true := by decide

example : check_atom_root_property_occurrences
    [atom_header, { atom_content with cardinality := ⟨0, some 1⟩ }] = false := by decide

example : atom_relations.after = some ⟨some atom.ref, ["Header", "Context"]⟩ := rfl

example : atom_state.after = some atom_relations.ref := rfl

example : is_blocked_by_property.ref.path =
    ["Header", "Relations", is_blocked_by.name] := rfl

example : blocks_property.ref.path = ["Header", "Relations", blocks.source.name] := rfl

example : is_blocked_by_property.value.authority = some .ssot := rfl

example : blocks_property.value.authority = some .derived := rfl

#guard is_task_atom_id "AN-T-123" && !is_task_atom_id "AN-T-123@2" &&
    !is_task_atom_id "AN-S-123"


example : [graph_parent, property_parent, model_property_parent, authority_parent].map
    (fun fact => (fact.source, fact.relation.name, fact.target)) = [
    ("Graph", "IS_CONTAINED_BY", "Model"),
    ("Property", "IS_CONTAINED_BY", "Graph"),
    ("Model Property", "IS_NARROWER_THAN", "Property"),
    ("Authority", "IS_INSTANCE_OF", "Model Property")
  ] := rfl

example : authority_property.ref = ⟨none, ["Authority"]⟩ := rfl

example : authority_property.value.allowed_values = some [.ssot, .derived] := rfl

example : cardinality_allows atom_header.cardinality 0 = false ∧
    cardinality_allows atom_header.cardinality 1 = true ∧
    cardinality_allows atom_header.cardinality 2 = false := by decide

example : cardinality_allows atom_content.cardinality 0 = false ∧
    cardinality_allows atom_content.cardinality 1 = true ∧
    cardinality_allows atom_content.cardinality 2 = false := by decide

example : cardinality_allows atom_header.value.cardinality 0 = true ∧
    cardinality_allows atom_header.value.cardinality 1 = false := by decide

example : cardinality_allows atom_content.value.cardinality 0 = true ∧
    cardinality_allows atom_content.value.cardinality 1 = false := by decide

end Anechoic.Model
