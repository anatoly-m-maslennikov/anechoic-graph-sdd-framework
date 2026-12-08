---
atom_family: SPEC
atom_id: AN-S-5186
container:
  component: C116
tier: 0
context:
  template: solution
  viewpoint: DES
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5186@7
  ANSWERS:
  - AN-S-5301@2-draft
state:
  status: "draft"
  version: 8
  updated_at: '2026-12-03T01:00:04+00:00'
---

## Summary

Bridge the canonical Backend Tool REST operations

## Claim

### Prose Claim

The shared and pinned frontends use the API Backend for catalog and invocation.
The API uses the C45 coordinator for Project admission. Current lifecycle
invocation uses the named C111 interface under C45's private lease. Selected
lifecycle invocation uses C45 dispatch. The legacy wrapper forwards Tool names.

Validate the Project receipt and HTTP envelope before returning the result.

### Formal Claim

```python
component_workflow(
    component='C116',
    action='forward_tool_rest',
    machine={'id': 'c116_tool_rest',
 'initial': 'idle',
 'states': {'idle': {'on': {'shared_catalog': {'to': 'shared_catalog',
                                               'expect': {'kind': 'trigger'}},
                            'shared_invocation': {'to': 'shared_invocation',
                                                  'expect': {'kind': 'trigger'}},
                            'direct_catalog': {'to': 'direct_catalog',
                                               'expect': {'kind': 'trigger'}},
                            'direct_invocation': {'to': 'direct_invocation',
                                                  'expect': {'kind': 'trigger'}},
                            'invalid_transport_request': {'to': 'done',
                                                          'expect': {'kind': 'output',
                                                                     'outcome': 'transport_refused'}},
                            'legacy_interface': {'to': 'legacy_interface',
                                                 'expect': {'kind': 'trigger'}},
                            'invalid_legacy_request': {'to': 'done',
                                                       'expect': {'kind': 'output',
                                                                  'outcome': 'legacy_refused'}}}},
            'shared_catalog': {'on': {'backend_operation': {'to': 'shared_catalog_response',
                                                            'expect': {'kind': 'effect',
                                                                       'target': 'C45.shared_tool_coordinator',
                                                                       'outcome': 'catalog',
                                                                       'detail': {'endpoint': 'GET '
                                                                                              '/'}}}}},
            'shared_invocation': {'on': {'backend_operation': {'to': 'shared_invocation_response',
                                                               'expect': {'kind': 'effect',
                                                                          'target': 'C45.shared_tool_coordinator',
                                                                          'outcome': 'invoke',
                                                                          'detail': {'endpoint': 'POST '
                                                                                                 '/'}}}}},
            'direct_catalog': {'on': {'read_catalog_snapshot': {'to': 'direct_catalog_response',
                                                                'expect': {'kind': 'effect',
                                                                           'target': 'C45.shared_tool_coordinator',
                                                                           'outcome': 'catalog',
                                                                           'detail': {'endpoint': 'GET /'}}}}},
            'direct_invocation': {'on': {'backend_operation': {'to': 'direct_invocation_response',
                                                               'expect': {'kind': 'effect',
                                                                          'target': 'C45.shared_tool_coordinator',
                                                                          'outcome': 'invoke',
                                                                          'detail': {'endpoint': 'POST '
                                                                                                 '/'}}}}},
            'shared_catalog_response': {'on': {'return_envelope': {'to': 'done',
                                                                   'expect': {'kind': 'output',
                                                                              'outcome': 'shared_catalog'}},
                                               'invalid_catalog': {'to': 'catalog_failed',
                                                                   'expect': {'kind': 'effect',
                                                                              'target': 'C116.tool_rest_reply',
                                                                              'outcome': 'refused',
                                                                              'detail': {'status': 503}}}}},
            'shared_invocation_response': {'on': {'return_envelope': {'to': 'done',
                                                                      'expect': {'kind': 'output',
                                                                                 'outcome': 'shared_invocation'}},
                                                  'invalid_receipt': {'to': 'receipt_failed',
                                                                      'expect': {'kind': 'effect',
                                                                                 'target': 'C116.tool_rest_reply',
                                                                                 'outcome': 'refused',
                                                                                 'detail': {'status': 502}}},
                                                  'invalid_reply': {'to': 'reply_failed',
                                                                    'expect': {'kind': 'effect',
                                                                               'target': 'C116.tool_rest_reply',
                                                                               'outcome': 'refused',
                                                                               'detail': {'status': 503}}}}},
            'direct_catalog_response': {'on': {'return_envelope': {'to': 'done',
                                                                   'expect': {'kind': 'output',
                                                                              'outcome': 'direct_catalog'}}}},
            'direct_invocation_response': {'on': {'return_envelope': {'to': 'done',
                                                                      'expect': {'kind': 'output',
                                                                                 'outcome': 'direct_invocation'}}}},
            'done': {'type': 'final'},
            'legacy_interface': {'on': {'legacy_dispatch': {'to': 'legacy_response',
                                                            'expect': {'kind': 'effect',
                                                                       'target': 'Backend.tool_dispatch',
                                                                       'outcome': 'invoke',
                                                                       'detail': {}}}}},
            'legacy_response': {'on': {'return_value_or_error': {'to': 'done',
                                                                 'expect': {'kind': 'output',
                                                                            'outcome': 'legacy_forwarded'}}}},
            'receipt_failed': {'on': {'return_fault': {'to': 'done',
                                                       'expect': {'kind': 'output',
                                                                  'outcome': 'shared_receipt_refused'}}}},
            'reply_failed': {'on': {'return_fault': {'to': 'done',
                                                     'expect': {'kind': 'output',
                                                                'outcome': 'shared_reply_invalid'}}}},
            'catalog_failed': {'on': {'return_fault': {'to': 'done',
                                                       'expect': {'kind': 'output',
                                                                  'outcome': 'shared_catalog_invalid'}}}}}},
)
```
