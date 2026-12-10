import model_manifests

namespace Anechoic.Model.Stage2

open Anechoic.RelationModel (is_narrower_than)

inductive TemplateScope where
  | model | project | ticket
  deriving DecidableEq, Repr

structure Template where
  id : String
  scope : TemplateScope
  sections : List String
  name : String
  address : String
  parent : String
  parent_relation : String
  aliases : List String := []
  viewpoint_branch : Option ViewpointBranch := none
  control_flow : Option String := none
  deriving DecidableEq, Repr

def Template.filename_code (template : Template) : Option String :=
  if template.scope == .ticket then ticket_filename_code_at template.address else none

private def template_at (id : String) (scope : TemplateScope) (sections : List String)
    (name : String) (placement : ModelRelationFact) : Template :=
  { id, scope, sections, name, address := placement.source, parent := placement.target,
    parent_relation := placement.relation.name }

private def model_manifest_template (id name parent control_flow : String)
    (sections : List String := ["Meaning", "Formal Manifest"]) : Template :=
  { template_at id .model sections name ⟨parent ++ "//" ++ name, is_narrower_than, parent⟩ with
    viewpoint_branch := some ontology_viewpoint_branch, control_flow := some control_flow }

def entity_manifest_templates : List Template :=
  [("node_manifest", "Node Manifest"), ("relation_manifest", "Relation Manifest"),
    ("property_manifest", "Property Manifest"), ("property_pattern_manifest", "Property Pattern Manifest"),
    ("axis_manifest", "Axis Manifest")].map fun (id, name) =>
      model_manifest_template id name entity_manifest_parent.source "Declarative"

def model_templates : List Template :=
  [{ template_at "model_manifest" .model ["Meaning", "Formal Manifest"] "Model Manifest" model_manifest_parent with
    aliases := ["manifest"], viewpoint_branch := some ontology_viewpoint_branch,
    control_flow := some "Declarative" }] ++
  entity_manifest_templates ++ [
    { template_at "derived_property_manifest" .model ["Meaning", "Formal Manifest"]
        "Derived Property Manifest" derived_property_manifest_parent with
      viewpoint_branch := some ontology_viewpoint_branch, control_flow := some "Declarative" },
    { template_at "derived_relation_manifest" .model ["Meaning", "Formal Manifest"]
        "Derived Relation Manifest" derived_relation_manifest_parent with
      viewpoint_branch := some ontology_viewpoint_branch, control_flow := some "Declarative" },
    model_manifest_template "workflow_manifest" "Workflow Manifest" model_manifest_parent.source "Imperative",
    { model_manifest_template "lifecycle_manifest" "Lifecycle Manifest" model_manifest_parent.source "Imperative" with
      viewpoint_branch := some occurrent_viewpoint_branch },
    model_manifest_template "constraint_manifest" "Constraint Manifest" model_manifest_parent.source
      "Declarative" ["Formal Manifest"],
    { model_manifest_template "validation_manifest" "Validation Manifest" model_manifest_parent.source
        "Declarative" ["Formal Manifest"] with
      viewpoint_branch := some occurrent_viewpoint_branch }]

private def atom_template_at (scope : TemplateScope) (template : AtomTemplate) (sections : List String)
    (placement : ModelRelationFact) : Template :=
  template_at template.token.toLower scope sections template.name placement

def structure_templates : List Template :=
  let component := atom_template_at .project component_manifest_template
    ["Purpose", "Formal Identity", FormalSpecSection.boundaries.heading,
      FormalSpecSection.contract.heading] component_manifest_template_parent
  [component,
   atom_template_at .project project_manifest_template component.sections project_manifest_template_parent,
   atom_template_at .project endpoint_manifest_template
    ["Purpose", "Formal Identity", FormalSpecSection.contract.heading,
      FormalSpecSection.solution.heading] endpoint_manifest_template_parent].map
      fun template => { template with viewpoint_branch := some structure_viewpoint_branch }

def project_templates : List Template := structure_templates ++ [
  atom_template_at .project decision_template ["Decision", "Details"] decision_template_parent,
  atom_template_at .project solution_template
    ["Purpose", "Formal Endpoints", FormalSpecSection.solution.heading] solution_template_parent,
  atom_template_at .project policy_template ["Policy", "Details"] policy_template_parent,
  atom_template_at .project axiom_template ["Axiom", "Example"] axiom_template_ownership]

def ticket_templates : List Template := [
  atom_template_at .ticket task_template ["Task", "Decomposition", "Definition of Done"] task_template_parent,
  atom_template_at .ticket issue_template ["Issue", "Details"] ticket_issue_parent,
  atom_template_at .ticket work_report_template ["Work log", "Resolution"] work_report_template_parent,
  atom_template_at .ticket analysis_report_template ["Topic", "Approach", "Results"] analysis_report_template_parent,
  atom_template_at .ticket spec_proposal_template ["Scope", "Proposal", "Details"] spec_proposal_template_parent]

def template_catalog : List Template := model_templates ++ project_templates ++ ticket_templates

def templates_for (family : AtomFamily) (scope : TemplateScope) : List Template :=
  match family, scope with
  | .spec, .model | .project_config, .model => model_templates
  | .spec, .project => project_templates
  | .ticket, .ticket => ticket_templates
  | _, _ => []

def lookup_template (family : AtomFamily) (scope : TemplateScope) (id : String) : Option Template :=
  (templates_for family scope).find? (fun template => template.id == id || template.aliases.contains id)

abbrev ModelConstraint (Subject : Type) := Validation .model Subject

inductive Severity where
  | error | warning
  deriving DecidableEq, Repr

structure RevisionValidation where
  header : Severity
  content : Severity
  missing_summary : Severity

def canonical_revision_validation : RevisionValidation :=
  ⟨.error, .warning, .error⟩

structure TicketNavigation where
  label : Option String := none
  number : Option String := none

structure EndpointParameter where
  name : String
  type_name : String
  deriving DecidableEq, Repr

structure EndpointSignature where
  id : String
  name : String
  inputs : List EndpointParameter
  output_type : String
  deriving DecidableEq, Repr

#guard ontology_viewpoints == ["ONT", "ONT/CONT", "ONT/OCCU"]

inductive RootKind where
  | canonical_model | project_structure | project_model
  deriving DecidableEq, Repr

structure RootDeclaration where
  kind : RootKind
  name : String
  deriving DecidableEq, Repr

def expected_roots (project_name : String) (has_project_model : Bool) : List RootDeclaration :=
  [⟨.canonical_model, anechoic_model.name⟩, ⟨.project_structure, project_name ++ " Structure"⟩] ++
    (if has_project_model then [⟨.project_model, project_name ++ " Model"⟩] else [])

end Anechoic.Model.Stage2
