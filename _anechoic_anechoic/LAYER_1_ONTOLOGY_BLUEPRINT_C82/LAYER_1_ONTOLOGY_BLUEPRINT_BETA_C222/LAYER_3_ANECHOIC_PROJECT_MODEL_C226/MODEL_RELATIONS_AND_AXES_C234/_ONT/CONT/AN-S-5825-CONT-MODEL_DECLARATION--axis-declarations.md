---
Atom Family: SPEC
Atom ID: AN-S-5825
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5825@3
  - AN-S-5825@2
  - AN-S-5825@1
State:
  Status: active
  Version: 4
---

## Summary

Axis Declarations

## Meaning

Describe declared Axes and place the Axis classifier under Graph.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_general_declaration_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_graph_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_contained_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_instantiation_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

structure AxisAssignments where
  obligatoriness : String
  authority : String

structure AxisDeclaration where
  name : String
  axes : AxisAssignments
  rule : Option (ValueRule String) := none
  applies_to : Option (List String) := none

end Anechoic.Model

namespace Anechoic.Model
open Anechoic.RelationModel

def AxisDeclaration.cardinality (axis : AxisDeclaration) : Cardinality :=
  if axis.axes.obligatoriness == "Mandatory" then exactly 1 else ⟨0, some 1⟩

def AxisDeclaration.value (axis : AxisDeclaration) : ValueDeclaration where
  format := String
  rule := axis.rule
  cardinality := exactly 1

end Anechoic.Model

namespace Anechoic.Model
open Anechoic.RelationModel

def axis : Declaration where
  name := "Axis"
  parent := graph_parent.source
  parent_relation := is_contained_by
  axes := { authority := "SSOT", ontology_level := "Model" }

def axis_model_parent (axis : AxisDeclaration) (classifier : String) : ModelRelationFact :=
  ⟨classifier ++ "///" ++ axis.name, is_instantiation_of, classifier⟩

end Anechoic.Model
```
