# Authority Property Manifest

## Meaning

Authority is a global instance of Model Property.
Each Authority assignment holds one value, SSOT or Derived.

## Formal Manifest

```lean
def authority_property : PropertyManifest where
  property := ⟨"Authority"⟩
  subject := .global
  cardinality := exactly 1
  value := {
    value_type := Authority
    cardinality := exactly 1
    allowed_values := some [.ssot, .derived]
  }

def authority_parent : ModelRelationFact :=
  ⟨authority_property.property.name, is_instance_of, "Model Property"⟩
```
