import model_manifests

namespace Anechoic.Model.Stage2

inductive TemplateScope where
  | model | project | ticket
  deriving DecidableEq, Repr

structure Template where
  id : String
  scope : TemplateScope
  sections : List String
  deriving DecidableEq, Repr

def entity_manifest_kinds : List String := ["node", "relation", "property", "axis"]

def model_templates : List Template :=
  entity_manifest_kinds.flatMap (fun kind => [
    ⟨kind ++ "_manifest", .model, ["Meaning", "Formal Manifest"]⟩,
    ⟨kind ++ "_pattern_manifest", .model, ["Meaning", "Formal Manifest"]⟩]) ++ [
    ⟨"manifest", .model, ["Meaning", "Formal Manifest"]⟩,
    ⟨"model_manifest", .model, ["Meaning", "Formal Manifest"]⟩,
    ⟨"project_model_manifest", .model, ["Meaning", "Formal Manifest"]⟩,
    ⟨"workflow_manifest", .model, ["Meaning", "Formal Manifest"]⟩,
    ⟨"constraint_manifest", .model, ["Formal Manifest"]⟩,
    ⟨"validation_manifest", .model, ["Formal Manifest"]⟩]

def project_templates : List Template := [
  ⟨"decision", .project, ["Decision", "Details"]⟩,
  ⟨"component_manifest", .project, ["Purpose", "Formal Identity", "Formal Boundaries", "Formal Contract"]⟩,
  ⟨"solution", .project, ["Purpose", "Formal Endpoints", "Formal Solution"]⟩,
  ⟨"endpoint_manifest", .project, ["Purpose", "Formal Identity", "Formal Contract", "Formal Solution"]⟩,
  ⟨"policy", .project, ["Policy", "Details"]⟩,
  ⟨"axiom", .project, ["Axiom", "Example"]⟩]

def ticket_templates : List Template := [
  ⟨"task", .ticket, ["Task", "Decomposition", "Definition of Done"]⟩,
  ⟨"issue", .ticket, ["Issue", "Details"]⟩,
  ⟨work_report_template.token, .ticket, ["Work log", "Resolution"]⟩,
  ⟨analysis_report_template.token, .ticket, ["Topic", "Approach", "Results"]⟩,
  ⟨spec_proposal_template.token, .ticket, ["Scope", "Proposal", "Details"]⟩]

def ticket_template_parent (template : Template) : String :=
  let declared := Anechoic.Model.ticket_templates.find? (·.token == template.id)
  (declared.map (·.parent.name)).getD ticket_atom_parent.source

def templates_for (family : AtomFamily) (scope : TemplateScope) : List Template :=
  match family, scope with
  | .spec, .model | .project_config, .model => model_templates
  | .spec, .project => project_templates
  | .ticket, .ticket => ticket_templates
  | _, _ => []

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

#guard ontology_viewpoints == ["ONT/CONT", "ONT/OCCU"]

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
