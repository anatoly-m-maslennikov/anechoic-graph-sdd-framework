## Summary

Derived Property Manifest

## Meaning

A Derived Property Manifest declares a Property whose value authority is Derived.
The Property declaration supplies its direct owner, format, and cardinalities.

## Formal Manifest

```lean
def derived_property_manifest_parent : ModelRelationFact :=
  ⟨property_manifest_template_parent.source ++ "//Derived Property Manifest", is_narrower_than,
    property_manifest_template_parent.source⟩

def property_manifest_template_id (property : PropertyManifest) : String :=
  if property.value.authority == some "Derived" then "derived_property_manifest"
  else "property_manifest"
```
