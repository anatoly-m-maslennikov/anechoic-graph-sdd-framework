---
atom_family: SPEC
atom_id: AN-S-3038
container:
  component: C00
tier: 0
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: archived
  version: 4
  updated_at: '2026-11-21T22:24:03.911363+00:00'
---

## Summary

Declare Framework Delivery

## Formal manifest

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import ComponentManifest

declare_entity(
    entity_name='Component Manifest',
    instance=ComponentManifest(
        component_id='C27',
        name='Framework Delivery',
        layer=5,
        viewpoint_whitelist=['DES', 'DevOps', 'QA', 'SWD'],
        boundaries={
            'code_access': {'imports': ['C63', 'C64']},
            'runtime_io': {
                'provides': {
                    'release': {
                        'transport': 'cli',
                        'runner': 'uv',
                        'path': 'LAYER_5_FRAMEWORK_DELIVERY/release.py',
                        'subcommands': {'local': 'C63', 'public': 'C64', 'build-image': 'C63'},
                    },
                },
            },
        },
    ),
)
```
