---
Atom Family: SPEC
Atom ID: AN-S-5828
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5828@2
  - AN-S-5828@1
State:
  Status: active
  Version: 3
---

## Summary

Instance Domain Classification

## Meaning

Resolve the instance domain from the compiled Model ancestry.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_realization_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_specification_atom_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_ticket_atom_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_child_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_contained_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def instance_endpoint_domain (parents : Std.HashMap String (String × String))
    (template_domain : String → Option InstanceDomain) (classifier : String) : InstanceDomain := Id.run do
  let mut current := classifier
  let mut inherits_family := true
  for _ in [:parents.size + 1] do
    let some (parent, relation) := parents[current]? | return .generic
    if current == realization.ref.name then return .realization
    if inherits_family then
      if let some domain := template_domain current then return domain
      if current == spec_atom_family.node_ref.name then return .spec
      if current == ticket_atom_family.node_ref.name then return .ticket
    unless [is_narrower_than.name, is_contained_by.name, is_child_of.name].contains relation do
      return .generic
    inherits_family := inherits_family && relation == is_narrower_than.name
    current := parent
  return .generic

end Anechoic.Model
```
