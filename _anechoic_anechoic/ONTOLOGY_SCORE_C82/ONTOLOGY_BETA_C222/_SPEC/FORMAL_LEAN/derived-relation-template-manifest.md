## Summary

Derived Relation Manifest

## Meaning

A Derived Relation Manifest declares a computed Relation or the reverse of an existing Relation.
The declaration supplies its endpoint pairs and derivation.

## Formal Manifest

```lean
def derived_relation_manifest_parent : ModelRelationFact :=
  let parent := entity_manifest_parent.source ++ "//Relation Manifest"
  ⟨parent ++ "//Derived Relation Manifest", is_narrower_than, parent⟩

def relation_manifest_template_id (relation : Relation) : String :=
  if relation.authority == "Derived" then "derived_relation_manifest"
  else "relation_manifest"
```
