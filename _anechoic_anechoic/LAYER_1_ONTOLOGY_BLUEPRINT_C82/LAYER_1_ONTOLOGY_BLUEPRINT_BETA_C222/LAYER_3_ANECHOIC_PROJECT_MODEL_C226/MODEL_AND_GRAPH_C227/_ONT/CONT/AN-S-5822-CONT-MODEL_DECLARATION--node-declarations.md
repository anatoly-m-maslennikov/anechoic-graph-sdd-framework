---
Atom Family: SPEC
Atom ID: AN-S-5822
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C227
  IS_REPLACEMENT_FOR:
  - AN-S-5822@1
State:
  Status: active
  Version: 2
---

## Summary

Node Declarations

## Meaning

Describe a Node declaration and its placement under Graph.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_graph_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_contained_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

abbrev NodeRef := Anechoic.AbstractModel.Node

def NodeRef.name (ref : NodeRef) : String := Anechoic.AbstractModel.Node.name ref

structure Node where
  ref : NodeRef
  properties : List String
  authority : String

end Anechoic.Model

namespace Anechoic.Model
open Anechoic.RelationModel

def node_parent : ModelRelationFact :=
  ⟨"Graph/Node", is_contained_by, graph.name⟩

end Anechoic.Model
```
