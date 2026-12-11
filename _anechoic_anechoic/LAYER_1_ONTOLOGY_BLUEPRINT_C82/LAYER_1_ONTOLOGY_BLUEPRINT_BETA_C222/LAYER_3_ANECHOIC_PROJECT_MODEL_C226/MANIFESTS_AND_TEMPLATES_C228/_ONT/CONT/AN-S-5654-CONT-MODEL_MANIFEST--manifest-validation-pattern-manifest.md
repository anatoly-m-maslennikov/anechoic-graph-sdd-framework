---
Atom Family: SPEC
Atom ID: AN-S-5654
Context:
  Template: model_manifest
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

Manifest Validation Pattern Manifest

## Meaning

Each canonical Lean declaration type has one shared Model validator.
The compiler checks the source template and selects the validator by the elaborated type.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_pattern_manifest_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_template_scope_manifest
namespace Anechoic.Model

structure ManifestValidationRule where
  kind : Lean.Name
  scope : TemplateScope
  validator : Lean.Name

def manifest_validation_pattern : PatternManifest ManifestValidationRule where
  name := "Manifest Validation"
  rules := [
    ⟨`Anechoic.Model.Manifest, .model, `Anechoic.Model.manifest_validation⟩,
    ⟨`Anechoic.Model.PatternManifest, .model, `Anechoic.Model.pattern_manifest_validation⟩,
    ⟨`Anechoic.Model.Model, .model, `Anechoic.Model.model_manifest_validation⟩,
    ⟨`Anechoic.Model.ProjectModel, .model, `Anechoic.Model.project_model_manifest_validation⟩,
    ⟨`Anechoic.Model.Project, .project, `Anechoic.Model.project_manifest_validation⟩,
    ⟨`Anechoic.Model.Graph, .model, `Anechoic.Model.graph_manifest_validation⟩,
    ⟨`Anechoic.Model.Node, .model, `Anechoic.Model.node_manifest_validation⟩,
    ⟨`Anechoic.Model.PropertyManifest, .model, `Anechoic.Model.property_declaration_validation⟩,
    ⟨`Anechoic.Model.AxisManifest, .model, `Anechoic.Model.axis_manifest_validation⟩,
    ⟨`Anechoic.Model.InstanceConstraint, .model, `Anechoic.Model.instance_constraint_validation⟩,
    ⟨`Anechoic.Model.PopulationConstraint, .model, `Anechoic.Model.population_constraint_validation⟩,
    ⟨`Anechoic.Model.LifecycleManifest, .model, `Anechoic.Model.lifecycle_manifest_validation⟩,
    ⟨`Anechoic.Model.AllowedValue, .model, `Anechoic.Model.allowed_value_validation⟩,
    ⟨`Anechoic.RelationModel.Relation, .model, `Anechoic.RelationModel.relation_manifest_validation⟩,
    ⟨`Anechoic.RelationModel.RelationCounterpart, .model, `Anechoic.RelationModel.counterpart_manifest_validation⟩
  ]

end Anechoic.Model
```
