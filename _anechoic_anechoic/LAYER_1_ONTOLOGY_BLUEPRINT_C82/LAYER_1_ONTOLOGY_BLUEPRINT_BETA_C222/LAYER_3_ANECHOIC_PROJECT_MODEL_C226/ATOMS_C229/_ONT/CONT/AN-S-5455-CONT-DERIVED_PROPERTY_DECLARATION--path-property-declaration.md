---
Atom Family: SPEC
Atom ID: AN-S-5455
Concern:
  Subject: Path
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
  - AN-S-5455@8
  - AN-S-5455@7
  - AN-S-5455@6
  - AN-S-5455@5
  - AN-S-5455@4
  - AN-S-5455@1
  - AN-S-5455@2
  - AN-S-5455@3
State:
  Status: active
  Version: 9
---

## Summary

Path Property Declaration

## Meaning

Path records the location of the Atom’s file carrier.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_file_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Carrier.File

def path : PropertyDeclaration where
  property := ⟨"Path"⟩
  authority := "Derived"
  subject := .owned (.property Atom.Header.Carrier.file.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }
  formula := some {
    input := System.FilePath
    evaluate := System.FilePath.toString
  }

end Atom.Header.Carrier.File

end Anechoic.Model
```
