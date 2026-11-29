---
atom_family: SPEC
atom_id: AN-S-3008
container:
  component: C9
tier: 3
context:
  lens: DES
state:
  status: draft
  version: 1
  updated_at: "2026-11-29T11:14:19.104769+00:00"
---

## Summary

Require nested or disjoint Component Lens scopes

## Formal Manifest

```python anechoic-edsl
from anechoic.formal_claims import expand_lenses, pairwise_nested_or_disjoint
from anechoic.model import Component, ComponentManifest, Lens, SetConstraint

class ComponentLensScopes(SetConstraint):
    object = Component
    subject = ComponentManifest.lens_whitelist
    require = pairwise_nested_or_disjoint(
        sets=expand_lenses(
            entries=subject,
            catalog=Lens,
            groups="Project Manifest.parameters.project.lens_groups",
            mode="atomic",
        ),
    )
```

## Formal Claim Explanation

Bind one Component instance as the object. Read its own Lens whitelist
from its Component Manifest as the subject, using the same candidate
generation.

Resolve each whitelist entry on its own. Expand Project group names and
resolve Lens aliases to the admitted Model's canonical tree. Each entry
yields the set of terminal Lenses under its resolved paths. An atomic
Lens expands to itself. Unknown names and group cycles are invalid.

Compare two entries from the bound subject at a time. Accept
disjoint or equal sets, and accept a proper subset in either direction.
Reject partial overlap and identify both original entries. An empty
whitelist permits no Lens and has no conflicting pairs.

For the canonical branches in this example, `SPEC` contains `SWE` and
`DES`, `DES` contains `DOM`, and `SWE` and `DES` are disjoint.
All four can coexist in one whitelist.
