---
Atom Family: SPEC
Atom ID: AN-S-5454
Concern:
  Subject: Name
  Path: Atom.Header.Carrier.File
  Relation: IS_PROPERTY_OF
Context:
  Template: derived_property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5454@8
  - AN-S-5454@7
  - AN-S-5454@6
  - AN-S-5454@5
  - AN-S-5454@4
  - AN-S-5454@1
  - AN-S-5454@2
  - AN-S-5454@3
State:
  Status: active
  Version: 9
---

## Summary

Name Property Declaration

## Meaning

Name records the filename of the Atom’s file carrier.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_file_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Carrier.File

def name : PropertyDeclaration where
  property := ⟨"Name"⟩
  authority := "Derived"
  subject := .owned (.property Atom.Header.Carrier.file.ref)
  after := some (Atom.Header.Carrier.file.ref.child "Path")
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }
  formula := some {
    input := { carrier_path : System.FilePath // carrier_path.fileName.isSome }
    evaluate := fun carrier_path => carrier_path.val.fileName.get carrier_path.property
  }

end Atom.Header.Carrier.File

end Anechoic.Model
```
