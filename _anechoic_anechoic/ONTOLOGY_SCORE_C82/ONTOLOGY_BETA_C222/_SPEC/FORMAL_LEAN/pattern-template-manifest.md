# Pattern Manifest Template

## Meaning

A Pattern names a set of reusable rules.
The rule type defines what the Pattern applies to.

## Formal Manifest

```lean
structure PatternManifest (Rule : Type) where
  name : String
  rules : List Rule
```

## Formal Validation

```lean
def pattern_manifest_validation {Rule : Type} : Validation .model (PatternManifest Rule) where
  check := fun pattern =>
    Validation.require (!pattern.name.trimAscii.isEmpty) "Pattern name must not be blank" <|>
    Validation.require (!pattern.rules.isEmpty) "Pattern must declare at least one rule"
```
