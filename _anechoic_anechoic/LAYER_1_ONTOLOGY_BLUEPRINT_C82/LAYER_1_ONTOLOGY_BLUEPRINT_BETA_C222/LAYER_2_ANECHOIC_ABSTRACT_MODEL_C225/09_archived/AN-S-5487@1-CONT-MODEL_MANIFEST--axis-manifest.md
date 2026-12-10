---
Atom Family: SPEC
Atom ID: AN-S-5487
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C225
State:
  Status: archived
  Version: 1
---

## Summary

Axis Manifest

## Meaning

An Axis classifies an entity along one dimension.
Every Axis value is a String. The Axis declares its Obligatoriness, Authority, and applicability.

## Formal Manifest

```lean
structure AxisAssignments where
  obligatoriness : String
  authority : String

structure AxisManifest where
  name : String
  axes : AxisAssignments
  rule : Option (ValueRule String) := none
  applies_to : Option (List String) := none

def AxisManifest.cardinality (axis : AxisManifest) : Cardinality :=
  if axis.axes.obligatoriness == "Mandatory" then exactly 1 else ⟨0, some 1⟩

def AxisManifest.value (axis : AxisManifest) : ValueDeclaration where
  format := String
  rule := axis.rule
  cardinality := exactly 1
  authority := some axis.axes.authority

def axis : Manifest where
  name := "Axis"
  parent := graph_parent.source
  parent_relation := is_contained_by
  axes := { authority := "SSOT", ontology_level := "Model" }

def axis_model_parent (axis : AxisManifest) (classifier : String) : ModelRelationFact :=
  ⟨classifier ++ "///" ++ axis.name, is_instantiation_of, classifier⟩
```
