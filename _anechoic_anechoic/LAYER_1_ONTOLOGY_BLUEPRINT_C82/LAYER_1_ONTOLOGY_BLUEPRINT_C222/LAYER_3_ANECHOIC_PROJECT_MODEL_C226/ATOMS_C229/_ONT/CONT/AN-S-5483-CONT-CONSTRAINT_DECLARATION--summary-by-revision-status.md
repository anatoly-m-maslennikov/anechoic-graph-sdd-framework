---
Atom Family: SPEC
Atom ID: AN-S-5483
Context:
  Template: constraint_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5483@5
  - AN-S-5483@4
  - AN-S-5483@1
  - AN-S-5483@2
  - AN-S-5483@3
State:
  Status: active
  Version: 6
---

## Summary

Summary by Revision Status

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_content_summary_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.property_declaration_atom_header_state_status_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CONSTRAINTS_WORKFLOWS_AND_LIFECYCLE_C235.constraint_declaration_instance_constraint_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def summary_supplies_filename (text : String) : Bool := text.toList.any Char.isAlphanum

def atom_summary_status_admitted (status : String) (summary : Option String) : Bool :=
  status == "draft" || summary.any summary_supplies_filename

def atom_summary_status_constraint : InstanceConstraint (String × Option String) where
  name := "Summary for a non-Draft revision"
  properties := [Atom.Header.Revision.status, Atom.Content.summary]
  holds := fun (status, summary) => atom_summary_status_admitted status summary = true

end Anechoic.Model
```

### Meaning

A Draft may omit Summary. Every later Status requires text for the filename slug.
