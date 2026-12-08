# Node Manifest

## Meaning

Graph contains Node.
A Node lists its direct Properties.

## Formal Manifest

```lean
structure NodeRef where
  name : String
  deriving DecidableEq

structure Node where
  ref : NodeRef
  properties : List String
  authority : String
```

```lean
def node_parent : ModelRelationFact :=
  ⟨"Graph/Node", is_contained_by, "Graph"⟩
```

## Formal Validation

```lean
private def node_declares_root (node : Node) (property : PropertyManifest) : Bool :=
  node.properties.contains property.property.name

private def check_root_property (path : System.FilePath) (name : Name) (property : Expr)
    (node_refs : Array (Name × Expr)) (owner : Expr) : MetaM Unit := do
  let some node ← resolve_reference node_refs owner
    | throwError "{path}: {name}: unknown Node owner"
  let declared ← normalize_value (mkApp2 (mkConst ``node_declares_root) (mkConst node) property)
  unless ← Meta.isDefEq declared (toExpr true) do
    throwError "{path}: {name}: Property is absent from the root Properties of {node}"
```

```lean
def node_manifest_validation : Validation .model Node where
  check := fun node =>
    Validation.require (!node.ref.name.trimAscii.isEmpty) "Node name must not be blank" <|>
    Validation.require (authority_values.contains node.authority) "Node Authority must be SSOT or Derived" <|>
    Validation.require (node.properties.all fun name => !name.trimAscii.isEmpty)
      "root Property names must not be blank" <|>
    Validation.require (node.properties.all fun name => !name.contains '.')
      "root Properties must be labels without a nested path" <|>
    Validation.require (decide node.properties.Nodup) "root Property names must be unique"
```

```lean
theorem node_parent_is_graph :
    (node_parent.relation.name, node_parent.target) = (is_contained_by.name, graph.name) := rfl
```
