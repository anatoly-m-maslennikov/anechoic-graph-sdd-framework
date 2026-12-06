# Node Manifest

## Meaning

Declare the Node's direct Properties.
Atom requires Header and Content. Its identity refers to Header.Atom ID.

## Formal Manifest

```lean
structure NodeRef where
  name : String
  deriving DecidableEq

structure PropertyRef where
  node : Option NodeRef
  path : List String
  deriving DecidableEq

structure Node where
  ref : NodeRef
  properties : List String
  authority : Authority

def atom : Node where
  ref := ⟨"Atom"⟩
  properties := ["Header", "Content"]
  authority := .ssot

def atom_identity : PropertyRef :=
  ⟨some atom.ref, ["Header", "Atom ID"]⟩
```

## Model Constraints

```lean
def check_atom_declared_root_properties (node : Node) : Bool :=
  node.ref == atom.ref && node.properties.isPerm ["Header", "Content"]

private def atom_root_property_manifests (properties : List PropertyManifest) : List PropertyManifest :=
  properties.filter fun property =>
    match property.subject with
    | .owned (.node owner) => owner == atom.ref
    | _ => false

def check_atom_owned_root_properties (properties : List PropertyManifest) : Bool :=
  (atom_root_property_manifests properties).map (·.property.name) |>.isPerm ["Header", "Content"]

def check_atom_root_property_occurrences (properties : List PropertyManifest) : Bool :=
  (atom_root_property_manifests properties).all fun property =>
    property.cardinality == exactly 1
```
