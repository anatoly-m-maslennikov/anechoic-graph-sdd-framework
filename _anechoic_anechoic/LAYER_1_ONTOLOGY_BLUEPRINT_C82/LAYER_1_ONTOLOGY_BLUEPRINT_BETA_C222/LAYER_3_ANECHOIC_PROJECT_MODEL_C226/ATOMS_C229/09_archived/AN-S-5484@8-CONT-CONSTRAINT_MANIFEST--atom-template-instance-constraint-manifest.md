---
Atom Family: SPEC
Atom ID: AN-S-5484
Context:
  Template: constraint_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5484@7
  - AN-S-5484@6
  - AN-S-5484@5
  - AN-S-5484@4
  - AN-S-5484@1
  - AN-S-5484@2
  - AN-S-5484@3
State:
  Status: archived
  Version: 8
---

## Summary

Atom Template Instance Constraint Manifest

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5458
import Anechoic.Atoms.AN_S_5459
import Anechoic.Atoms.AN_S_5466
import Anechoic.Atoms.AN_S_5485
import Anechoic.Atoms.AN_S_5649
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5708
import Anechoic.Atoms.AN_S_5709
import Anechoic.Atoms.AN_S_5710
import Anechoic.Atoms.AN_S_5711
import Anechoic.Atoms.AN_S_5712
import Anechoic.Atoms.AN_S_5714
import Anechoic.Atoms.AN_S_5715
import Anechoic.Atoms.AN_S_5716
import Anechoic.Atoms.AN_S_5718
import Anechoic.Atoms.AN_S_5724
import Anechoic.Atoms.AN_S_5728
import Anechoic.Atoms.AN_S_5729
import Anechoic.Atoms.AN_S_5730
import Anechoic.Atoms.AN_S_5731
import Anechoic.Atoms.AN_S_5732
import Anechoic.Atoms.AN_S_5734
import Anechoic.Atoms.AN_S_5736
import Anechoic.Atoms.AN_S_5737
import Anechoic.Atoms.AN_S_5738
import Anechoic.Atoms.AN_S_5740
import Anechoic.Atoms.AN_S_5741
import Anechoic.Atoms.AN_S_5744
import Anechoic.Atoms.AN_S_5745
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
import Anechoic.Atoms.AN_S_5824
def abstract_atom_kinds : List ModelRelationFact :=
  [spec_manifest_parent, structure_manifest_parent, model_manifest_parent, entity_manifest_parent,
    ticket_atom_parent, ticket_asset_parent]

def spec_templates : List AtomTemplate :=
  [decision_template, component_manifest_template, project_manifest_template, endpoint_manifest_template,
    solution_template, policy_template, axiom_template, entry_manifest_template]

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
```

### Meaning

Specification, Issue, and Asset require a declared Template. A Task with a known Model kind can omit it.
Project Config inherits its Templates from the compiled Model.
