---
Atom Family: SPEC
Atom ID: AN-S-5483
Context:
  Template: constraint_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5483@1
State:
  Status: archived
  Version: 2
---

## Summary

Summary by Revision Status

## Formal Manifest

```lean
def summary_supplies_filename (text : String) : Bool := text.toList.any Char.isAlphanum

def atom_summary_status_admitted (status : String) (summary : Option String) : Bool :=
  status == "draft" || summary.any summary_supplies_filename

def atom_summary_status_constraint : InstanceConstraint (String × Option String) where
  name := "Summary for a non-Draft revision"
  properties := [Atom.Header.State.status, Atom.Content.summary]
  holds := fun (status, summary) => atom_summary_status_admitted status summary = true
```

### Meaning

A Draft may omit Summary. Every later Status requires text for the filename slug.
