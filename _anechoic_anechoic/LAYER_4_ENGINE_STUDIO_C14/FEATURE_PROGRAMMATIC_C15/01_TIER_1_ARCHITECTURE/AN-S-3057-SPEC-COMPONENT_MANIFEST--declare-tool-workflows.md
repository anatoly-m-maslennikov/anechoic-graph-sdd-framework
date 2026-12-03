---
atom_family: SPEC
atom_id: AN-S-3057
container:
  component: C15
tier: 1
context:
  template: component_manifest
  lens: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-3057@8
state:
  status: active
  version: 9
  updated_at: '2026-12-03T17:41:10.893359+00:00'
---
## Summary

Declare TOOL_WORKFLOWS

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C18',
    layer=3,
    name='TOOL_WORKFLOWS',
    lens_whitelist=['DES', 'DES/DOM', 'DevOps', 'QA', 'SWD'],
)
```

## Component Boundaries

```python
{'code': {'imports': [], 'exports': {}},
 'io': {'server': {}},
 'state': {'reads': [], 'writes': []}}
```

## Component Contract

### Reserve Tool Workflow execution

```python group
declare_group_contract(
    roles={},
    entry_points=(),
)
```

#### References

- AN-S-2481@26
- AN-S-2422

## Semantics

C18 owns the policy for choosing and ordering Actions. Admitted Tools and
their callers apply it in their own Runtime.
