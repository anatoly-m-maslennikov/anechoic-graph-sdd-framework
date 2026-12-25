---
Atom Family: SPEC
Atom ID: AN-S-5686
Concern:
  Subject: Property
  Path: Graph
  Relation: IS_CONTAINED_BY
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C225
  IS_REPLACEMENT_FOR:
  - AN-S-5686@1
State:
  Status: archived
  Version: 2
---

## Summary

Property Manifest

## Meaning

Graph contains Property. A Property Manifest narrows Property Pattern Manifest to one permitted name and declares its value.
An owned Property refers to its direct owner's declaration. A global Property has Model scope.
Use `after` for the immediately preceding Property under the same owner. The first has no predecessor.
A named Property occurs at most once per owner. Presence is optional by default. Use `exactly 1` for mandatory presence.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5647
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5688
import Anechoic.Atoms.AN_S_5789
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

structure PropertyManifest where
  property : Property
  subject : PropertySubject
  cardinality : Cardinality := ⟨0, some 1⟩
  value : ValueDeclaration
  after : Option PropertyRef := none

structure AllowedValue (property : PropertyManifest) where
  value : property.value.format
  open_list : property.value.rule = some .open_list

def PropertyManifest.ref (manifest : PropertyManifest) : PropertyRef :=
  match manifest.subject with
  | .global => ⟨none, [manifest.property.name]⟩
  | .owned (.node node) => ⟨some node, [manifest.property.name]⟩
  | .owned (.property owner) => owner.child manifest.property.name

def PropertyManifest.toPropertyPattern (property : PropertyManifest) : PropertyPattern :=
  ⟨property.subject, [property.property.name], property.cardinality⟩

def property_parent : ModelRelationFact :=
  ⟨"Property", is_contained_by, "Graph"⟩
```
