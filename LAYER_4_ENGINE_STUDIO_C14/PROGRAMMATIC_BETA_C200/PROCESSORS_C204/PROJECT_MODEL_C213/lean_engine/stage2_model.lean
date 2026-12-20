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

/-- Use the same identifier comparison for Template admission and the Atom projection. -/
def projected_column_key (name : String) : String := name.toLower

def validate_projected_headings (headings : List String) : Except String Unit := do
  let mut names : Std.HashMap String String := {}
  for heading in headings do
    if heading.isEmpty || heading.contains '\x00' then
      throw "The Model declares an empty or invalid projected Content column name"
    let key := projected_column_key heading
    if let some existing := names[key]? then
      if existing != heading then
        throw s!"Content.{heading}: conflicting published column with Content.{existing}"
    names := names.insert key heading

def Template.language_for (template : Template) (heading : String) : FormalLanguage :=
  ((template.formal_section_languages.find? (·.1 == heading)).map (·.2)).getD template.formal_language

def Template.filename_code (template : Template) : Option String :=
  if template.scope == .ticket then ticket_filename_code_at template.address else none

def Template.legacy_id (template : Template) : Option String :=
  match template.id with
  | "declared_package" => some "declared_package_manifest"
  | "declared_schema" => some "schema_manifest"
  | id =>
    if id.endsWith "_declaration" then some ((id.dropEnd "_declaration".length).toString ++ "_manifest")
    else none

private def with_legacy_id (template : Template) : Template :=
  { template with aliases := template.aliases ++ template.legacy_id.toList }

private def template_at (id : String) (scope : TemplateScope) (sections : List String)
    (name : String) (placement : ModelRelationFact) : Template :=
  { id, scope, sections, name, address := placement.source, parent := placement.target,
    parent_relation := placement.relation.name }

private def model_manifest_template (id name : String)
    (placement : ModelRelationFact :=
      ⟨model_declaration_parent.source ++ "//" ++ name, is_narrower_than, model_declaration_parent.source⟩)
    (sections : List String := ["Meaning", "Formal Declaration"]) : Template :=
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
    ⟨entity_declaration_parent.source ++ "//" ++ name, is_narrower_than, entity_declaration_parent.source⟩
  [direct "node_declaration" "Node Declaration", direct "relation_declaration" "Relation Declaration",
   model_manifest_template "property_declaration" "Property Declaration" property_declaration_template_parent,
   direct "axis_declaration" "Axis Declaration",
   model_manifest_template "derived_property_declaration" "Derived Property Declaration" derived_property_declaration_parent,
   model_manifest_template "derived_relation_declaration" "Derived Relation Declaration" derived_relation_declaration_parent].map
    fun template => continuant_template template "C225"

def model_templates : List Template :=
  ([continuant_template { model_manifest_template "model_declaration" "Model Declaration" model_declaration_parent with
    aliases := ["declaration", "manifest"] }] ++
  entity_manifest_templates ++ [
    occurrent_template (model_manifest_template "workflow_declaration" "Workflow Declaration"),
    occurrent_template (model_manifest_template "lifecycle_declaration" "Lifecycle Declaration"),
    continuant_template (model_manifest_template "constraint_declaration" "Constraint Declaration" (sections := ["Formal Declaration"])),
    continuant_template (model_manifest_template "validation_declaration" "Validation Declaration" (sections := ["Formal Declaration"]))
      "C224" "Imperative"]).map with_legacy_id

private def atom_template_at (scope : TemplateScope) (template : AtomTemplate) (sections : List String)
    (placement : ModelRelationFact) : Template :=
  { template_at template.token.toLower scope sections template.name placement with
    formal_language := template.formal_language }

def structure_templates : List Template :=
  let structure_entry := fun (template : AtomTemplate) placement =>
    atom_template_at .project template template.sections placement
  let component := structure_entry component_declaration_template component_declaration_template_parent
  let schema := fun template placement =>
    { structure_entry template placement with
      formal_section_languages := [("Formal Identity", .lean)] }
  [{ component with section_alternatives := [component.sections ++ [FormalSpecSection.solution.heading]] },
   structure_entry project_declaration_template project_declaration_template_parent,
   structure_entry declared_package_template declared_package_template_parent,
   structure_entry import_declaration_template import_declaration_template_parent,
   schema declared_schema_template declared_schema_template_parent,
   schema table_ddl_template table_ddl_template_parent,
   schema view_ddl_template view_ddl_template_parent,
   schema materialized_view_ddl_template materialized_view_ddl_template_parent].map
      fun template => with_legacy_id { template with viewpoint_branch := some structure_viewpoint_branch }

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
