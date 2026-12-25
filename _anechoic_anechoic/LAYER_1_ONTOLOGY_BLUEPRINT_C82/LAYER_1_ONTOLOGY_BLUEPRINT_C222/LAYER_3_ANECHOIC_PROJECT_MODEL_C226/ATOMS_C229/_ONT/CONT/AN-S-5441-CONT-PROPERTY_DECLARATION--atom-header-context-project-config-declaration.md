---
Atom Family: SPEC
Atom ID: AN-S-5441
Concern:
  Subject: Project Config
  Path: Atom.Header.Directive
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5441@8
  - AN-S-5441@7
  - AN-S-5441@6
  - AN-S-5441@5
  - AN-S-5441@4
  - AN-S-5441@1
  - AN-S-5441@2
  - AN-S-5441@3
State:
  Status: active
  Version: 9
---

## Summary

Atom.Header.Context.Project Config Declaration

## Meaning

Project Config groups Context Properties for that role.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_context_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Directive

def project_config : PropertyDeclaration where
  property := ⟨"Project Config"⟩
  authority := "SSOT"
  subject := .owned (.property Atom.Header.directive.ref)
  after := some (Atom.Header.directive.ref.child "Asset")
  value := { cardinality := exactly 0 }

end Atom.Header.Directive

end Anechoic.Model
```
