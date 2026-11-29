---
atom_family: SPEC
atom_id: AN-S-3008
container:
  component: C9
tier: 3
context:
  lens: DES
state:
  status: "draft"
  version: 1
  updated_at: '2026-11-28T16:23:24.484174+00:00'

---
## Summary

Validate lens narrowing and sibling overlap

## Formal Manifest

```python anechoic-edsl
from anechoic.formal_claims import LensValidationContext
from anechoic.model import ComponentManifest, NodeConstraints

def check_lens_selection(
    manifest: ComponentManifest,
    catalog: LensValidationContext,
) -> bool:
    expanded_scopes: list[set[str]] = []

    for entry in manifest.lens_whitelist or ():
        selected_paths = catalog.lens_groups.get(entry, (entry,))
        expanded_scope: set[str] = set()

        for path in selected_paths:
            if path not in catalog.lens_paths:
                return False

            expanded_scope.add(path)
            descendant_prefix = path + "/"
            expanded_scope.update(
                lens_path
                for lens_path in catalog.lens_paths
                if lens_path.startswith(descendant_prefix)
            )

        expanded_scopes.append(expanded_scope)

    for index, left_scope in enumerate(expanded_scopes):
        for right_scope in expanded_scopes[index + 1:]:
            if left_scope.isdisjoint(right_scope):
                continue
            if left_scope.issubset(right_scope):
                continue
            if right_scope.issubset(left_scope):
                continue
            return False

    return True

class Constraints(NodeConstraints):
    bearer = ComponentManifest
    node.constraints.instance_check = check_lens_selection
```

## Formal Claim Explanation

The verifier expands the groups and rejects cycles before it runs the check. It supplies the expanded groups and the admitted Model's Lens catalog for the same generation.
