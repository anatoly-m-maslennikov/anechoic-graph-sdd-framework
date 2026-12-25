---
Atom Family: SPEC
Atom ID: AN-S-5824
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C227
State:
  Status: archived
  Version: 1
---

## Summary

Property Declarations

## Meaning

Declare named Properties and their Model rules. A parent Property can supply the allowed names of its children.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5647
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5789
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
structure PropertyRef where
  node : Option NodeRef
  path : List String
  deriving DecidableEq

def PropertyRef.child (owner : PropertyRef) (name : String) : PropertyRef :=
  ⟨owner.node, owner.path ++ [name]⟩

structure Property where
  name : String

def exactly (count : Nat) : Cardinality := ⟨count, some count⟩

inductive PropertyOwner where
  | node (ref : NodeRef)
  | property (ref : PropertyRef)
  deriving DecidableEq

inductive PropertySubject where
  | owned (owner : PropertyOwner)
  | global
  deriving DecidableEq

inductive ChildPropertyNames where
  | relation_catalog
  | closed_list (names : List String)
  deriving DecidableEq

structure PropertyManifest where
  property : Property
  subject : PropertySubject
  cardinality : Cardinality := ⟨0, some 1⟩
  value : ValueDeclaration
  after : Option PropertyRef := none
  child_names : Option ChildPropertyNames := none

structure AllowedValue (property : PropertyManifest) where
  value : property.value.format
  open_list : property.value.rule = some .open_list

def PropertyManifest.base (manifest : PropertyManifest) : Anechoic.AbstractModel.Property PropertySubject :=
  ⟨manifest.property.name, manifest.subject, manifest.value.format, manifest.value.cardinality⟩

def PropertyManifest.ref (manifest : PropertyManifest) : PropertyRef :=
  match manifest.subject with
  | .global => ⟨none, [manifest.property.name]⟩
  | .owned (.node node) => ⟨some node, [manifest.property.name]⟩
  | .owned (.property owner) => owner.child manifest.property.name

instance : Coe PropertyRef PropertySubject where
  coe ref := .owned (.property ref)

def PropertySubject.path : PropertySubject → List String
  | .owned (.property ref) => ref.path
  | .owned (.node _) | .global => []

def property_parent : ModelRelationFact :=
  ⟨"Property", is_contained_by, "Graph"⟩
```
