---
Atom Family: SPEC
Atom ID: AN-S-5867
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
State:
  Status: active
  Version: 1
---

## Summary

Import Declaration Template Declaration

## Meaning

An Import Declaration describes one Endpoint called through an imported symbol.
Formal Identity names the owner. Formal Access defines access. Formal Contract
names the callable, requests, replies, and effects. Formal Solution binds it.
The imported library supplies the implementation.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_template_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_declared_package_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_template_scope_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def import_declaration_template : AtomTemplate where
  name := "Import Declaration"
  scope := .project
  parent := declared_package_template.ref
  token := "import_declaration"
  sections := declared_package_template.sections

def import_declaration_template_parent : ModelRelationFact :=
  ⟨import_declaration_template.ref.name, is_narrower_than, import_declaration_template.parent.name⟩

end Anechoic.Model
```
