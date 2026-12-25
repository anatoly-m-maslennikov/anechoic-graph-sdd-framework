---
Atom Family: SPEC
Atom ID: AN-S-5649
Context:
  Template: constraint_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C235
  IS_REPLACEMENT_FOR:
  - AN-S-5649@4
  - AN-S-5649@1
  - AN-S-5649@2
  - AN-S-5649@3
State:
  Status: active
  Version: 5
---

## Summary

Instance Constraint Declaration

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

structure InstanceConstraint (Instance : Type) where
  name : String
  properties : List PropertyDeclaration
  holds : Instance → Prop
  uses_distinct_properties :
    2 ≤ properties.length ∧ (properties.map PropertyDeclaration.ref).Nodup := by decide

end Anechoic.Model
```

### Meaning

An Instance Constraint relates two or more distinct Properties of one instance.
A rule on one Property belongs in that Property Declaration.
