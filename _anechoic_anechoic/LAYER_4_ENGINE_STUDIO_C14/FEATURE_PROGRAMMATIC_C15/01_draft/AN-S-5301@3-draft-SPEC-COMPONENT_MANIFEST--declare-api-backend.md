---
atom_family: SPEC
atom_id: AN-S-5301
container:
  component: C15
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5301@1
state:
  status: draft
  version: 3
  updated_at: '2026-12-08T14:34:26+00:00'
---

## Summary

Declare API Backend

## Purpose

Expose one Tool catalog and invocation interface to MCP and IWE Console.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C116',
    layer=5,
    name='API Backend',
    viewpoint_whitelist=['DES', 'SPEC'],
)
```

## Component Boundaries

```python
{'code': {'imports': {'only': [
                               'API_BACKEND_C116__shared.create_app',
                    'tool_http_contract.tool_http_contract__shared.Invocation',
                    'tool_http_contract.tool_http_contract__shared.TOOL_REST_PATH',
                    'tool_http_contract.tool_http_contract__shared.public_tool',
                    'runtime_contracts.runtime_contracts__shared.http_log_config',
                    'runtime_contracts.runtime_contracts__shared.http_log_level',
                    'ATOM_LIFECYCLE_TOOLS.atom_lifecycle_tools__shared.descriptors',
                    'ATOM_LIFECYCLE_TOOLS.atom_lifecycle_tools__shared.invoke_current']},
          'exports': {'API_BACKEND_C116__shared.create_app': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/API_BACKEND_C116/API_BACKEND_C116__tests']}}},
 'io': {'server': {'tool_rest': {'transport': 'http',
                                'socket': 'private Unix socket',
                                'module': 'FEATURE_PROGRAMMATIC.API_BACKEND_C116.shared_api',
                                'arguments': ['--socket', '<api-socket>',
                                              '--workbench-socket', '<workbench-socket>',
                                              '[--pinned]'],
                                'routes': {'catalog': 'GET /', 'invoke': 'POST /',
                                           'status': 'GET /health', 'selection': 'POST /selection'}},
                   'workbench_http': {'transport': 'http',
                                      'routes': {'page': 'GET /anechoic/iwe-console/{project_name}',
                                                 'legacy_page': 'GET /anechoic/workbench/{project_name}',
                                                 'interface': 'POST /anechoic/{project_name}/api/interface',
                                                 'operation': 'POST /anechoic/{project_name}/api/{action}'}},
                   'current_openapi_export': {'transport': 'cli',
                                              'runner': 'managed_python',
                                              'module': 'FEATURE_PROGRAMMATIC.API_BACKEND_C116.openapi',
                                              'arguments': ['--registry', '<packaged-tool-registry>',
                                                            '--version-file', '<framework-version-file>']}},
        'client': [{'component': 'C45', 'interface': 'shared_tool_coordinator'},
                   {'component': 'C110', 'interface': 'atom_lifecycle_tools', 'transport': 'in_process'}]},
 'process': {'runtime': True, 'layer': 5, 'peer_access': 'peer-open',
             'entry_points': ['tool_rest', 'current_openapi_export']},
 'state': {'reads': ['admitted Project receipt', 'installed Workbench frontend assets',
                     'Tool registry during image build']}}
```


## Component Contract

### Serve the canonical Studio Tool operations

#### Guarantee

Expose the same catalog and invocation endpoints in shared and pinned mode.
Require a Project root for shared calls. For pinned calls, accept the admitted
mounted root, the admitted host root, or an omitted root. Preserve the
transported instance ID and require a matching Project receipt.

Send Workbench calls to C45. C45 sends source rebuilds to C66. Invoke the
AN-T-4173 Atom Tools from the API process with the admitted, held Project
context. Forward caller session and the admitted browser origin.

Keep the Workbench URLs and the compatibility operation wrapper. Validate
the request body, origin, catalog, and result envelope. Generate the image's
OpenAPI document from its packaged registry and Framework Version.

Every successful Tool REST path delivers its validated response envelope
at C116's caller-facing HTTP boundary. The legacy operation wrapper
delivers its forwarded result or error there. Record the response at
that boundary independently of upstream dispatch, the terminal result,
and any branch label. Use the existing response framing and route
selection.

```python trace
declare_trace_contract(
    action='forward_tool_rest',
    cases={'shared_catalog': {'must_effect': (('C45.shared_tool_coordinator',
                                     'catalog',
                                     {'endpoint': 'GET /'}),
                                        ('C116.tool_rest_reply', 'delivered'),)},
 'shared_invocation': {'must_effect': (('C45.shared_tool_coordinator',
                                        'invoke',
                                        {'endpoint': 'POST '
                                                     '/'}),
                                        ('C116.tool_rest_reply', 'delivered'),)},
 'direct_catalog': {'must_effect': (('C45.shared_tool_coordinator',
                                     'catalog', {'endpoint': 'GET /'}),
                                        ('C116.tool_rest_reply', 'delivered'),)},
 'direct_invocation': {'must_effect': (('C45.shared_tool_coordinator',
                                        'invoke',
                                        {'endpoint': 'POST '
                                                     '/'}),
                                        ('C116.tool_rest_reply', 'delivered'),)},
 'transport_refused': {'forbid_effect': ('C45.shared_tool_coordinator',)},
 'legacy_forwarded': {'must_effect': (('Backend.tool_dispatch',
                                       'invoke'),
                                        ('C116.tool_rest_reply', 'delivered'),),
                      'same_values': ((('legacy_interface', 'name'),
                                       ('legacy_dispatch', 'name')),),
                      'value_types': {('legacy_interface', 'name'): 'string',
                                      ('legacy_dispatch', 'name'): 'string'}},
 'legacy_refused': {'forbid_effect': ('Backend.tool_dispatch',)},
 'shared_receipt_refused': {'must_effect': (('C45.shared_tool_coordinator',
                                             'invoke',
                                             {'endpoint': 'POST '
                                                          '/'}),
                                            ('C116.tool_rest_reply',
                                             'refused',
                                             {'status': 502})),
                            'must_precede': ((('C45.shared_tool_coordinator',
                                               'invoke'),
                                              ('C116.tool_rest_reply',
                                               'refused')),)},
 'shared_reply_invalid': {'must_effect': (('C45.shared_tool_coordinator',
                                           'invoke',
                                           {'endpoint': 'POST '
                                                        '/'}),
                                          ('C116.tool_rest_reply',
                                           'refused',
                                           {'status': 503})),
                          'must_precede': ((('C45.shared_tool_coordinator',
                                             'invoke'),
                                            ('C116.tool_rest_reply',
                                             'refused')),)},
 'shared_catalog_invalid': {'must_effect': (('C45.shared_tool_coordinator',
                                             'catalog',
                                             {'endpoint': 'GET '
                                                          '/'}),
                                            ('C116.tool_rest_reply',
                                             'refused',
                                             {'status': 503})),
                            'must_precede': ((('C45.shared_tool_coordinator',
                                               'catalog'),
                                              ('C116.tool_rest_reply',
                                               'refused')),)}},
)
```

### Export the Current Tool API at build time

```python cli
declare_cli_contract(
    interface='current_openapi_export',
    action='export_current_tools',
    outcomes={'succeeded': 'zero', 'failed': 'nonzero'},
)
```
