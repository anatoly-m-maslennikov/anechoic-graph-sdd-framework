---
Atom Family: SPEC
Atom ID: AN-S-5484
Context:
  Template: constraint_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5484@14
  - AN-S-5484@13
  - AN-S-5484@12
  - AN-S-5484@11
  - AN-S-5484@10
  - AN-S-5484@9
  - AN-S-5484@8
  - AN-S-5484@7
  - AN-S-5484@6
  - AN-S-5484@5
  - AN-S-5484@4
  - AN-S-5484@1
  - AN-S-5484@2
  - AN-S-5484@3
State:
  Status: active
  Version: 15
---

## Summary

Atom Template Instance Constraint Declaration

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_atom_family_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.property_declaration_atom_header_context_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_template_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.constraint_declaration_instance_constraint_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_axiom_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_component_declaration_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_decision_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_declared_package_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_table_ddl_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_declared_schema_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_materialized_view_ddl_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_import_declaration_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_view_ddl_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_specification_declaration_group_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_policy_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_method_standard_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_behavior_trait_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_project_declaration_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_solution_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_template_scope_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_analysis_report_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_ticket_asset_group_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_ticket_atom_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_bug_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_epic_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_ticket_issue_group_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_opportunity_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_problem_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_question_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_risk_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_spec_proposal_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_task_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_work_report_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def abstract_atom_kinds : List ModelRelationFact :=
  [spec_declaration_parent, structure_declaration_parent, model_declaration_parent, entity_declaration_parent,
    ticket_atom_parent, ticket_asset_parent]

def spec_templates : List AtomTemplate :=
  [decision_template, component_declaration_template, project_declaration_template, declared_package_template, declared_schema_template, table_ddl_template,
    solution_template, policy_template, method_standard_template, behavior_trait_template,
    axiom_template, import_declaration_template, view_ddl_template, materialized_view_ddl_template]

def ticket_templates : List AtomTemplate :=
  [task_template, epic_template, issue_template, question_template, bug_template, problem_template,
    opportunity_template, risk_template, work_report_template, analysis_report_template,
    spec_proposal_template]

def default_spec_template : AtomTemplate := decision_template

def AtomFamily.template_scope : AtomFamily → TemplateScope
  | .spec => .project
  | .ticket => .ticket
  | .project_config => .project_config

def atom_templates (family : AtomFamily) (model_config_templates : List AtomTemplate := []) :
    List AtomTemplate :=
  let canonical := match family with
    | .spec => spec_templates
    | .ticket => ticket_templates
    | .project_config => []
  canonical ++ model_config_templates.filter (·.scope == family.template_scope)

def default_atom_template (family : AtomFamily) (model_config_templates : List AtomTemplate := []) :
    Option AtomTemplate :=
  match family with
  | .spec => some default_spec_template
  | .ticket => none
  | .project_config => (atom_templates family model_config_templates).find? (·.default)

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
  | none => family == .project_config

def atom_role_requires_template (role : String) : Bool :=
  ["Specification", "Issue", "Asset"].contains role

def atom_template_constraint (model_config_templates : List AtomTemplate := []) :
    InstanceConstraint (AtomFamily × String × Option String) where
  name := "Atom Template by Family"
  properties := [Atom.Header.Identity.role, Atom.Header.Directive.template]
  holds := fun (family, role, template) =>
    (if template.isNone then !atom_role_requires_template role
      else atom_template_admitted family template model_config_templates) = true

end Anechoic.Model
```

### Meaning

Specification, Issue, and Asset require a declared Template. A Task with a known Model kind can omit it.
Project Config can add Templates to any Atom family in the Project Model.
The compiled Model resolves each Template in its declared family.
