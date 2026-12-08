---
atom_family: SPEC
atom_id: AN-S-3100
concern:
  subject: Component
  path: Model/Graph/Node//Artifact//SSOT//Prescribed/Structure
  relation: is_contained_by
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: draft
  version: 8
  updated_at: '2026-11-29T02:30:53+00:00'
---

## Summary

Declare Component

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import MarkdownWithYAMLFrontMatter, Prescribed

class Component(Prescribed):
    node.ssot_carrier = value(fixed=MarkdownWithYAMLFrontMatter)
```

## Semantics

A Component groups its owned Spec Atoms within a responsibility boundary. Its declared hierarchy also governs the corresponding Component Packages. The authoritative source is the Formal Manifest section of its Active Component Manifest. The root Component uses the Project Manifest.

A folder that represents a child Component ends in an underscore followed by the Component’s stable ID.

A Component has a layer rank within its parent. A Feature has rank L0.
Siblings have the same parent. Peers are siblings with the same rank.

A Component can independently declare a Runtime boundary. A Feature
or a numbered Layer can be a Runtime Component. It declares launch
entry points and call interfaces. A Process is one running instance
of that Runtime Component. The Runtime environment can host its
declared Components.
