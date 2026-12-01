---
atom_family: SPEC
atom_id: AN-S-3368
container:
  component: C27
tier: 0
context:
  template: solution
  lens: DevOps
relations:
  ANSWERS:
  - AN-S-3038@17
  IS_REPLACEMENT_FOR:
  - AN-S-3368@17
  - AN-S-3368@18
state:
  status: active
  version: 19
  updated_at: '2026-12-01T19:44:32.910581+00:00'
---

## Summary

Dispatch release cli requests and report child results.

## Claim

### Prose Claim

The dispatcher returns one JSON result. Each selected child owns the operation and its effects.

### Formal Claim

```python
component_workflow(
    component='C27',
    action='dispatch_framework_release',
    machine={
        'id': 'c27_dispatch_framework_release',
        'initial': 'idle',
        'states': {
            'idle': {'on': {
                'release_request_received': {'target': 'selecting', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger', 'target': 'release', 'detail': {'transport': 'cli', 'runner': 'uv', 'path': 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/release.py'}}}},
            }},
            'selecting': {'on': {
                'local_selected': {'target': 'dispatching_local', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger', 'detail': {'command': 'local'}}}},
                'prepare_local_selected': {'target': 'dispatching_prepare_local', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger', 'detail': {'command': 'prepare-local'}}}},
                'public_selected': {'target': 'dispatching_public', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger', 'detail': {'command': 'public'}}}},
                'build_image_selected': {'target': 'dispatching_build_image', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger', 'detail': {'command': 'build-image'}}}},
                'verify_image_selected': {'target': 'dispatching_verify_image', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger', 'detail': {'command': 'verify-image'}}}},
                'run_image_selected': {'target': 'dispatching_run_image', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger', 'detail': {'command': 'run-image'}}}},
            }},
            'dispatching_local': {'on': {
                'local_invoked': {'target': 'responding', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'C63', 'detail': {
                        'manifest': 'AN-S-3290@30', 'action': 'run_local_release',
                        'entry': 'run_local_release',
                    }}}},
            }},
            'dispatching_prepare_local': {'on': {
                'prepare_local_invoked': {'target': 'responding', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'C63', 'detail': {
                        'manifest': 'AN-S-3290@30', 'action': 'prepare_local',
                        'entry': 'prepare_local',
                    }}}},
            }},
            'dispatching_public': {'on': {
                'public_invoked': {'target': 'responding', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'C64', 'detail': {
                        'manifest': 'AN-S-3291@12', 'action': 'prepare_public_release',
                        'entry': 'run_public_release',
                    }}}},
            }},
            'dispatching_build_image': {'on': {
                'build_image_invoked': {'target': 'responding', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'C81', 'detail': {
                        'manifest': 'AN-S-4704@15', 'action': 'build_and_run_runtime_images',
                        'entry': 'build_image',
                    }}}},
            }},
            'dispatching_verify_image': {'on': {
                'verify_image_invoked': {'target': 'responding', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'C63', 'detail': {
                        'manifest': 'AN-S-3290@30', 'action': 'verify_image',
                        'entry': 'verify_image',
                    }}}},
            }},
            'dispatching_run_image': {'on': {
                'run_image_invoked': {'target': 'responding', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'C81', 'detail': {
                        'manifest': 'AN-S-4704@15', 'action': 'build_and_run_runtime_images',
                        'entry': 'launch_shared_image',
                    }}}},
            }},
            'responding': {'on': {
                'completion_reported': {'target': 'reported', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'completed', 'detail': {'exit_code': 0, 'stdout': 'json_object'}}}},
                'incomplete_reported': {'target': 'reported', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'incomplete', 'detail': {'exit_code': 1, 'stdout': 'json_object'}}}},
                'interruption_reported': {'target': 'reported', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'interrupted', 'detail': {'exit_code': 130, 'stdout': 'json_object', 'error_type': 'KeyboardInterrupt'}}}},
            }},
            'reported': {'type': 'final'},
        },
    },
)
```
