---
atom_family: SPEC
atom_id: AN-S-3060
container:
  component: C43
tier: 0
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: archived
  version: 5
  updated_at: '2026-11-22T10:01:35.358981+00:00'
---

## Summary

Declare WORKBENCH_FRONTEND

## Formal manifest

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import ComponentManifest

declare_entity(
    entity_name='Component Manifest',
    instance=ComponentManifest(
        component_id='C46',
        name='WORKBENCH_FRONTEND',
        viewpoint_whitelist=['DES', 'DevOps', 'QA', 'SWD'],
        boundaries={
            'code': {
                'imports': {'only': []},
                'exports': {
                    'FEATURE_WORKBENCH_FRONTEND__shared': None,
                    'FEATURE_WORKBENCH_FRONTEND__shared.WorkbenchApi': None,
                    'FEATURE_WORKBENCH_FRONTEND__shared.WorkspaceApi': None,
                    'FEATURE_WORKBENCH_FRONTEND__shared.HttpOperationCaller': None,
                    'FEATURE_WORKBENCH_FRONTEND__shared.McpAppTransport': None,
                    'FEATURE_WORKBENCH_FRONTEND__shared.OperationCaller': None,
                },
            },
            'io': {
                'server': {
                    'source_function_sizes': {
                        'transport': 'cli',
                        'runner': 'node',
                        'path': 'LAYER_3_ENGINE_STUDIO_C14/IWE_CONSOLE_C43/APP_WORKBENCH/FEATURE_WORKBENCH_FRONTEND/scripts/source-function-sizes.mjs',
                    },
                },
                'client': [{'component': 'C21', 'interface': 'workbench_http'}],
            },
            'state': {
                'reads': ['selected Project Workspace and View', 'query pages and check verdicts'],
                'writes': ['browser preferences', 'editor and View display state', 'standalone browser drafts'],
            },
        },
    ),
)
```
