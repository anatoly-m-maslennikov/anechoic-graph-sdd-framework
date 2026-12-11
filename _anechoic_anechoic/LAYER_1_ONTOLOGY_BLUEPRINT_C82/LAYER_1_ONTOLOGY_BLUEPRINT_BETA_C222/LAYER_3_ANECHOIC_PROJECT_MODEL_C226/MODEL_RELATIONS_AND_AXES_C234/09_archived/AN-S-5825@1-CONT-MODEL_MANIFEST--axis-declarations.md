---
Atom Family: SPEC
Atom ID: AN-S-5825
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
State:
  Status: archived
  Version: 1
---

## Summary

Axis Declarations

## Meaning

Describe declared Axes and place the Axis classifier under Graph.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5530
import Anechoic.Atoms.AN_S_5647
import Anechoic.Atoms.AN_S_5789
import Anechoic.Atoms.AN_S_5794
import Anechoic.Atoms.AN_S_5823
import Anechoic.Atoms.AN_S_5824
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
