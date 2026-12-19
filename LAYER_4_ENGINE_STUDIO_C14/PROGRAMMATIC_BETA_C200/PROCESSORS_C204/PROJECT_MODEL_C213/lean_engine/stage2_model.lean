import model_manifests

namespace Anechoic.Model.Stage2

open Anechoic.RelationModel (is_narrower_than)

abbrev TemplateScope := Anechoic.Model.TemplateScope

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
  governing_component_id : Option String := none
  formal_language : FormalLanguage := .lean
  formal_section_languages : List (String × FormalLanguage) := []
  section_alternatives : List (List String) := []
  deriving DecidableEq, Repr

def Template.all_sections (template : Template) : List String :=
  (template.sections ++ template.section_alternatives.flatten).eraseDups

def Template.language_for (template : Template) (heading : String) : FormalLanguage :=
  ((template.formal_section_languages.find? (·.1 == heading)).map (·.2)).getD template.formal_language

def Template.filename_code (template : Template) : Option String :=
  if template.scope == .ticket then ticket_filename_code_at template.address else none

private def template_at (id : String) (scope : TemplateScope) (sections : List String)
    (name : String) (placement : ModelRelationFact) : Template :=
  { id, scope, sections, name, address := placement.source, parent := placement.target,
    parent_relation := placement.relation.name }

private def model_manifest_template (id name : String)
    (placement : ModelRelationFact :=
      ⟨model_manifest_parent.source ++ "//" ++ name, is_narrower_than, model_manifest_parent.source⟩)
    (sections : List String := ["Meaning", "Formal Manifest"]) : Template :=
  template_at id .model sections name placement

private def continuant_template (template : Template) (owner : String := "C226")
    (flow : String := "Declarative") : Template :=
  { template with
    viewpoint_branch := some continuant_viewpoint_branch
    governing_component_id := some owner
    control_flow := some flow }

private def occurrent_template (template : Template) : Template :=
  { template with
    viewpoint_branch := some occurrent_viewpoint_branch
    governing_component_id := some "C226"
    control_flow := some "Imperative" }

def entity_manifest_templates : List Template :=
  let direct := fun (id name : String) => model_manifest_template id name
    ⟨entity_manifest_parent.source ++ "//" ++ name, is_narrower_than, entity_manifest_parent.source⟩
  [direct "node_manifest" "Node Manifest", direct "relation_manifest" "Relation Manifest",
   model_manifest_template "property_manifest" "Property Manifest" property_manifest_template_parent,
   direct "axis_manifest" "Axis Manifest",
   model_manifest_template "derived_property_manifest" "Derived Property Manifest" derived_property_manifest_parent,
   model_manifest_template "derived_relation_manifest" "Derived Relation Manifest" derived_relation_manifest_parent].map
    fun template => continuant_template template "C225"

def model_templates : List Template :=
  [continuant_template { model_manifest_template "model_manifest" "Model Manifest" model_manifest_parent with
    aliases := ["manifest"] }] ++
  entity_manifest_templates ++ [
    occurrent_template (model_manifest_template "workflow_manifest" "Workflow Manifest"),
    occurrent_template (model_manifest_template "lifecycle_manifest" "Lifecycle Manifest"),
    continuant_template (model_manifest_template "constraint_manifest" "Constraint Manifest" (sections := ["Formal Manifest"])),
    continuant_template (model_manifest_template "validation_manifest" "Validation Manifest" (sections := ["Formal Manifest"]))
      "C224" "Imperative"]

private def atom_template_at (scope : TemplateScope) (template : AtomTemplate) (sections : List String)
    (placement : ModelRelationFact) : Template :=
  { template_at template.token.toLower scope sections template.name placement with
    formal_language := template.formal_language }

def structure_templates : List Template :=
  let component := atom_template_at .project component_manifest_template
    ["Purpose", "Formal Identity", FormalSpecSection.contract.heading] component_manifest_template_parent
  let package := atom_template_at .project declared_package_manifest_template
    ["Purpose", "Formal Identity", FormalSpecSection.contract.heading,
      FormalSpecSection.solution.heading] declared_package_manifest_template_parent
  let schema := fun template heading placement =>
    { atom_template_at .project template ["Purpose", "Formal Identity", heading] placement with
      formal_section_languages := [("Formal Identity", .lean)] }
  [{ component with section_alternatives := [component.sections ++ [FormalSpecSection.solution.heading]] },
   atom_template_at .project project_manifest_template component.sections project_manifest_template_parent,
   package,
   atom_template_at .project import_manifest_template
     ["Purpose", "Formal Identity", FormalSpecSection.contract.heading,
       FormalSpecSection.solution.heading] import_manifest_template_parent,
   schema schema_manifest_template "Formal Schema" schema_manifest_template_parent,
   schema table_ddl_template "Formal DDL" table_ddl_template_parent,
   schema view_ddl_template "Formal DDL" view_ddl_template_parent,
   schema materialized_view_ddl_template "Formal DDL"
      materialized_view_ddl_template_parent].map
      fun template => { template with viewpoint_branch := some structure_viewpoint_branch }

def project_templates : List Template := structure_templates ++ [
  atom_template_at .project decision_template ["Decision", "Details"] decision_template_parent,
  atom_template_at .project solution_template
    ["Purpose", "Formal Endpoints", FormalSpecSection.solution.heading] solution_template_parent,
  { atom_template_at .project policy_template ["Claim", "Formal Claim"] policy_template_parent with
    section_alternatives := [["Claim", "Details"], ["Policy", "Details"]] },
  atom_template_at .project method_standard_template ["Purpose", "Formal Standard"] method_standard_template_parent,
  { atom_template_at .project behavior_trait_template ["Claim", "Formal Claim"] behavior_trait_template_parent with
    section_alternatives := [["Claim", "Details"]] },
  atom_template_at .project axiom_template ["Axiom", "Example"] axiom_template_ownership]

def ticket_templates : List Template := [
  atom_template_at .ticket task_template ["Task", "Decomposition", "Definition of Done"] task_template_parent,
  atom_template_at .ticket issue_template ["Issue", "Details"] ticket_issue_parent,
  atom_template_at .ticket work_report_template ["Work log", "Resolution"] work_report_template_parent,
  atom_template_at .ticket analysis_report_template ["Topic", "Approach", "Results"] analysis_report_template_parent,
  atom_template_at .ticket spec_proposal_template ["Scope", "Proposal", "Details"] spec_proposal_template_parent]

def template_catalog : List Template := model_templates ++ project_templates ++ ticket_templates

def project_template_view (template : AtomTemplate) : Template :=
  { template_at template.token template.scope template.sections template.name
      ⟨template.ref.name, is_narrower_than, template.parent.name⟩ with
    aliases := template.aliases, formal_language := template.formal_language }

def templates_for (family : AtomFamily) (scope : TemplateScope)
    (additions : List AtomTemplate := []) : List Template :=
  let canonical := match family, scope with
    | .spec, .model | .project_config, .model => model_templates
    | .spec, .project => project_templates
    | .ticket, .ticket => ticket_templates
    | _, _ => []
  canonical ++ (if scope == family.template_scope then
    (additions.filter (·.scope == scope)).map project_template_view else [])

def lookup_template (family : AtomFamily) (scope : TemplateScope) (id : String)
    (additions : List AtomTemplate := []) : Option Template :=
  (templates_for family scope additions).find? (fun template => template.id == id || template.aliases.contains id)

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

#guard ontology_viewpoints == ["ONT", "ONT/CONTINUANT", "ONT/OCCURRENT", "ONT/CONT", "ONT/OCCU"]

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
