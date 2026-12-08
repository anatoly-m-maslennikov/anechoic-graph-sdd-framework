# Anechoic Model Manifest

## Meaning

The Anechoic Model is the root of the ontology.
Each entity has one local name, unique within its parent namespace.
Its qualified name identifies it and supplies the source of its direct parent relation.

## Formal Manifest

```lean
def anechoic_model : Model where
  name := "Anechoic Model"
  address := "Model"
```

## Formal Validation

```lean
#guard (model_manifest_validation.check anechoic_model).isNone

def model_qualified_name_validation : Validation .model (List Lean.Name) where
  check := fun names =>
    let initial : Lean.NameSet × Option Lean.Name := ({}, none)
    let (_, duplicate) := names.foldl (fun (seen, duplicate) name =>
      if seen.contains name then (seen, duplicate.or (some name))
      else (seen.insert name, duplicate)) initial
    duplicate.map (fun name => s!"Duplicate qualified Model name {name}")

#guard (model_qualified_name_validation.check [`Graph.Node, `Carrier.Node]).isNone
#guard (model_qualified_name_validation.check [`Graph.Node, `Graph.Node]).isSome
```

```lean
example : [graph_parent, actor_parent, carrier_parent, filesystem_parent, file_parent,
    folder_parent, database_parent, database_record_parent, anechoic_lean_edsl_parent,
    node_parent, relation_parent, property_parent, model_property_parent, axis_parent,
    meta_axis.parent_fact, axis_requirement_parent, graph_scope_parent, authority_parent,
    lens_parent, temporality_parent, control_flow_parent,
    perspective_parent, functional_parent, transitive_parent].map
    (fun fact => (fact.source, fact.relation.name, fact.target)) = [
    ("Graph", "IS_CONTAINED_BY", "Model"),
    ("Actor", "IS_CONTAINED_BY", "Model"),
    ("Carrier", "IS_CONTAINED_BY", "Model"),
    ("Carrier/Filesystem", "IS_CONTAINED_BY", "Carrier"),
    ("Carrier/Filesystem/File", "IS_CONTAINED_BY", "Carrier/Filesystem"),
    ("Carrier/Filesystem/Folder", "IS_CONTAINED_BY", "Carrier/Filesystem"),
    ("Carrier/Database", "IS_CONTAINED_BY", "Carrier"),
    ("Carrier/Database/Database Record", "IS_CONTAINED_BY", "Carrier/Database"),
    ("Model/Anechoic Lean eDSL", "IS_CONTAINED_BY", "Model"),
    ("Graph/Node", "IS_CONTAINED_BY", "Graph"),
    ("Graph/Relation", "IS_CONTAINED_BY", "Graph"),
    ("Property", "IS_CONTAINED_BY", "Graph"),
    ("Model Property", "IS_NARROWER_THAN", "Property"),
    ("Graph/Axis", "IS_CONTAINED_BY", "Graph"),
    ("Graph/Axis//Meta Axis", "IS_NARROWER_THAN", "Graph/Axis"),
    ("Graph/Axis//Meta Axis//Requirement", "IS_NARROWER_THAN", "Graph/Axis//Meta Axis"),
    ("Graph/Axis//Graph Scope", "IS_NARROWER_THAN", "Graph/Axis"),
    ("Graph/Axis//Authority", "IS_NARROWER_THAN", "Graph/Axis"),
    ("Graph/Axis//Lens", "IS_NARROWER_THAN", "Graph/Axis"),
    ("Graph/Axis//Temporality", "IS_NARROWER_THAN", "Graph/Axis"),
    ("Graph/Axis//Control Flow", "IS_NARROWER_THAN", "Graph/Axis"),
    ("Graph/Axis//Perspective", "IS_NARROWER_THAN", "Graph/Axis"),
    ("Graph/Axis//Functional", "IS_NARROWER_THAN", "Graph/Axis"),
    ("Graph/Axis//Transitive", "IS_NARROWER_THAN", "Graph/Axis")
  ] := rfl

example : [graph_parent, actor_parent, carrier_parent, filesystem_parent, file_parent,
    folder_parent, database_parent, database_record_parent, anechoic_lean_edsl_parent,
    node_parent, relation_parent, property_parent, axis_parent].all
    (fun fact => fact.relation.endpoints.any fun pair =>
      pair.source.allowed_types.contains fact.source && pair.target.allowed_types.contains fact.target)
    = true := by decide

example : anechoic_lean_edsl_parent.relation.endpoints.any (fun pair =>
    (pair.source.allowed_types ++ pair.target.allowed_types).any
      ["Graph/eDSL", "Graph/eDSL/Classes", "Graph/eDSL/Functions",
       "Graph/eDSL/Classes/Format", "Graph/eDSL/Classes/Cardinality"].contains) = false := by decide

example : anechoic_lean_edsl_parent.relation.endpoints.any (fun pair =>
    pair.source.allowed_types.contains anechoic_lean_edsl_parent.source &&
    pair.target.allowed_types.contains "Graph") = false := by decide
```
