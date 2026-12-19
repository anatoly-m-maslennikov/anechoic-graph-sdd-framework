---
Atom Family: SPEC
Atom ID: AN-S-5654
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5654@4
  - AN-S-5654@1
  - AN-S-5654@2
  - AN-S-5654@3
State:
  Status: active
  Version: 5
---

## Summary

Declaration Validation Pattern Declaration

## Meaning

Each canonical Lean declaration type has one shared Model validator.
The compiler checks the source template and selects the validator by the elaborated type.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_pattern_declaration_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_template_scope_declaration
namespace Anechoic.Model

structure DeclarationValidationRule where
  kind : Lean.Name
  scope : TemplateScope
  validator : Lean.Name

def declaration_validation_pattern : PatternDeclaration DeclarationValidationRule where
  name := "Declaration Validation"
  rules := [
    ⟨`Anechoic.Model.Declaration, .model, `Anechoic.Model.declaration_validation⟩,
    ⟨`Anechoic.Model.PatternDeclaration, .model, `Anechoic.Model.pattern_declaration_validation⟩,
    ⟨`Anechoic.Model.Model, .model, `Anechoic.Model.model_declaration_validation⟩,
    ⟨`Anechoic.Model.ProjectModel, .model, `Anechoic.Model.project_model_declaration_validation⟩,
    ⟨`Anechoic.Model.Project, .project, `Anechoic.Model.project_declaration_validation⟩,
    ⟨`Anechoic.Model.Graph, .model, `Anechoic.Model.graph_declaration_validation⟩,
    ⟨`Anechoic.Model.Node, .model, `Anechoic.Model.node_declaration_validation⟩,
    ⟨`Anechoic.Model.PropertyDeclaration, .model, `Anechoic.Model.property_declaration_validation⟩,
    ⟨`Anechoic.Model.AxisDeclaration, .model, `Anechoic.Model.axis_declaration_validation⟩,
    ⟨`Anechoic.Model.InstanceConstraint, .model, `Anechoic.Model.instance_constraint_validation⟩,
    ⟨`Anechoic.Model.PopulationConstraint, .model, `Anechoic.Model.population_constraint_validation⟩,
    ⟨`Anechoic.Model.LifecycleDeclaration, .model, `Anechoic.Model.lifecycle_declaration_validation⟩,
    ⟨`Anechoic.Model.AllowedValue, .model, `Anechoic.Model.allowed_value_validation⟩,
    ⟨`Anechoic.RelationModel.Relation, .model, `Anechoic.RelationModel.relation_declaration_validation⟩,
    ⟨`Anechoic.RelationModel.RelationCounterpart, .model, `Anechoic.RelationModel.counterpart_declaration_validation⟩
  ]

end Anechoic.Model
```
