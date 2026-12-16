import model_ownership_checks

namespace Anechoic.AtomValidationFixtures

open Lean Anechoic.Model Anechoic.RelationModel Anechoic.ManifestChecks

def occurrence (label : String) (values : Array Json := #[]) (children : Array Json := #[]) :
    Json :=
  .arr #[.str label, .arr values, .arr children]

def component_container (id : String) : Json :=
  occurrence is_contained_by.name #[.str id]

def atom_parent_occurrence (id : String) : Json :=
  occurrence is_child_of.name #[.str id]

structure AtomFixture where
  family : AtomFamily := .spec
  status : Json := .str "ready"
  version : Json := toJson (1 : Nat)
  id : Option (Array Json) := none
  include_id : Bool := true
  node_kind : Json := .str "Atom"
  role : Option String := none
  updated_at : Option Json := none
  revision_extra : Array Json := #[]
  template : Option String := none
  omit_template : Bool := false
  omit_viewpoint : Bool := false
  omit_label : Bool := false
  tier : Option (Option Json) := none
  viewpoint : Option Json := none
  parent_relations : Array Json := #[component_container "C1"]
  other_relations : Array Json := #[]
  navigation_labels : Array Json := #[]
  ticket_fields : Array Json := #[]
  context_extra : Array Json := #[]
  header_values : Array Json := #[]
  header_extra : Array Json := #[]
  summary : Option Json := some (.str "Summary")
  content_extra : Array Json := #[]

def fixture (sample : AtomFixture := {}) : Json :=
  let kind := (ticket_templates.find? (fun template => sample.template.any template.accepts)).map (·.ref)
  let role := sample.role.getD (atom_role sample.family (kind.getD task_template.ref))
  let abbreviation := role_midfix role
  let id := sample.id.getD #[.str s!"AN-{abbreviation}-100"]
  let identity := #[occurrence "Node kind" #[sample.node_kind], occurrence "Role" #[.str role]] ++
    (if sample.include_id then #[occurrence Atom.Header.Identity.id.property.name id] else #[])
  let entries := #[
    occurrence "Identity" #[] identity,
    occurrence "Relations" #[] (sample.parent_relations ++ sample.other_relations),
    occurrence "Revision" #[] (#[occurrence "status" #[sample.status], occurrence "version" #[sample.version]] ++
      sample.updated_at.toArray.map (fun value => occurrence "updated_at" #[value]) ++ sample.revision_extra)
  ]
  let canonical_tier : Int := if sample.template == some "solution" || sample.template == some "axiom" then 0 else 1
  let default_tier := if sample.family == .spec then some (toJson canonical_tier) else none
  let tier_entries := (sample.tier.getD default_tier).toArray.map fun value => occurrence "Tier" #[value]
  let viewpoint := if sample.omit_viewpoint then none else
    sample.viewpoint.or (if sample.family == .spec then some (.str "SPEC") else none)
  let viewpoint_entries := viewpoint.toArray.map (fun value => occurrence "Viewpoint" #[value])
  let specification := tier_entries ++ (if sample.family == .project_config then #[] else viewpoint_entries)
  let labels := if role == "Task" && !sample.omit_label && sample.navigation_labels.isEmpty then
    #[occurrence "Label" #[.str "Task"]] else sample.navigation_labels
  let ticket := labels ++ sample.ticket_fields
  let template := if sample.omit_template then none else
    sample.template.or (if sample.family == .spec then some "decision" else none)
  let context := (template.toArray.map fun name =>
    occurrence "Template" #[.str name]) ++
    (if specification.isEmpty then #[] else #[occurrence "Specification" #[] specification]) ++
    (if sample.family == .project_config && !viewpoint_entries.isEmpty then
      #[occurrence "Project Config" #[] viewpoint_entries] else #[]) ++
    (if ticket.isEmpty then #[] else #[occurrence "Ticket" #[] ticket]) ++ sample.context_extra
  let entries := entries ++ (if context.isEmpty then #[] else #[occurrence "Directive" #[] context]) ++ sample.header_extra
  .arr #[occurrence "Header" sample.header_values entries,
    occurrence "Content" #[] ((sample.summary.toArray.map fun value =>
      occurrence "Summary" #[value]) ++ sample.content_extra)]

def entity_model (kind : NodeRef) : ModelEntity := {
  kind, parents := compiled_atom_parents, properties := compiled_atom_properties,
  model_config_templates := compiled_project_config_templates
}

end Anechoic.AtomValidationFixtures
