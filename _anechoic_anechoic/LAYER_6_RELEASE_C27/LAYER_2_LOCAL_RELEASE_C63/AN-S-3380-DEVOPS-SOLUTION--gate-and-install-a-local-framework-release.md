---
atom_family: SPEC
atom_id: AN-S-3380
container:
  component: C63
tier: 0
context:
  template: solution
  viewpoint: DevOps
relations:
  ANSWERS:
  - AN-S-3290@27
  IS_REPLACEMENT_FOR:
  - AN-S-3380@16
state:
  status: "active"
  version: 17
  updated_at: "2026-12-25T16:16:16Z"
---

## Summary

Gate and install a local framework release.

## Claim

### Prose Claim

This workflow governs the legacy C63 framework CLI release only. It does
not govern or authorize an Engine Studio MVP Stage 1 release or cutover.
Do not use its Continue, conditional Console or MCP checks, or automated
installation for Studio Stage 1.

Prepare the default candidate with the scoped checkout builder after the
source Git checkpoint. Pass its exact revision and the original target to
the snapshot release runner. After Static, build the image while Dev E2E
runs. Record each verified result in the journal for Continue and consume
both before smoke. The delivery claim binds the image verified by smoke.

In Dev E2E, always check the API catalog and run a query. Compare the
candidate with the accepted source of the verified predecessor image for the
same target. Skip Console or MCP only when the comparison shows its inputs
are unchanged. Shared changes or an unavailable comparison select both.
Record the baseline and selection reasons in the case report and use them
when deciding which results Continue can reuse.

Report completed phase durations in status and the receipt. Include delivery
verification, image preparation and its wait after Dev E2E, container launch,
and readiness timings when measured.

### Formal Claim

```python
component_workflow(
    component='C63',
    action='run_local_release',
    machine={
        'id': 'c63_run_local_release',
        'initial': 'idle',
        'states': {
            'idle': {'on': {
                'local_release_requested': {'target': 'preflight', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger', 'target': 'local_release', 'detail': {'transport': 'cli', 'runner': 'uv', 'path': 'LAYER_6_RELEASE_C27/release.py', 'command': 'local'}}}},
            }},
            'preflight': {'on': {
                'preflight_passed': {'target': 'preparing', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'preflight tests', 'outcome': 'passed'}}},
                'preflight_failed': {'target': 'failed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'preparing': {'on': {
                'inputs_validated_and_version_bumped': {'target': 'testing', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'C63'}}},
                'preparation_failed': {'target': 'failed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'testing': {'on': {
                'static_passed': {'target': 'dev_canary', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'static tests', 'outcome': 'passed'}}},
                'tests_failed': {'target': 'failed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'dev_canary': {'on': {
                'dev_canary_passed': {'target': 'recording_image', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'dev e2e canary', 'outcome': 'passed'}}},
                'tests_failed': {'target': 'failed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'recording_image': {'on': {
                'candidate_image_prepared': {'target': 'checking_mcp_canary', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'prepare candidate image', 'outcome': 'completed'}}},
                'build_failed': {'target': 'failed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'checking_mcp_canary': {'on': {
                'mcp_canary_passed': {'target': 'installing', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'verify candidate canary', 'outcome': 'passed'}}},
                'mcp_canary_failed': {'target': 'failed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'installing': {'on': {
                'package_installed': {'target': 'starting', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'copy product to installed framework', 'outcome': 'completed'}}},
                'installation_failed': {'target': 'failed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'starting': {'on': {
                'runtime_installed_and_started': {'target': 'reporting', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'target': 'C63'}}},
                'installation_failed': {'target': 'failed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'reporting': {'on': {
                'finalization_failed': {'target': 'failed', 'guard': {
                    'type': 'matchesTrace', 'params': {'kind': 'output', 'outcome': 'failed'}}},
                'release_completed': {'target': 'completed', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'completed'}}},
                'release_cleanup_pending': {'target': 'cleanup_pending', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'completed_with_cleanup_pending'}}},
            }},
            'completed': {'type': 'final'},
            'failed': {'type': 'final'},
            'cleanup_pending': {'type': 'final'},
        },
    },
)
```

