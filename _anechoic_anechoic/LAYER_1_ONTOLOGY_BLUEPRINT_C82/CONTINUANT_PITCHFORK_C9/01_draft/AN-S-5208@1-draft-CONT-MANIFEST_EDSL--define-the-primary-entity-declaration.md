---
atom_family: SPEC
atom_id: AN-S-5208
concern:
  subject: Primary Entity
  path: Model/Graph/eDSL/Classes
  relation: is_contained_by
container:
  component: C9
tier: 2
context:
  template: manifest_edsl
  viewpoint: DOM/CONT
state:
  status: draft
  version: 1
  updated_at: '2026-11-28T19:42:40.433917+00:00'
---

## Summary

Define the primary entity declaration

## Formal Manifest

```python anechoic-edsl
class PrimaryEntity:
    constructor = primary_entity
    required_keywords = ("name",)
    optional_keywords = ("parent", "identity")
    identity = "relative_property_path"
```

## Formal Claim Explanation

The stable ID path names the property that identifies an instance. Its path
starts at the Primary Entity. For Atom, `header.atom_id` identifies the
Atom and includes its Header path. Property Manifests define those
properties. The class permits only the listed declaration fields.
