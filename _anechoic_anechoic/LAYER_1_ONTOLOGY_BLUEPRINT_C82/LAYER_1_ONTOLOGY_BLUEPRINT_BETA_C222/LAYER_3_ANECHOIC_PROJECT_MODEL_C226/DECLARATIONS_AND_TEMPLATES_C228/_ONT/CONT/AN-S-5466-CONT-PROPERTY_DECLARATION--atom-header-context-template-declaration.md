---
Atom Family: SPEC
Atom ID: AN-S-5466
Concern:
  Subject: Template
  Path: Atom.Header.Directive
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5466@8
  - AN-S-5466@7
  - AN-S-5466@6
  - AN-S-5466@5
  - AN-S-5466@4
  - AN-S-5466@1
  - AN-S-5466@2
  - AN-S-5466@3
State:
  Status: active
  Version: 9
---

## Summary

Atom.Header.Context.Template Declaration

## Meaning

Template names the template applied to the Atom.
The template determines its sections.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_context_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Directive

def template : PropertyDeclaration where
  property := ⟨"Template"⟩
  authority := "SSOT"
  subject := .owned (.property Atom.Header.directive.ref)
  value := { format := String, cardinality := exactly 1 }

end Atom.Header.Directive

end Anechoic.Model
```
