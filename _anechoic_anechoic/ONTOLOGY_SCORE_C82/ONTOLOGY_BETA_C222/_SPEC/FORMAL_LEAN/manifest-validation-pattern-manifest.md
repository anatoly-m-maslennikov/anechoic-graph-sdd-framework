# Manifest Validation Pattern Manifest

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
    ⟨``PatternManifest, .model, ``pattern_manifest_validation, ["manifest-validation-pattern-manifest.md"]⟩,
    ⟨``Model, .model, ``model_manifest_validation, ["model-manifest.md"]⟩,
    ⟨``ProjectModel, .model, ``project_model_manifest_validation, ["project-model-manifest.md"]⟩,
    ⟨``Project, .project, ``project_manifest_validation, ["project-manifest.md"]⟩,
    ⟨``Graph, .model, ``graph_manifest_validation, ["graph-manifest.md"]⟩,
    ⟨``Node, .model, ``node_manifest_validation, ["atom-manifest.md", "component-manifest.md"]⟩,
    ⟨``PropertyManifest, .model, ``property_declaration_validation, [
      "atom-header-manifest.md", "atom-header-state-manifest.md",
      "atom-header-state-status-manifest.md", "atom-header-state-version-manifest.md",
      "atom-header-atom-family-manifest.md", "atom-header-atom-id-manifest.md",
      "atom-header-concern-manifest.md", "atom-header-concern-path-manifest.md",
      "atom-header-concern-relation-manifest.md", "atom-header-concern-subject-manifest.md",
      "atom-header-container-manifest.md", "atom-header-context-manifest.md",
      "atom-header-context-template-manifest.md", "atom-content-manifest.md",
      "atom-content-summary-manifest.md", "relations-property-manifest.md",
      "relation-property-manifest.md", "blocks-property-manifest.md"]⟩,
    ⟨``AxisManifest, .model, ``axis_manifest_validation, [
      "axis-requirement-manifest.md", "graph-scope-axis-manifest.md", "authority-axis-manifest.md",
      "lens-axis-manifest.md",
      "temporality-axis-manifest.md",
      "control-flow-axis-manifest.md", "perspective-axis-manifest.md",
      "functional-axis-manifest.md", "transitive-axis-manifest.md"]⟩,
    ⟨``InstanceConstraint, .model, ``instance_constraint_validation, [
      "atom-status-instance-constraint-manifest.md", "atom-template-instance-constraint-manifest.md"]⟩,
    ⟨``PopulationConstraint, .model, ``population_constraint_validation, [
      "atom-revision-identity-population-constraint-manifest.md",
      "current-atom-population-constraint-manifest.md"]⟩,
    ⟨``PropertyPattern, .model, ``property_pattern_validation, ["atom-relation-pattern-manifest.md"]⟩,
    ⟨``AllowedValue, .model, ``allowed_value_validation, []⟩,
    ⟨``Relation, .model, ``relation_manifest_validation, []⟩,
    ⟨``IsCounterpartOf, .model, ``counterpart_manifest_validation, []⟩
  ]
```

## Formal Validation

```lean
def manifest_validation_rules_issue (rules : List ManifestValidationRule) : Option String :=
  Validation.require (decide (rules.map (·.kind)).Nodup)
    "Each Manifest template must have exactly one validator" <|>
  Validation.require (decide (rules.flatMap (·.manifests)).Nodup)
    "A concrete Manifest can name only one template" <|>
  Validation.require (rules.all fun rule => !rule.kind.isAnonymous && !rule.validator.isAnonymous)
    "Each rule must name a Manifest template and its validator" <|>
  Validation.require (rules.all fun rule => rule.scope == (if rule.kind == ``Project then .project else .model))
    "A Manifest template must have its declared Model or Project scope"

#guard (manifest_validation_rules_issue manifest_validation_pattern.rules).isNone
```
