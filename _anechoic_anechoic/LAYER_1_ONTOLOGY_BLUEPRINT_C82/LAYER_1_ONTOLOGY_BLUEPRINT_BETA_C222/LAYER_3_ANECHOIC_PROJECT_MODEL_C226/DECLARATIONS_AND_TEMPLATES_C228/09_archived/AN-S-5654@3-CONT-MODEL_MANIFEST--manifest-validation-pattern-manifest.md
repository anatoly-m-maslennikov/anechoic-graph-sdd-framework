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
  - AN-S-5654@1
  - AN-S-5654@2
State:
  Status: archived
  Version: 3
---

## Summary

Manifest Validation Pattern Manifest

## Meaning

Each canonical Lean declaration type has one shared Model validator.
The compiler checks the source template and selects the validator by the elaborated type.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5668
import Anechoic.Atoms.AN_S_5724
structure ManifestValidationRule where
  kind : Lean.Name
  scope : TemplateScope
  validator : Lean.Name

def manifest_validation_pattern : PatternManifest ManifestValidationRule where
  name := "Manifest Validation"
  rules := [
    ⟨``Manifest, .model, ``manifest_validation⟩,
    ⟨``PatternManifest, .model, ``pattern_manifest_validation⟩,
    ⟨``Model, .model, ``model_manifest_validation⟩,
    ⟨``ProjectModel, .model, ``project_model_manifest_validation⟩,
    ⟨``Project, .project, ``project_manifest_validation⟩,
    ⟨``Graph, .model, ``graph_manifest_validation⟩,
    ⟨``Node, .model, ``node_manifest_validation⟩,
    ⟨``PropertyManifest, .model, ``property_declaration_validation⟩,
    ⟨``AxisManifest, .model, ``axis_manifest_validation⟩,
    ⟨``InstanceConstraint, .model, ``instance_constraint_validation⟩,
    ⟨``PopulationConstraint, .model, ``population_constraint_validation⟩,
    ⟨``LifecycleManifest, .model, ``lifecycle_manifest_validation⟩,
    ⟨``PropertyPattern, .model, ``property_pattern_validation⟩,
    ⟨``AllowedValue, .model, ``allowed_value_validation⟩,
    ⟨``Relation, .model, ``relation_manifest_validation⟩,
    ⟨``RelationCounterpart, .model, ``counterpart_manifest_validation⟩
  ]
```
