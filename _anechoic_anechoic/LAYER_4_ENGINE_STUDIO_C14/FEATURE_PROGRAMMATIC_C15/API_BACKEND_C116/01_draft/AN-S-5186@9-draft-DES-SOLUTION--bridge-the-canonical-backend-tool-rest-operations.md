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
  - AN-S-5301@3-draft
state:
  status: "draft"
  version: 9
  updated_at: '2026-12-08T14:38:01+00:00'
---

## Summary

Bridge the canonical Backend Tool REST operations

## Claim

### Prose Claim

The shared and pinned frontends use the API Backend for catalog and invocation.
The API calls the C45 coordinator. The legacy wrapper forwards Tool names.

Validate the Project receipt and HTTP envelope before returning the result.
After dispatch and validation, deliver the response at C116's caller-facing
HTTP boundary before the workflow records its terminal result.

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
            'shared_catalog_response': {'on': {'deliver_reply': {'to': 'shared_catalog_response_delivered', 'expect': {'kind': 'effect', 'target': 'C116.tool_rest_reply', 'outcome': 'delivered'}},
                                               'invalid_catalog': {'to': 'catalog_failed',
                                                                   'expect': {'kind': 'effect',
                                                                              'target': 'C116.tool_rest_reply',
                                                                              'outcome': 'refused',
                                                                              'detail': {'status': 503}}}}},
            'shared_invocation_response': {'on': {'deliver_reply': {'to': 'shared_invocation_response_delivered', 'expect': {'kind': 'effect', 'target': 'C116.tool_rest_reply', 'outcome': 'delivered'}},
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
            'direct_catalog_response': {'on': {'deliver_reply': {'to': 'direct_catalog_response_delivered', 'expect': {'kind': 'effect', 'target': 'C116.tool_rest_reply', 'outcome': 'delivered'}}}},
            'direct_invocation_response': {'on': {'deliver_reply': {'to': 'direct_invocation_response_delivered', 'expect': {'kind': 'effect', 'target': 'C116.tool_rest_reply', 'outcome': 'delivered'}}}},
            'shared_catalog_response_delivered': {'on': {'return_envelope': {'to': 'done', 'expect': {'kind': 'output', 'outcome': 'shared_catalog'}}}},
            'shared_invocation_response_delivered': {'on': {'return_envelope': {'to': 'done', 'expect': {'kind': 'output', 'outcome': 'shared_invocation'}}}},
            'direct_catalog_response_delivered': {'on': {'return_envelope': {'to': 'done', 'expect': {'kind': 'output', 'outcome': 'direct_catalog'}}}},
            'direct_invocation_response_delivered': {'on': {'return_envelope': {'to': 'done', 'expect': {'kind': 'output', 'outcome': 'direct_invocation'}}}},
            'legacy_response_delivered': {'on': {'return_value_or_error': {'to': 'done', 'expect': {'kind': 'output', 'outcome': 'legacy_forwarded'}}}},
            'done': {'type': 'final'},
            'legacy_interface': {'on': {'legacy_dispatch': {'to': 'legacy_response',
                                                            'expect': {'kind': 'effect',
                                                                       'target': 'Backend.tool_dispatch',
                                                                       'outcome': 'invoke',
                                                                       'detail': {}}}}},
            'legacy_response': {'on': {'deliver_reply': {'to': 'legacy_response_delivered', 'expect': {'kind': 'effect', 'target': 'C116.tool_rest_reply', 'outcome': 'delivered'}}}},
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
