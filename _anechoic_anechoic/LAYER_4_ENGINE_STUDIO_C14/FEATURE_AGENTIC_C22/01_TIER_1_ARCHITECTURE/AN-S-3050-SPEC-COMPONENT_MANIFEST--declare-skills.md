---
atom_family: SPEC
atom_id: AN-S-3050
container:
  component: C22
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: active
  version: 6
  updated_at: '2026-11-29T02:30:53+00:00'
---

## Summary

Declare SKILLS

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C23',
    name='SKILLS',
    viewpoint_whitelist=['DES', 'DevOps', 'QA', 'SWD'],
)
```

## Component Boundaries

```python
{'code': {'peer_access': 'peer-open',
'imports': {'only': []}, 'exports': {}},
 'state': {'reads': [], 'writes': []}}
```

## Boundary scope

This definition covers the ane skill carrier. It provides instructions for a consumer; it performs no MCP calls or state effects.

## Component Contract

### Guide anechoic mcp use

#### Guarantee

Guide an agent to use the host-configured ANECHOIC MCP with the explicit Project root and verify the result.
