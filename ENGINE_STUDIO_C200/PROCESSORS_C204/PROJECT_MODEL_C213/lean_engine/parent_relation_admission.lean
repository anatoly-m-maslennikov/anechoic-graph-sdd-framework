import model_manifests

namespace Anechoic.Model

open Anechoic.RelationModel

private def classifier_ancestry (facts : List ModelRelationFact) (kind : NodeRef) :
    Option (List String) := Id.run do
  let declared := facts.any fun fact =>
    (fact.source == kind.name || fact.target == kind.name) &&
    [is_narrower_than, is_contained_by, is_child_of].any (·.same_ssot_definition fact.relation)
  unless declared do return none
  let mut lineage := []
  let mut current := kind.name
  for _ in [:facts.length + 1] do
    if current.trimAscii.isEmpty || lineage.contains current then return none
    lineage := current :: lineage
    let parents := facts.filter fun fact =>
      fact.source == current && fact.relation.name == is_narrower_than.name
    match parents with
    | [] => return some lineage
    | [parent] =>
      unless is_narrower_than.same_ssot_definition parent.relation do return none
      current := parent.target
    | _ => return none
  return none

private def admits_instance_classifier (endpoint : Endpoint) (lineage : List String) : Bool :=
  [EndpointLevel.instances, .model_entities_or_instances].contains endpoint.level &&
    (endpoint.allowed_types.isEmpty || endpoint.allowed_types.any lineage.contains)

/-- An actual Relation instance must match both endpoints of the same declared pair. -/
def admits_instance_relation (facts : List ModelRelationFact) (relation : Relation)
    (source_kind target_kind : NodeRef) : Bool := Id.run do
  let some source := classifier_ancestry facts source_kind | return false
  let some target := classifier_ancestry facts target_kind | return false
  return relation.endpoints.any fun pair =>
    admits_instance_classifier pair.source source && admits_instance_classifier pair.target target

/-- Check the Relation between two Structure instances using their resolved Model classifiers. -/
def admits_parent_relation (facts : List ModelRelationFact) (relation : Relation)
    (source_kind target_kind : NodeRef) : Bool := Id.run do
  let some source := classifier_ancestry facts source_kind | return false
  let some target := classifier_ancestry facts target_kind | return false
  let child_of := source.contains target_kind.name
  let parent_of := target.contains source_kind.name
  let incomparable := !child_of && !parent_of
  let branch := match relation.definition with
    | .ssot => (relation.name == is_child_of.name && child_of) ||
        (relation.name == is_contained_by.name && incomparable)
    | .derived _ => (relation.name == is_parent_of.name && parent_of) ||
        (relation.name == contains.name && incomparable)
    | _ => false
  return branch && relation.endpoints.any fun pair =>
    pair.source.level == .instances && pair.target.level == .instances &&
    pair.source.allowed_types.any source.contains && pair.target.allowed_types.any target.contains

section

private def hierarchy : List ModelRelationFact := [
  component_parent, atom_parent, package_parent,
  ⟨"Service", is_narrower_than, component.ref.name⟩,
  ⟨"Adapter", is_narrower_than, "Service"⟩,
  ⟨"Interface", is_narrower_than, component.ref.name⟩]

#guard !admits_parent_relation
  [component_parent, ⟨atom.ref.name, is_instance_of, "Ordinary instance"⟩]
  is_contained_by atom.ref component.ref

#guard admits_parent_relation hierarchy is_child_of component.ref component.ref
#guard admits_parent_relation hierarchy is_child_of atom.ref atom.ref
#guard admits_parent_relation hierarchy is_child_of package.ref package.ref
#guard admits_parent_relation hierarchy is_contained_by package.ref component.ref
#guard admits_parent_relation hierarchy is_child_of ⟨"Service"⟩ component.ref
#guard admits_parent_relation hierarchy is_child_of ⟨"Adapter"⟩ component.ref
#guard admits_parent_relation hierarchy is_parent_of.source component.ref ⟨"Adapter"⟩
#guard !admits_parent_relation hierarchy is_child_of component.ref ⟨"Adapter"⟩
#guard !admits_parent_relation hierarchy is_contained_by component.ref ⟨"Adapter"⟩
#guard !admits_parent_relation hierarchy is_child_of ⟨"Service"⟩ ⟨"Interface"⟩
#guard !admits_parent_relation hierarchy is_contained_by ⟨"Service"⟩ ⟨"Interface"⟩
#guard admits_parent_relation hierarchy is_contained_by atom.ref ⟨"Adapter"⟩
#guard admits_parent_relation hierarchy contains.source ⟨"Adapter"⟩ atom.ref
#guard !admits_parent_relation hierarchy is_contained_by ⟨"Adapter"⟩ atom.ref

private def component_instance : Endpoint := { level := .instances, allowed_types := [component.ref.name] }

-- An explicit same-family containment permission admits siblings but cannot reverse a parent edge.
private def sibling_containment : Relation :=
  { is_contained_by with endpoints := [⟨component_instance, component_instance⟩] }

#guard admits_parent_relation hierarchy sibling_containment ⟨"Service"⟩ ⟨"Interface"⟩
#guard !admits_parent_relation hierarchy sibling_containment component.ref ⟨"Adapter"⟩
#guard !admits_parent_relation hierarchy { is_child_of with endpoints := [] } ⟨"Adapter"⟩ component.ref
#guard !admits_parent_relation hierarchy { is_child_of with endpoints := [
  ⟨{ component_instance with level := .model_entities_or_instances }, component_instance⟩] } ⟨"Adapter"⟩ component.ref
#guard !admits_parent_relation hierarchy { is_child_of with endpoints := [
  ⟨{ component_instance with allowed_types := [] }, component_instance⟩] } ⟨"Adapter"⟩ component.ref
#guard !admits_parent_relation hierarchy { is_child_of with definition := .from_evidence "Other" }
  component.ref component.ref
#guard !admits_parent_relation hierarchy { is_child_of with endpoints := [
  ⟨{ component_instance with allowed_types := ["Service"] }, { component_instance with allowed_types := [atom.ref.name] }⟩,
  ⟨{ component_instance with allowed_types := [atom.ref.name] }, component_instance⟩] } ⟨"Adapter"⟩ component.ref
#guard !admits_parent_relation hierarchy is_child_of ⟨"Component//Unknown"⟩ component.ref
#guard !admits_parent_relation (⟨"Component//Unrelated", is_contained_by, component.ref.name⟩ :: hierarchy)
  is_child_of ⟨"Component//Unrelated"⟩ component.ref
#guard !admits_parent_relation (⟨"Service", is_narrower_than, "Adapter"⟩ :: hierarchy)
  is_child_of ⟨"Adapter"⟩ component.ref
#guard !admits_parent_relation (⟨"Service", is_narrower_than, atom.ref.name⟩ :: hierarchy)
  is_child_of ⟨"Adapter"⟩ component.ref
#guard !admits_parent_relation (⟨component.ref.name, is_narrower_than, "Adapter"⟩ ::
  hierarchy.filter (fun fact => fact.source != component.ref.name)) is_child_of ⟨"Adapter"⟩ component.ref

end

end Anechoic.Model
