---
Atom Family: SPEC
Atom ID: AN-S-5444
Concern:
  Subject: Specification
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
  - AN-S-5444@8
  - AN-S-5444@7
  - AN-S-5444@6
  - AN-S-5444@5
  - AN-S-5444@4
  - AN-S-5444@1
  - AN-S-5444@2
  - AN-S-5444@3
State:
  Status: active
  Version: 9
---

## Summary

Atom.Header.Context.Specification Declaration

## Meaning

Specification groups Context Properties for that role.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_context_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Directive

def specification : PropertyDeclaration where
  property := ⟨"Specification"⟩
  authority := "SSOT"
  subject := .owned (.property Atom.Header.directive.ref)
  after := some (Atom.Header.directive.ref.child "Template")
  value := { cardinality := exactly 0 }

end Atom.Header.Directive

end Anechoic.Model
```
