---
atom_family: SPEC
atom_id: AN-S-3366
container:
  component: C21
tier: 0
context:
  template: solution
  lens: DES
relations:
  ANSWERS:
  - AN-S-3044@76
state:
  status: "active"
  version: 8
  updated_at: "2026-11-28T11:56:30+00:00"
---
## Summary

Forward an admitted MCP Tool call to the shared Backend.

## Claim

### Prose Claim

Forward the Tool name, arguments, and context to the shared Backend.
Return its result or failure through MCP.

### Formal Claim

```python
component_workflow(component='C21', action='mcp_forward_tool', machine={
    'id': 'c21_mcp_forward_tool', 'initial': 'idle', 'states': {
        'idle': {'on': {'call': {'to': 'forwarding', 'expect': {'kind': 'trigger'}}}},
        'forwarding': {'on': {
            'sent': {'to': 'waiting', 'expect': {'kind': 'effect', 'target': 'C45.shared_tool_coordinator', 'outcome': 'invoke', 'detail': {'endpoint': 'POST /'}}},
            'refused': {'to': 'failed', 'expect': {'kind': 'output', 'outcome': 'failed'}}}},
        'waiting': {'on': {
            'result': {'to': 'succeeded', 'expect': {'kind': 'output', 'outcome': 'succeeded'}},
            'failure': {'to': 'failed', 'expect': {'kind': 'output', 'outcome': 'failed'}}}},
        'succeeded': {'type': 'final'}, 'failed': {'type': 'final'},
    },
})
```
