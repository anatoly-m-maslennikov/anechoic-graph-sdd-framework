---
atom_family: SPEC
atom_id: AN-S-4885
container:
  component: C18
tier: 1
context:
  template: DECISION
  lens: DES
relations:
  IS_SOLUTION_FOR:
  - AN-S-4884@2
state:
  status: active
  version: 2
  updated_at: '2026-12-03T17:43:06.398258+00:00'
---
## Summary

Sequence Actions under one Workflow owner.

## Claim

### Formal Claim

```python
component_workflow(
    component='C18',
    action='run_tool_workflow',
    machine={'id': 'c18_run_tool_workflow',
     'initial': 'idle',
     'states': {'idle': {'on': {'tool_workflow_requested': {'target': 'resolving',
                                                            'guard': {'type': 'matchesTrace',
                                                                      'params': {'kind': 'trigger'}}}}},
                'resolving': {'on': {'unique_owner_resolved': {'target': 'executing',
                                                               'guard': {'type': 'matchesTrace',
                                                                         'params': {'kind': 'effect',
                                                                                    'target': 'workflow_owner',
                                                                                    'outcome': 'unique_owner_resolved',
                                                                                    'detail': {'owner_count': 1}}}},
                                     'owner_resolution_failed': {'target': 'failed',
                                                                 'guard': {'type': 'matchesTrace',
                                                                           'params': {'kind': 'output',
                                                                                      'outcome': 'owner_resolution_failed'}}}}},
                'executing': {'on': {'action_dispatched': {'target': 'waiting',
                                                           'guard': {'type': 'matchesTrace',
                                                                     'params': {'kind': 'effect',
                                                                                'target': 'actions',
                                                                                'outcome': 'dispatched',
                                                                                'detail': {'target_count': 1,
                                                                                           'explicit': True,
                                                                                           'sequence': 'next_supplied_target'}}}},
                                     'actions_completed': {'target': 'reporting',
                                                           'guard': {'type': 'matchesTrace',
                                                                     'params': {'kind': 'effect',
                                                                                'target': 'actions',
                                                                                'outcome': 'completed',
                                                                                'detail': {'remaining_target_count': 0}}}}}},
                'waiting': {'on': {'action_confirmed': {'target': 'executing',
                                                        'guard': {'type': 'matchesTrace',
                                                                  'params': {'kind': 'effect',
                                                                             'target': 'action_result',
                                                                             'outcome': 'confirmed'}}},
                                   'action_no_op': {'target': 'executing',
                                                    'guard': {'type': 'matchesTrace',
                                                              'params': {'kind': 'effect',
                                                                         'target': 'action_result',
                                                                         'outcome': 'no_op'}}},
                                   'action_failed': {'target': 'retaining_failed',
                                                     'guard': {'type': 'matchesTrace',
                                                               'params': {'kind': 'effect',
                                                                          'target': 'action_stop',
                                                                          'outcome': 'observed',
                                                                          'detail': {'result': 'failed'}}}},
                                   'action_uncertain': {'target': 'retaining_uncertain',
                                                        'guard': {'type': 'matchesTrace',
                                                                  'params': {'kind': 'effect',
                                                                             'target': 'action_stop',
                                                                             'outcome': 'observed',
                                                                             'detail': {'result': 'uncertain'}}}}}},
                'retaining_failed': {'on': {'completed_effects_retained': {'target': 'protecting_remaining_failed',
                                                                           'guard': {'type': 'matchesTrace',
                                                                                     'params': {'kind': 'effect',
                                                                                                'target': 'completed_effects',
                                                                                                'outcome': 'retained'}}}}},
                'retaining_uncertain': {'on': {'completed_effects_retained': {'target': 'protecting_remaining_uncertain',
                                                                              'guard': {'type': 'matchesTrace',
                                                                                        'params': {'kind': 'effect',
                                                                                                   'target': 'completed_effects',
                                                                                                   'outcome': 'retained'}}}}},
                'protecting_remaining_failed': {'on': {'remaining_targets_untouched': {'target': 'reporting_failed',
                                                                                       'guard': {'type': 'matchesTrace',
                                                                                                 'params': {'kind': 'effect',
                                                                                                            'target': 'remaining_targets',
                                                                                                            'outcome': 'untouched'}}}}},
                'protecting_remaining_uncertain': {'on': {'remaining_targets_untouched': {'target': 'reporting_uncertain',
                                                                                          'guard': {'type': 'matchesTrace',
                                                                                                    'params': {'kind': 'effect',
                                                                                                               'target': 'remaining_targets',
                                                                                                               'outcome': 'untouched'}}}}},
                'reporting_failed': {'on': {'workflow_failed': {'target': 'failed',
                                                                'guard': {'type': 'matchesTrace',
                                                                          'params': {'kind': 'output',
                                                                                     'outcome': 'failed'}}}}},
                'reporting_uncertain': {'on': {'workflow_uncertain': {'target': 'uncertain',
                                                                      'guard': {'type': 'matchesTrace',
                                                                                'params': {'kind': 'output',
                                                                                           'outcome': 'uncertain'}}}}},
                'reporting': {'on': {'workflow_completed': {'target': 'completed',
                                                            'guard': {'type': 'matchesTrace',
                                                                      'params': {'kind': 'output',
                                                                                 'outcome': 'workflow_completed'}}}}},
                'completed': {'type': 'final'},
                'failed': {'type': 'final'},
                'uncertain': {'type': 'final'}}},
)
```

## Semantics

The Workflow advances after a confirmed effect or a verified no-op.
The report binds those observations to the supplied targets.
