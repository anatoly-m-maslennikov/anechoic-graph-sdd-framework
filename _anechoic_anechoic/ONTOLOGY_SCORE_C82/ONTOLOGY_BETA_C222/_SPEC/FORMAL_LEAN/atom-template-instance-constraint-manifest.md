# Atom Template Instance Constraint Manifest

## Meaning

Every Ticket selects a declared Template.
A Spec Atom uses Decision when it omits the Template.
Project Config inherits its Templates from the compiled Model.

## Formal Manifest

```lean
def spec_templates : List AtomTemplate :=
  [decision_template, component_manifest_template, component_seed_manifest_template,
    solution_template, policy_template, axiom_template, entry_manifest_template]

def ticket_templates : List AtomTemplate :=
  [task_template, epic_template, question_template, bug_template, problem_template,
    opportunity_template, risk_template, work_report_template]

def default_spec_template : AtomTemplate := decision_template

def AtomFamily.template_scope : AtomFamily → TemplateScope
  | .spec => .project
  | .ticket => .ticket
  | .project_config => .project_config

def atom_templates (family : AtomFamily) (model_config_templates : List AtomTemplate := []) :
    List AtomTemplate :=
  match family with
  | .spec => spec_templates
  | .ticket => ticket_templates
  | .project_config => model_config_templates

def default_atom_template (family : AtomFamily) (model_config_templates : List AtomTemplate := []) :
    Option AtomTemplate :=
  match family with
  | .spec => some default_spec_template
  | .ticket => none
  | .project_config => model_config_templates.find? (·.default)

def atom_template_catalog_valid (family : AtomFamily) (model_config_templates : List AtomTemplate := []) : Bool :=
  let templates := atom_templates family model_config_templates
  (templates.filter (·.default)).map AtomTemplate.ref ==
      ((default_atom_template family model_config_templates).toList.map AtomTemplate.ref) &&
    (templates.map AtomTemplate.ref).Nodup &&
    (templates.flatMap (fun template => template.token :: template.aliases)).Nodup &&
    templates.all (fun template => template.scope == family.template_scope &&
      !template.name.trimAscii.isEmpty && !template.token.trimAscii.isEmpty &&
      template.aliases.all (fun token => !token.trimAscii.isEmpty))

def atom_template_admitted (family : AtomFamily) (template : Option String)
    (model_config_templates : List AtomTemplate := []) : Bool :=
  match template with
  | some token => (atom_templates family model_config_templates).any (·.accepts token)
  | none => family == .project_config || (default_atom_template family model_config_templates).isSome

def atom_template_constraint (model_config_templates : List AtomTemplate := []) :
    InstanceConstraint (AtomFamily × Option String) where
  name := "Atom Template by Family"
  properties := [Atom.Header.family, Atom.Header.Context.template]
  holds := fun (family, template) => atom_template_admitted family template model_config_templates = true
```

## Formal Validation

```lean
#guard atom_template_catalog_valid .spec && atom_template_catalog_valid .ticket

example : atom_template_constraint.holds (.ticket, some "task") := rfl

example : ¬ atom_template_constraint.holds (.ticket, some "issue") := by
  change ¬ (atom_template_admitted .ticket (some "issue") = true)
  decide

example : ¬ atom_template_constraint.holds (.ticket, none) := by
  change ¬ (atom_template_admitted .ticket none = true)
  decide

example : atom_template_constraint.holds (.spec, none) := rfl

example : ¬ atom_template_constraint.holds (.spec, some "task") := by
  change ¬ (atom_template_admitted .spec (some "task") = true)
  decide

example : atom_template_constraint.holds (.project_config, none) := rfl

example : ¬ atom_template_constraint.holds (.project_config, some "task") := by
  change ¬ (atom_template_admitted .project_config (some "task") = true)
  decide
```
