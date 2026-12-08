---
atom_family: SPEC
atom_id: AN-S-3381
container:
  component: C64
tier: 0
context:
  template: solution
  viewpoint: DevOps
relations:
  ANSWERS:
  - AN-S-3291@10
state:
  status: "archived"
  version: 5
  updated_at: '2026-11-29T15:49:58.147897+00:00'
---

## Summary

Prepare public release evidence or render drafts from reviewed content.

## Claim

### Prose Claim

Select the canonical Task and Epic carriers from pinned Git blobs. Use the reviewed content only when its commit pins match.

### Formal Claim

```python
component_workflow(
    component='C64',
    action='prepare_public_release',
    machine={
        'id': 'c64_prepare_public_release',
        'initial': 'idle',
        'states': {
            'idle': {'on': {
                'public_release_requested': {'target': 'comparing', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger', 'target': 'public_release', 'detail': {
                        'transport': 'cli', 'runner': 'uv', 'command': 'public',
                        'path': 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/release.py',
                    }}}},
            }},
            'comparing': {'on': {
                'git_refs_and_version_resolved': {'target': 'selecting', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'git_base_head', 'outcome': 'resolved'}}},
                'comparison_failed': {'target': 'failed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'selecting': {'on': {
                'pinned_ticket_evidence_read': {'target': 'reporting', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'ticket_evidence', 'outcome': 'read'}}},
                'markdown_drafts_returned': {'target': 'completed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'completed'}}},
                'content_draft_invalid': {'target': 'failed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'reporting': {'on': {
                'evidence_handoff_returned': {'target': 'input_required', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'input_required'}}},
                'invocation_interrupted': {'target': 'failed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'input_required': {'type': 'final'},
            'completed': {'type': 'final'},
            'failed': {'type': 'final'},
        },
    },
)
```
