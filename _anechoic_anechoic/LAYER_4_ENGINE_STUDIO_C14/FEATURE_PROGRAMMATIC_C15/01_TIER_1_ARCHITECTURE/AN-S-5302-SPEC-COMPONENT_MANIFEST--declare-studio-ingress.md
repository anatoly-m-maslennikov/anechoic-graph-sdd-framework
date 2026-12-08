---
atom_family: SPEC
atom_id: AN-S-5302
container:
  component: C15
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: active
  version: 1
  updated_at: "2026-12-02T12:04:00.000000+00:00"
---

## Summary

Declare Studio Ingress

## Purpose

Supervise the Studio peers. Forward the public listener to the named private sockets.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C117',
    layer=6,
    name='Studio Ingress',
    viewpoint_whitelist=['DES', 'SPEC'],
)
```

## Component Boundaries

```python
{'code': {'imports': {'only': [
                               'STUDIO_INGRESS_C117__shared._headers',
                               'STUDIO_INGRESS_C117__shared.create_app',
                               'STUDIO_INGRESS_C117__shared._start',
                    'runtime_contracts.runtime_contracts__shared.http_log_config',
                    'runtime_contracts.runtime_contracts__shared.http_log_level',
                    'CS7']},
          'exports': {'STUDIO_INGRESS_C117__shared._headers': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/STUDIO_INGRESS_C117/STUDIO_INGRESS_C117__tests']},
                      'STUDIO_INGRESS_C117__shared.create_app': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/STUDIO_INGRESS_C117/STUDIO_INGRESS_C117__tests']},
                      'STUDIO_INGRESS_C117__shared._start': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/STUDIO_INGRESS_C117/STUDIO_INGRESS_C117__tests']}}},
 'io': {'server': {'studio_launch': {'transport': 'cli',
                                    'module': 'FEATURE_PROGRAMMATIC.STUDIO_INGRESS_C117.shared_runtime'},
                   'public_listener': {'transport': 'http',
                                       'module': 'FEATURE_PROGRAMMATIC.STUDIO_INGRESS_C117.shared_runtime',
                                       'routes': {'mcp': '/anechoic/mcp',
                                                   'mcp_health': '/anechoic/health',
                                                   'tool_rest': '/'}}},
        'client': [{'component': 'C21', 'interface': 'shared_runtime_mcp'},
                   {'component': 'C116', 'interface': 'tool_rest'},
                   {'component': 'C116', 'interface': 'workbench_http'},
                   {'component': 'C45', 'interface': 'shared_tool_coordinator', 'stage': 'startup'}]},
 'process': {'runtime': True, 'layer': 6, 'peer_access': 'peer-open',
             'entry_points': ['studio_launch', 'public_listener']},
 'state': {'writes': ['private socket directory and child process handles']}}
```


## Component Contract

### Keep the Studio public URLs stable

#### Guarantee

Check the loopback Host and Origin at the listener. Forward MCP and its
health path to C21. Forward Tool REST and Workbench paths to C116. Stream
the request and response and close the upstream stream on disconnect.

Start the coordinator, API, and frontend in that order. Drain them in
reverse order on shutdown. In stdio mode, keep protocol output on stdout.
