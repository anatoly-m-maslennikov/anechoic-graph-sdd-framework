# Property Pattern Manifest

## Meaning

A Property Pattern declares an owner and the names permitted for its direct Properties.
Each concrete Property has its own Manifest.

## Formal Manifest

```lean
structure PropertyPattern where
  owner : PropertyRef
  names : List String

def PropertyPattern.accepts (pattern : PropertyPattern) (property : PropertyManifest) : Bool :=
  decide (property.subject = .owned (.property pattern.owner)) &&
    pattern.names.contains property.property.name
```

## Formal Validation

```lean
theorem property_pattern_accepts_only_declared_names (pattern : PropertyPattern)
    (property : PropertyManifest) (accepted : pattern.accepts property = true) :
    property.subject = .owned (.property pattern.owner) ∧ property.property.name ∈ pattern.names := by
  simpa [PropertyPattern.accepts] using accepted
```

```lean
def property_pattern_validation : Validation .model PropertyPattern where
  check := fun pattern =>
    Validation.require (!pattern.owner.path.isEmpty) "Property Pattern must name its owner" <|>
    Validation.require
      (pattern.names.all (fun name => !name.trimAscii.isEmpty) && decide pattern.names.Nodup)
      "Property Pattern names must be distinct and nonblank"

def property_pattern_catalog_issue (patterns : List PropertyPattern)
    (properties : List PropertyManifest) : Option String := do
  if let some pattern := patterns.find? (fun pattern =>
      !(properties.any fun property => decide (property.ref = pattern.owner))) then
    return s!"Unknown Property Pattern owner {pattern.owner.path}"
  if !(decide (patterns.map PropertyPattern.owner).Nodup) then
    return "Multiple Property Patterns for one owner"
  if let some property := properties.find? (fun property =>
      patterns.any fun pattern =>
        decide (property.subject = .owned (.property pattern.owner)) && !pattern.accepts property) then
    return s!"Property Pattern refuses {property.ref.path}"
  none
```
