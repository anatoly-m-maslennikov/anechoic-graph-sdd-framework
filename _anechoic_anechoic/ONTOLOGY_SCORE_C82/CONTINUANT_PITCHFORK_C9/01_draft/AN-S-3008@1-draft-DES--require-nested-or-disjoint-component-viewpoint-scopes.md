---
atom_family: SPEC
atom_id: AN-S-3008
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: draft
  version: 1
  updated_at: "2026-11-29T11:14:19.104769+00:00"
---

## Summary

Require nested or disjoint Component Viewpoint scopes

## Formal Manifest

```python anechoic-edsl
from anechoic.formal_claims import expand_viewpoints, pairwise_nested_or_disjoint
from anechoic.model import Component, ComponentManifest, Viewpoint, SetConstraint

class ComponentViewpointScopes(SetConstraint):
    object = Component
    subject = ComponentManifest.viewpoint_whitelist
    require = pairwise_nested_or_disjoint(
        sets=expand_viewpoints(
            entries=subject,
            catalog=Viewpoint,
            groups="Project Manifest.parameters.project.viewpoint_groups",
            mode="atomic",
        ),
    )
```

## Formal Claim Explanation

Bind one Component instance as the object. Read its own Viewpoint whitelist
from its Component Manifest as the subject, using the same candidate
generation.

Resolve each whitelist entry on its own. Expand Project group names and
resolve Viewpoint aliases to the admitted Model's canonical tree. Each entry
yields the set of terminal Viewpoints under its resolved paths. An atomic
Viewpoint expands to itself. Unknown names and group cycles are invalid.

Compare two entries from the bound subject at a time. Accept
disjoint or equal sets, and accept a proper subset in either direction.
Reject partial overlap and identify both original entries. An empty
whitelist permits no Viewpoint and has no conflicting pairs.

For the canonical branches in this example, `SPEC` contains `SWE` and
`DES`, `DES` contains `DOM`, and `SWE` and `DES` are disjoint.
All four can coexist in one whitelist.
