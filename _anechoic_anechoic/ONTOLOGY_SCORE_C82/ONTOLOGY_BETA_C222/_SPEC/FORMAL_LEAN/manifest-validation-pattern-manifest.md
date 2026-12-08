## Summary

Manifest Validation Pattern Manifest

## Meaning

Each Manifest template selects a shared Model validation.
The compiler applies that validation to every declaration of the template.

## Formal Manifest

```lean
structure ManifestValidationRule where
  kind : Lean.Name
  scope : TemplateScope
  validator : Lean.Name
  manifests : List String

def manifest_validation_pattern : PatternManifest ManifestValidationRule where
  name := "Manifest Validation"
  rules := [
    ⟨``Manifest, .model, ``manifest_validation, ["meta-axis-manifest.md"]⟩,
    ⟨``PatternManifest, .model, ``pattern_manifest_validation, ["manifest-validation-pattern-manifest.md",
      "realization-classification-manifest.md"]⟩,
    ⟨``Model, .model, ``model_manifest_validation, ["model-manifest.md"]⟩,
    ⟨``ProjectModel, .model, ``project_model_manifest_validation, ["project-model-manifest.md"]⟩,
    ⟨``Project, .project, ``project_manifest_validation, ["project-manifest.md"]⟩,
    ⟨``Graph, .model, ``graph_manifest_validation, ["graph-manifest.md"]⟩,
    ⟨``Node, .model, ``node_manifest_validation, ["atom-manifest.md", "component-manifest.md",
      "artifact-model-manifest.md", "ssot-artifact-model-manifest.md", "executable-file-model-manifest.md",
      "source-code-file-model-manifest.md", "compiled-binary-file-model-manifest.md",
      "realization-model-manifest.md", "content-artifacts-model-manifest.md", "realization-structure-model-manifest.md",
      "asset-model-manifest.md", "module-model-manifest.md", "prompt-model-manifest.md",
      "programmatic-module-model-manifest.md", "tests-module-model-manifest.md", "agentic-module-model-manifest.md",
      "package-model-manifest.md", "unit-model-manifest.md", "asset-package-model-manifest.md",
      "project-realization-model-manifest.md", "agentic-package-model-manifest.md",
      "programmatic-package-model-manifest.md", "tests-package-model-manifest.md", "component-package-model-manifest.md"]⟩,
    ⟨``PropertyManifest, .model, ``property_declaration_validation, [
      "atom-header-manifest.md", "atom-header-state-manifest.md",
      "atom-header-state-status-manifest.md", "atom-header-state-version-manifest.md",
      "atom-header-atom-family-manifest.md", "atom-header-atom-id-manifest.md",
      "atom-header-concern-manifest.md", "atom-header-concern-path-manifest.md",
      "atom-header-concern-relation-manifest.md", "atom-header-concern-subject-manifest.md",
      "atom-header-container-manifest.md", "atom-header-context-manifest.md",
      "atom-header-context-template-manifest.md", "atom-content-manifest.md",
      "atom-content-summary-manifest.md", "relations-property-manifest.md",
      "component-name-manifest.md", "component-id-manifest.md", "component-ordering-manifest.md",
      "component-layer-manifest.md", "component-language-manifest.md",
      "module-language-manifest.md", "unit-form-manifest.md", "component-execution-manifest.md",
      "atom-derived-manifest.md", "atom-header-derived-manifest.md", "atom-header-derived-ref-id-manifest.md",
      "atom-derived-carrier-manifest.md", "atom-derived-carrier-file-manifest.md", "atom-derived-carrier-file-path-manifest.md",
      "atom-derived-carrier-file-name-manifest.md", "atom-header-context-scope-manifest.md"]⟩,
    ⟨``AxisManifest, .model, ``axis_manifest_validation, [
      "obligatoriness-axis-manifest.md", "graph-scope-axis-manifest.md", "authority-axis-manifest.md",
      "viewpoint-axis-manifest.md",
      "temporality-axis-manifest.md",
      "control-flow-axis-manifest.md", "perspective-axis-manifest.md",
      "functional-axis-manifest.md", "transitive-axis-manifest.md"]⟩,
    ⟨``InstanceConstraint, .model, ``instance_constraint_validation, [
      "atom-status-instance-constraint-manifest.md", "atom-template-instance-constraint-manifest.md",
      "component-layer-constraint-manifest.md",
      "ticket-scope-instance-constraint-manifest.md"]⟩,
    ⟨``PopulationConstraint, .model, ``population_constraint_validation, [
      "atom-revision-identity-population-constraint-manifest.md",
      "current-atom-population-constraint-manifest.md"]⟩,
    ⟨``PropertyPattern, .model, ``property_pattern_validation, ["atom-relation-pattern-manifest.md"]⟩,
    ⟨``AllowedValue, .model, ``allowed_value_validation, []⟩,
    ⟨``Relation, .model, ``relation_manifest_validation, []⟩,
    ⟨``RelationCounterpart, .model, ``counterpart_manifest_validation, []⟩
  ]
```
