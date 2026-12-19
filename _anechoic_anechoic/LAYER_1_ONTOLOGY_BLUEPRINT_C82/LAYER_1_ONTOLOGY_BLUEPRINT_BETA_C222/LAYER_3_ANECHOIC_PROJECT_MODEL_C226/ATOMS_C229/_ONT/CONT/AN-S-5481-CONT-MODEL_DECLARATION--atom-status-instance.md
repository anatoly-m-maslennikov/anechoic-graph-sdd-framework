---
Atom Family: SPEC
Atom ID: AN-S-5481
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5481@6
  - AN-S-5481@5
  - AN-S-5481@4
  - AN-S-5481@1
  - AN-S-5481@2
  - AN-S-5481@3
State:
  Status: active
  Version: 7
---

## Summary

Atom Status Instance

## Meaning

A Status instance holds a value in the declared Status format.
It uses the format from the Status Property.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_state_status_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Atom.Header.Revision

structure Status where
  value : status.value.format

end Atom.Header.Revision

end Anechoic.Model
```