```python
component_workflow(
    component='C63', action='authorize_local_delivery',
    machine={'id': 'c63_authorize_local_delivery',
 'initial': 'requested',
 'states': {'requested': {'on': {'verify_smoke_plan': {'to': 'check_smoke_plan',
                                                       'expect': {'kind': 'trigger',
                                                                  'detail': {'resume': False,
                                                                             'smoke_enabled': True},
                                                                  'target': 'authorize_local_delivery'}},
                                 'verify_other_plan': {'to': 'check_other_plan',
                                                       'expect': {'kind': 'trigger',
                                                                  'detail': {'resume': False,
                                                                             'smoke_enabled': False},
                                                                  'target': 'authorize_local_delivery'}},
                                 'resume_requested': {'to': 'resume_existing',
                                                      'expect': {'kind': 'trigger',
                                                                 'detail': {'resume': True},
                                                                 'bind': {'accepted_source_sha': 'accepted_source_sha',
                                                                          'package_identity': 'package_identity',
                                                                          'image_id': 'image_id',
                                                                          'project_instance': 'project_instance',
                                                                          'port': 'port'},
                                                                 'target': 'authorize_local_delivery'}},
                                 'refuse': {'to': 'done',
                                            'expect': {'kind': 'output',
                                                       'outcome': 'refused'}}}},
            'check_smoke_plan': {'on': {'gates_verified': {'to': 'check_smoke',
                                                           'expect': {'kind': 'effect',
                                                                      'target': 'C63.gate_evidence',
                                                                      'outcome': 'verified'}}}},
            'check_smoke': {'on': {'smoke_verified': {'to': 'claim_smoke',
                                                      'expect': {'kind': 'effect',
                                                                 'bind': {'image_id': 'image_id',
                                                                          'project_instance': 'project_instance'},
                                                                 'target': 'C63.packaged_smoke',
                                                                 'outcome': 'verified'}}}},
            'claim_smoke': {'on': {'claim_verified_image': {'to': 'new_claim',
                                                            'expect': {'kind': 'effect',
                                                                       'same_as': {'image_id': 'image_id',
                                                                                   'project_instance': 'project_instance'},
                                                                       'target': 'C63.delivery_claim',
                                                                       'outcome': 'recorded'}}}},
            'check_other_plan': {'on': {'other_gates_verified': {'to': 'claim_other',
                                                                 'expect': {'kind': 'effect',
                                                                            'target': 'C63.gate_evidence',
                                                                            'outcome': 'verified'}}}},
            'claim_other': {'on': {'claim_enabled_plan': {'to': 'new_claim_without_smoke',
                                                          'expect': {'kind': 'effect',
                                                                     'target': 'C63.delivery_claim',
                                                                     'outcome': 'recorded'}}}},
            'resume_existing': {'on': {'recorded_identity': {'to': 'retain_claim',
                'expect': {'kind': 'effect', 'target': 'C63.recorded_delivery',
                           'outcome': 'verified',
                           'same_as': {'accepted_source_sha': 'accepted_source_sha',
                                       'package_identity': 'package_identity',
                                       'image_id': 'image_id',
                                       'project_instance': 'project_instance',
                                       'port': 'port'}}}}},
            'retain_claim': {'on': {'delivery_retained': {'to': 'existing_claim',
                                                             'expect': {'kind': 'effect',
                                                                        'same_as': {'accepted_source_sha': 'accepted_source_sha',
                                                                                    'package_identity': 'package_identity',
                                                                                    'image_id': 'image_id',
                                                                                    'project_instance': 'project_instance',
                                                                                    'port': 'port'},
                                                                        'target': 'C63.delivery',
                                                                        'outcome': 'retained'}}}},
            'new_claim': {'on': {'return_claimed': {'to': 'done',
                                                    'expect': {'kind': 'output',
                                                               'outcome': 'claimed'}}}},
            'new_claim_without_smoke': {'on': {'return_claimed_without_smoke': {'to': 'done',
                                                                                'expect': {'kind': 'output',
                                                                                           'outcome': 'claimed_without_smoke'}}}},
            'existing_claim': {'on': {'return_resumed': {'to': 'done',
                                                         'expect': {'kind': 'output',
                                                                    'outcome': 'resumed'}}}},
            'done': {'type': 'final'}}},
)
```
