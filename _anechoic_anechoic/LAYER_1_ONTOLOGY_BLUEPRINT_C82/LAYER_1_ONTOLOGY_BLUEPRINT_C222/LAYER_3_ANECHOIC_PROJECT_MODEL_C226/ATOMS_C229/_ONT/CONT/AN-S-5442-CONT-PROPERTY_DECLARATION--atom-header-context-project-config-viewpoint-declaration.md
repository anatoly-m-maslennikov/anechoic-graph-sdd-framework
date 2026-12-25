---
Atom Family: SPEC
Atom ID: AN-S-5442
Concern:
  Subject: Viewpoint
  Path: Atom.Header.Directive.Project Config
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5442@8
  - AN-S-5442@7
  - AN-S-5442@6
  - AN-S-5442@5
  - AN-S-5442@4
  - AN-S-5442@1
  - AN-S-5442@2
  - AN-S-5442@3
State:
  Status: active
  Version: 9
---

## Summary

Atom.Header.Context.Project Config.Viewpoint Declaration

## Meaning

Viewpoint identifies the Project Config's perspective.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_context_project_config_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Directive.«Project Config»

def viewpoint : PropertyDeclaration where
  property := ⟨"Viewpoint"⟩
  authority := "SSOT"
  subject := .owned (.property Atom.Header.Directive.project_config.ref)
  value := { format := String, cardinality := exactly 1 }

end Atom.Header.Directive.«Project Config»

end Anechoic.Model
```
