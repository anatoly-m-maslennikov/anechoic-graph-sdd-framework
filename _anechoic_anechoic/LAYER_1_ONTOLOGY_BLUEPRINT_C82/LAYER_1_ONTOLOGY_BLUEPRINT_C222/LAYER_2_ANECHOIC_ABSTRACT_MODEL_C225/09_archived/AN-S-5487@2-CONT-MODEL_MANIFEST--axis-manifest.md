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
  IS_REPLACEMENT_FOR:
  - AN-S-5487@1
State:
  Status: archived
  Version: 2
---

## Summary

Axis Manifest

## Meaning

An Axis classifies an entity along one dimension.
Every Axis value is a String. The Axis declares its Obligatoriness, Authority, and applicability.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5530
import Anechoic.Atoms.AN_S_5647
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5789
import Anechoic.Atoms.AN_S_5794
namespace Anechoic.RelationModel

def authority_values : List String := ["SSOT", "Derived"]

end Anechoic.RelationModel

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
