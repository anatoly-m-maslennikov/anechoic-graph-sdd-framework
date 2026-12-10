---
atom_family: SPEC
atom_id: AN-S-3150
concern:
  subject: Constraints
  path: Model/Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Component Manifest
  relation: is_property_of
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: "active"
  version: 7
  updated_at: "2026-12-01T00:06:46.760231+00:00"
---

## Summary

Declare Component Manifest Constraints

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import Component, ComponentManifest, NodeConstraints

def check_component_manifest(manifest: ComponentManifest) -> bool:
    if not manifest.component_id.strip() or not manifest.name.strip():
        return False
    if manifest.layer is not None and (
        type(manifest.layer) is not int or manifest.layer < 0
    ):
        return False
    boundaries = manifest.boundaries or {}
    code = boundaries.get('code', {})
    process = boundaries.get('process', {})
    if not isinstance(code, dict) or not isinstance(process, dict):
        return False
    if code.get('peer_access', 'peer-open') not in (
        'peer-open', 'peer-closed',
    ):
        return False
    runtime = process.get('runtime', False)
    if type(runtime) is not bool:
        return False
    if 'host' in process and (
        runtime or not isinstance(process['host'], str)
        or not process['host'].strip()
    ):
        return False
    if not runtime:
        return not any(
            field in process for field in ('layer', 'peer_access', 'entry_points')
        )
    layer = process.get('layer', 0)
    if type(layer) is not int or layer < 0:
        return False
    if process.get('peer_access', 'peer-open') not in (
        'peer-open', 'peer-closed',
    ):
        return False
    entries = process.get('entry_points')
    return isinstance(entries, list) and bool(entries) and all(
        isinstance(entry, str) and entry.strip() for entry in entries
    )

class Constraints(NodeConstraints):
    bearer = ComponentManifest
    node.constraints.instance_check = check_component_manifest
    node.constraints.instance_relations = {'IS_CONTAINED_BY': {'target_entity_paths': (Component,), 'targets_per_source': 1}}
```
